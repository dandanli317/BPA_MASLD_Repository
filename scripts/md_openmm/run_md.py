#!/usr/bin/env python3
"""BPA-PPARG 5 ns MD — adapted for sandbox (CPU)"""
import os, sys, time, json, argparse
import numpy as np
from pathlib import Path

from openmm import (
    Platform, LangevinMiddleIntegrator, MonteCarloBarostat,
    CustomExternalForce, XmlSerializer, Vec3,
)
from openmm.app import (
    PDBFile, ForceField, Modeller, Simulation,
    StateDataReporter, CheckpointReporter, DCDReporter, HBonds,
    PME,
)
import openmm.unit as unit
import mdtraj as md

# ===== Parameters =====
PROTEIN_PDB = "protein.pdb"
BPA_PDB = "bpa.pdb"
OUTPUT_DIR = "."
SIMULATION_NS = 5.0
DT = 2.0 * unit.femtoseconds
STEPS_PER_FRAME = 25000
N_FRAMES = 100
MINIMIZATION_STEPS = 5000
NVT_STEPS = 10000
NPT_STEPS = 50000
TEMP_START_K = 100.0
TEMP_END_K = 300.0
PRESSURE_BAR = 1.0
FRICTION = 1.0 / unit.picosecond
RESTRAINT_K = 1000.0
BPA_SMILES = "CC(C)(c1ccc(O)cc1)c1ccc(O)cc1"
BPA_RESNAME = "BPA"
POCKET_CUTOFF_NM = 0.5

def log_msg(msg):
    ts = time.strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{ts}] {msg}"
    print(line, flush=True)

def build_system():
    log_msg("=" * 60)
    log_msg("BPA-PPARG 5 ns MD — OpenMM (CPU)")
    log_msg("=" * 60)

    protein = PDBFile(PROTEIN_PDB)
    log_msg(f"Protein: {protein.topology.getNumAtoms()} atoms")
    bpa = PDBFile(BPA_PDB)
    log_msg(f"BPA: {bpa.topology.getNumAtoms()} atoms")

    modeller = Modeller(protein.topology, protein.positions)
    modeller.add(bpa.topology, bpa.positions)

    ff = ForceField("amber14-all.xml", "amber14/tip3p.xml")
    try:
        from openmmforcefields.generators import SMIRNOFFTemplateGenerator
        from rdkit import Chem
        mol = Chem.MolFromSmiles(BPA_SMILES)
        mol = Chem.AddHs(mol)
        smirnoff = SMIRNOFFTemplateGenerator(molecules=mol, forcefield="openff-2.0.0")
        ff.registerTemplateGenerator(smirnoff.generator)
        log_msg("Registered SMIRNOFF (openff-2.0.0)")
    except Exception as e:
        log_msg(f"Warning: SMIRNOFF failed: {e}")

    modeller.addSolvent(ff, padding=1.0*unit.nanometer, model="tip3p",
                        ionicStrength=0.15*unit.molar, neutralize=True)
    log_msg(f"Solvated: {modeller.topology.getNumAtoms()} atoms")

    system = ff.createSystem(modeller.topology, nonbondedMethod=PME,
                             nonbondedCutoff=1.0*unit.nanometer,
                             constraints=HBonds, rigidWater=True,
                             ewaldErrorTolerance=0.0005)

    with open(os.path.join(OUTPUT_DIR, "system.xml"), "w") as f:
        f.write(XmlSerializer.serialize(system))
    PDBFile.writeFile(modeller.topology, modeller.positions,
                      open(os.path.join(OUTPUT_DIR, "topology.pdb"), "w"))
    return system, modeller.topology, modeller.positions

