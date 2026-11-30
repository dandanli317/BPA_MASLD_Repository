#!/usr/bin/env python3
"""Virtual screening: BPA analogs vs PPARG using meeko + Vina"""
import os, sys, json, csv, re
from pathlib import Path

# Monkey-patch for RDKit compatibility with meeko 0.7
import rdkit.Chem.rdchem
rdkit.Chem.rdchem.Mol.HasQuery = lambda self: False

from rdkit import Chem
from rdkit.Chem import AllChem
from meeko import MoleculePreparation

WORKDIR = "/workspace/results/virtual_screening"
RECEPTOR_PDBQT = "/workspace/results/docking/2PRG_clean_vina.pdbqt"
VINA_CONFIG = "/workspace/results/virtual_screening/vina_config_vs_corrected.txt"

# Read Vina config
cfg = open(VINA_CONFIG).read()
cx = float(re.search(r"center_x\s*=\s*(-?[\d.]+)", cfg).group(1))
cy = float(re.search(r"center_y\s*=\s*(-?[\d.]+)", cfg).group(1))
cz = float(re.search(r"center_z\s*=\s*(-?[\d.]+)", cfg).group(1))
sx = float(re.search(r"size_x\s*=\s*(-?[\d.]+)", cfg).group(1))
sy = float(re.search(r"size_y\s*=\s*(-?[\d.]+)", cfg).group(1))
sz = float(re.search(r"size_z\s*=\s*(-?[\d.]+)", cfg).group(1))
print(f"Grid: center=({cx},{cy},{cz}) size=({sx},{sy},{sz})")

# Step 1: SDF -> PDBQT via meeko
print("\n[*] SDF -> PDBQT (meeko)")
preparator = MoleculePreparation()
sdf_files = sorted(Path(WORKDIR).glob("*.sdf"))

for sp in sdf_files:
    nm = sp.stem
    pp = Path(WORKDIR) / f"{nm}.pdbqt"
    if pp.exists():
        continue
    try:
        supplier = Chem.SDMolSupplier(str(sp), removeHs=False)
        mol = next(iter(supplier)) if supplier else None
        if mol is None:
            print(f"  [!] {nm}: parse failed")
            continue
        # Convert to clean mol via SMILES to avoid query features
        smi = Chem.MolToSmiles(mol)
        clean_mol = Chem.MolFromSmiles(smi)
        clean_mol = Chem.AddHs(clean_mol)
        AllChem.EmbedMolecule(clean_mol, randomSeed=42)
        AllChem.MMFFOptimizeMolecule(clean_mol)
        # meeko preparation
        preparator.prepare(clean_mol)
        pdbqt_str = preparator.write_pdbqt_string()
        with open(pp, "w") as f:
            f.write(pdbqt_str)
        print(f"  [{nm}] OK ({len(pdbqt_str)} chars)")
    except Exception as e:
        print(f"  [!] {nm}: {e}")

# Step 2: Vina docking
print("\n[*] Vina docking")
from vina import Vina
v = Vina(sf_name="vina")
v.set_receptor(str(RECEPTOR_PDBQT))
v.compute_vina_maps(center=[cx, cy, cz], box_size=[sx, sy, sz])

results = []
for pp in sorted(Path(WORKDIR).glob("*.pdbqt")):
    nm = pp.stem
    op = Path(WORKDIR) / f"{nm}_docked.pdbqt"
    if op.exists():
        for line in open(op):
            if "VINA RESULT" in line:
                e = float(line.split()[3])
                results.append({"name": nm, "energy": e})
                print(f"  [{nm}] cached: {e:.2f}")
                break
        continue
    try:
        v.set_ligand_from_file(str(pp))
        v.dock(exhaustiveness=16, n_poses=3)
        e = v.energies(n_poses=1)[0][0]
        results.append({"name": nm, "energy": e})
        v.write_poses(str(op), n_poses=1, overwrite=True)
        print(f"  [{nm}] {e:.2f}")
    except Exception as e:
        print(f"  [!] {nm}: {e}")
        results.append({"name": nm, "energy": None, "error": str(e)})

# Step 3: Save results
results.sort(key=lambda x: x.get("energy") if x.get("energy") is not None else 999)
with open(Path(WORKDIR) / "vina_results.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["Rank", "Name", "Vina_Energy_kcal_mol", "Status"])
    for i, r in enumerate(results):
        e = r.get("energy")
        w.writerow([i+1, r["name"], f"{e:.2f}" if e is not None else "FAILED",
                     "OK" if e is not None else r.get("error", "FAILED")])

with open(Path(WORKDIR) / "vina_results.json", "w") as f:
    json.dump(results, f, indent=2)

print(f"\n{'='*60}")
print(f"Virtual Screening Complete: {len(results)} compounds")
print(f"{'Rank':<5s} {'Name':<22s} {'Energy':>8s}")
print("-" * 40)
for i, r in enumerate(results):
    e = r.get("energy")
    print(f"{i+1:<5d} {r['name']:<22s} {'FAILED' if e is None else f'{e:8.2f}'}")