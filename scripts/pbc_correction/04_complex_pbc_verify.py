#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""PBC-corrected re-analysis of the BPA-PPARG complex 100 ps NVT trajectory."""
import os, json
import numpy as np
import mdtraj as md

RUN = r"D:\DSH Desktop\BPA与MASLD\results\md_simulation\mmpbsa\md_run"
os.chdir(RUN)

# Try dry trajectory first (protein + BPA, no water), fallback to full system
topo_path = None; xtc_path = None
for top, xtc in [("complex_dry.pdb", "nvt_dry.xtc"), ("nvt.gro", "nvt.xtc")]:
    try:
        t = md.load(xtc, top=top)
        topo_path, xtc_path = top, xtc
        break
    except Exception as e:
        print(f"  {top}+{xtc}: FAIL {e}")

traj = md.load(xtc_path, top=topo_path)
print(f"Loaded {xtc_path} with {topo_path}: {traj.n_frames} frames x {traj.n_atoms} atoms")
print(f"Box (Ang): {traj.unitcell_lengths.mean(axis=0)*10}")

topo = traj.topology
prot = topo.select("protein")
ca = topo.select("protein and name CA")
bpa = topo.select("resname BPA")
resseq = np.array([topo.atom(i).residue.resSeq for i in ca])
print(f"protein atoms={len(prot)}, CA={len(ca)}, BPA atoms={len(bpa)}")

dt_ps = 1.0
time_ns = np.arange(traj.n_frames) * dt_ps / 1000.0

def rmsd_of(t, idx):
    return md.rmsd(t, t, frame=0, atom_indices=idx) * 10.0

# ---- OLD (raw, no PBC fix) ----
raw_rmsd = rmsd_of(traj, ca)
raw_lig = rmsd_of(traj, bpa) if len(bpa) else np.zeros(traj.n_frames)
raw_rg = md.compute_rg(traj.atom_slice(prot)) * 10.0

# ---- PBC fix ----
img = traj.image_molecules(inplace=False)
img_rmsd = rmsd_of(img, ca)
img_lig = rmsd_of(img, bpa) if len(bpa) else np.zeros(traj.n_frames)
img_rg = md.compute_rg(img.atom_slice(prot)) * 10.0
al = img.superpose(img, frame=0, atom_indices=ca)
img_rmsf = md.rmsf(al, al, frame=0, atom_indices=ca) * 10.0

print("\n=== Complex (BPA-PPARG, 100 ps NVT) — raw vs PBC-corrected ===")
print(f"{'Metric':<28s}{'raw':>12s}{'PBC-fixed':>12s}")
print(f"{'Backbone RMSD mean (Ang)':<28s}{raw_rmsd.mean():>12.2f}{img_rmsd.mean():>12.2f}")
print(f"{'Ligand (BPA) RMSD mean (Ang)':<28s}{raw_lig.mean():>12.2f}{img_lig.mean():>12.2f}")
print(f"{'Rg mean (Ang, protein)':<28s}{raw_rg.mean():>12.2f}{img_rg.mean():>12.2f}")
print(f"{'RMSF max (Ang)':<28s}{'':>12s}{img_rmsf.max():>12.2f}")
print(f"{'RMSF mean (Ang)':<28s}{'':>12s}{img_rmsf.mean():>12.2f}")

# old manuscript values for reference
print("\n=== Old manuscript values ===")
print("  Backbone RMSD 8.45 Ang, Ligand RMSD 2.21 Ang, Rg 24.02 Ang")

# save arrays for downstream use
np.save(os.path.join(RUN, "_cplx_rmsd.npy"), img_rmsd)
np.save(os.path.join(RUN, "_cplx_lig.npy"), img_lig)
np.save(os.path.join(RUN, "_cplx_rg.npy"), img_rg)
np.save(os.path.join(RUN, "_cplx_rmsf.npy"), img_rmsf)
np.save(os.path.join(RUN, "_cplx_resseq.npy"), resseq)
print("\nSaved _cplx_*.npy arrays")