def add_restraints(system, topology, positions):
    force = CustomExternalForce("0.5*k*periodicdistance(x,y,z,x0,y0,z0)^2")
    force.addGlobalParameter("k", RESTRAINT_K * unit.kilojoules_per_mole/unit.nanometer**2)
    force.addPerParticleParameter("x0")
    force.addPerParticleParameter("y0")
    force.addPerParticleParameter("z0")

    ca_indices = []
    bpa_indices = []
    for atom in topology.atoms():
        if atom.name == "CA" and atom.residue.name in (
            "ALA","ARG","ASN","ASP","CYS","GLN","GLU","GLY",
            "HIS","HID","HIE","HIP","ILE","LEU","LYS","MET",
            "PHE","PRO","SER","THR","TRP","TYR","VAL"):
            ca_indices.append(atom.index)
        elif atom.residue.name == BPA_RESNAME:
            bpa_indices.append(atom.index)

    for idx in ca_indices + bpa_indices:
        pos = positions[idx]
        force.addParticle(int(idx), [pos.x, pos.y, pos.z])

    system.addForce(force)
    log_msg(f"Restraints: {len(ca_indices)} CA + {len(bpa_indices)} BPA atoms")
    return np.array(ca_indices, dtype=np.int32), np.array(bpa_indices, dtype=np.int32)

def run_minimization(sim):
    log_msg("--- Minimization (5000 steps) ---")
    t0 = time.time()
    sim.minimizeEnergy(maxIterations=MINIMIZATION_STEPS)
    state = sim.context.getState(getEnergy=True)
    pe = state.getPotentialEnergy().value_in_unit(unit.kilojoules_per_mole)
    log_msg(f"Minimized PE: {pe:.0f} kJ/mol, time: {time.time()-t0:.0f}s")

def run_nvt(sim):
    log_msg(f"--- NVT Heating ({TEMP_START_K:.0f}K->{TEMP_END_K:.0f}K, 20 ps) ---")
    integrator = sim.context.getIntegrator()
    t0 = time.time()
    for pct in range(10, 101, 10):
        target = TEMP_START_K + (TEMP_END_K - TEMP_START_K) * pct/100.0
        integrator.setTemperature(target * unit.kelvin)
        sim.step(NVT_STEPS // 10)
        state = sim.context.getState(getEnergy=True)
        pe = state.getPotentialEnergy().value_in_unit(unit.kilojoules_per_mole)
        log_msg(f"  {pct:3d}% T={target:.0f}K PE={pe:.0f}")
    log_msg(f"NVT done: {time.time()-t0:.0f}s")

def run_npt(sim):
    log_msg("--- NPT Equilibration (100 ps) ---")
    system = sim.context.getSystem()
    if not any(isinstance(f, MonteCarloBarostat) for f in system.getForces()):
        system.addForce(MonteCarloBarostat(PRESSURE_BAR*unit.bar, TEMP_END_K*unit.kelvin))
    t0 = time.time()
    sim.step(NPT_STEPS)
    log_msg(f"NPT done: {time.time()-t0:.0f}s")

def run_production(sim, topology, ca_idx, bpa_idx):
    steps_total = int(SIMULATION_NS * 1000.0 / DT.value_in_unit(unit.picosecond))
    log_msg(f"=========================================")
    log_msg(f"Production MD: {SIMULATION_NS:.0f} ns, {STEPS_PER_FRAME*DT.value_in_unit(unit.picosecond):.0f} ps/frame ({N_FRAMES} frames)")
    log_msg(f"Total steps: {steps_total}, CPU only")
    log_msg(f"=========================================")

    sim.reporters.append(StateDataReporter(
        os.path.join(OUTPUT_DIR, "prod.csv"), STEPS_PER_FRAME,
        step=True, time=True, potentialEnergy=True, temperature=True,
        volume=True, separator=","))
    sim.reporters.append(DCDReporter(
        os.path.join(OUTPUT_DIR, "trajectory.dcd"), STEPS_PER_FRAME))

    chk_steps = int(500.0 / DT.value_in_unit(unit.picosecond))
    sim.reporters.append(CheckpointReporter(
        os.path.join(OUTPUT_DIR, "chk.ckp"), chk_steps))

    t0 = time.time()
    completed = 0
    next_report = steps_total // 10

    while completed < steps_total:
        batch = min(STEPS_PER_FRAME, steps_total - completed)
        sim.step(batch)
        completed += batch
        if completed >= next_report:
            pct = int(completed / steps_total * 100)
            state = sim.context.getState(getEnergy=True)
            pe = state.getPotentialEnergy().value_in_unit(unit.kilojoules_per_mole)
            elapsed = time.time() - t0
            eta = elapsed / (completed/steps_total) - elapsed if completed > 0 else 0
            log_msg(f"  [{pct:3d}%] {completed*DT.value_in_unit(unit.picosecond):.0f} ps PE={pe:.0f} ETA={eta/60:.0f}min")
            next_report = int((completed // (steps_total//10) + 1) * steps_total // 10)

    sim.reporters.clear()
    wall = time.time() - t0
    log_msg(f"Production done: {wall:.0f}s ({wall/60:.1f} min)")
    return wall

def _load_authoritative_md_values():
    """Load manuscript-authoritative PBC-corrected values (MDAnalysis pipeline)
    from md_integration_summary.json. Returns (rmsd_mean, rg_mean) or (None, None)."""
    candidates = [
        os.path.join(OUTPUT_DIR, "md_integration_summary.json"),
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "md_integration_summary.json"),
    ]
    for path in candidates:
        if os.path.exists(path):
            try:
                with open(path) as f:
                    d = json.load(f)
                apo = d.get("production_apo", {})
                return apo.get("backbone_rmsd_mean"), apo.get("rg_mean")
            except Exception as e:
                log_msg(f"Warning: could not read authoritative MD values from {path}: {e}")
    log_msg("Warning: md_integration_summary.json not found; manuscript-authoritative values omitted.")
    return None, None


def run_analysis(traj_path, top_path):
    log_msg("--- Analysis ---")
    traj = md.load(traj_path, top=top_path)
    log_msg(f"Trajectory: {traj.n_frames} frames, {traj.n_atoms} atoms")

    protein_ca = traj.topology.select("protein and name CA")
    bpa_atoms = traj.topology.select(f"resname {BPA_RESNAME}")
    if len(bpa_atoms) == 0:
        for alt in ["UNL", "LIG", "UNK"]:
            bpa_atoms = traj.topology.select(f"resname {alt}")
            if len(bpa_atoms) > 0: break

    # RMSD
    rmsd_protein = md.rmsd(traj, traj, 0, atom_indices=protein_ca) * 10.0
    if len(bpa_atoms) > 0:
        rmsd_bpa = md.rmsd(traj, traj, 0, atom_indices=bpa_atoms) * 10.0
    else:
        rmsd_bpa = np.zeros(traj.n_frames)

    # RMSF
    traj_super = traj.superpose(traj, frame=0, atom_indices=protein_ca)
    rmsf = md.rmsf(traj_super, traj_super, 0, atom_indices=protein_ca) * 10.0

    # Rg
    rg = md.compute_rg(traj) * 10.0

    # BPA distance
    if len(bpa_atoms) > 0:
        bpa_com = traj.xyz[:, bpa_atoms].mean(axis=1)
        ca_com = traj.xyz[:, protein_ca].mean(axis=1)
        bpa_dist = np.linalg.norm(bpa_com - ca_com, axis=1) * 10.0
    else:
        bpa_dist = np.zeros(traj.n_frames)

    time_ps = np.arange(0, traj.n_frames) * STEPS_PER_FRAME * DT.value_in_unit(unit.picosecond)

    # Save CSVs
    with open(os.path.join(OUTPUT_DIR, "rmsd_analysis.csv"), "w") as f:
        f.write("Time_ps,RMSD_protein,RMSD_BPA\n")
        for t, rp, rb in zip(time_ps, rmsd_protein, rmsd_bpa):
            f.write(f"{t:.18e},{rp:.18e},{rb:.18e}\n")

    with open(os.path.join(OUTPUT_DIR, "rmsf_per_residue.csv"), "w") as f:
        f.write("Residue,RMSF_Angstrom\n")
        for i, r in enumerate(rmsf, 1):
            f.write(f"{i},{r:.18e}\n")

    with open(os.path.join(OUTPUT_DIR, "rg_analysis.csv"), "w") as f:
        f.write("Time_ps,Rg_Angstrom\n")
        for t, r in zip(time_ps, rg):
            f.write(f"{t:.18e},{r:.18e}\n")

    with open(os.path.join(OUTPUT_DIR, "bpa_distance.csv"), "w") as f:
        f.write("Time_ps,BPA_distance_Angstrom\n")
        for t, d in zip(time_ps, bpa_dist):
            f.write(f"{t:.18e},{d:.18e}\n")

    auth_rmsd, auth_rg = _load_authoritative_md_values()

    summary = {
        "_note": "MDTraj-generated values. RMSD computed without Cα alignment (superpose) → inflated by rigid-body rotation/translation. Rg computed on full system (protein + solvent + ions). These values are NOT used in the manuscript. The authoritative values (PBC-corrected MDAnalysis pipeline with proper Cα alignment and protein-only Rg) are read from md_integration_summary.json and recorded under the *__MDAnalysis_manuscript keys when available.",
        "simulation_ns": SIMULATION_NS,
        "n_frames": int(traj.n_frames),
        "n_ca": int(len(protein_ca)),
        "n_bpa": int(len(bpa_atoms)),
        "rmsd_protein_mean": round(float(rmsd_protein.mean()), 3),
        "rmsd_protein_std": round(float(rmsd_protein.std()), 3),
        "rmsd_bpa_mean": round(float(rmsd_bpa.mean()), 3),
        "rmsd_bpa_std": round(float(rmsd_bpa.std()), 3),
        "rmsf_mean": round(float(rmsf.mean()), 3),
        "rmsf_max": round(float(rmsf.max()), 3),
        "rmsf_min": round(float(rmsf.min()), 3),
        "rmsf_max_residue": int(np.argmax(rmsf) + 1),
        "rg_mean": round(float(rg.mean()), 2),
        "rg_std": round(float(rg.std()), 2),
        "bpa_dist_mean": round(float(bpa_dist.mean()), 2),
        "bpa_dist_std": round(float(bpa_dist.std()), 2),
    }
    if auth_rmsd is not None:
        summary["rmsd_protein_mean__MDAnalysis_manuscript"] = auth_rmsd
    if auth_rg is not None:
        summary["rg_mean__MDAnalysis_manuscript"] = auth_rg
    with open(os.path.join(OUTPUT_DIR, "analysis_summary.json"), "w") as f:
        json.dump(summary, f, indent=2, default=float)

    log_msg(f"  RMSD protein: {summary['rmsd_protein_mean']} ± {summary['rmsd_protein_std']} Å")
    log_msg(f"  RMSD BPA: {summary['rmsd_bpa_mean']} ± {summary['rmsd_bpa_std']} Å")
    log_msg(f"  RMSF mean: {summary['rmsf_mean']} Å, max: {summary['rmsf_max']} Å (res {summary['rmsf_max_residue']})")
    log_msg(f"  Rg: {summary['rg_mean']} ± {summary['rg_std']} Å")
    log_msg(f"  BPA distance: {summary['bpa_dist_mean']} ± {summary['bpa_dist_std']} Å")
    return summary

def main():
    global OUTPUT_DIR
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", default=".")
    parser.add_argument("--analysis-only", action="store_true")
    args = parser.parse_args()
    OUTPUT_DIR = args.output_dir
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    if args.analysis_only:
        run_analysis(os.path.join(OUTPUT_DIR, "trajectory.dcd"),
                     os.path.join(OUTPUT_DIR, "topology.pdb"))
        return

    # Build
    system, topology, positions = build_system()

    # Platform
    platform = Platform.getPlatformByName("CPU")
    integrator = LangevinMiddleIntegrator(TEMP_END_K*unit.kelvin, FRICTION, DT)
    sim = Simulation(topology, system, integrator, platform)
    sim.context.setPositions(positions)

    # Minimize
    run_minimization(sim)

    # NVT
    run_nvt(sim)

    # NPT with restraints
    positions = sim.context.getState(getPositions=True).getPositions(asNumpy=True)
    ca_idx, bpa_idx = add_restraints(system, topology, positions)
    run_npt(sim)

    # Production
    prod_steps = int(SIMULATION_NS * 1000.0 / DT.value_in_unit(unit.picosecond))
    run_production(sim, topology, ca_idx, bpa_idx)

    # Save final
    state = sim.context.getState(getPositions=True)
    PDBFile.writeFile(topology, state.getPositions(),
                      open(os.path.join(OUTPUT_DIR, "final.pdb"), "w"))

    # Analysis
    run_analysis(os.path.join(OUTPUT_DIR, "trajectory.dcd"),
                 os.path.join(OUTPUT_DIR, "topology.pdb"))

    log_msg("=" * 60)
    log_msg("MD SIMULATION COMPLETE")
    log_msg("=" * 60)

if __name__ == "__main__":
    main()