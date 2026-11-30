#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Clean, isolated test to settle the correct PBC-fixed RMSF/Rg and check
whether md.rmsd mutates / image_molecules is deterministic."""
import os
import numpy as np
import mdtraj as md

RUN = r"D:\DSH Desktop\BPA与MASLD\results\md_simulation\run"
os.chdir(RUN)

def metrics():
    traj = md.load("md_50ns.xtc", top="solv_ions.gro")
    topo = traj.topology
    prot = topo.select("protein")
    ca = topo.select("protein and name CA")
    img = traj.image_molecules(inplace=False)
    # RMSF (superpose then rmsf)
    al = img.superpose(img, frame=0, atom_indices=ca)
    rmsf = md.rmsf(al, al, frame=0, atom_indices=ca) * 10.0
    rmsd = md.rmsd(img, img, frame=0, atom_indices=ca) * 10.0
    rg = md.compute_rg(img.atom_slice(prot)) * 10.0
    return rmsd.mean(), rmsf.max(), rg.mean()

print("Run 1:", [f"{v:.3f}" for v in metrics()])
print("Run 2:", [f"{v:.3f}" for v in metrics()])
print("Run 3:", [f"{v:.3f}" for v in metrics()])

# test md.rmsd mutation
traj = md.load("md_50ns.xtc", top="solv_ions.gro")
topo = traj.topology
prot = topo.select("protein"); ca = topo.select("protein and name CA")
img = traj.image_molecules(inplace=False)
before = img.xyz.copy()
_ = md.rmsd(img, img, frame=0, atom_indices=ca)
after = img.xyz
print("md.rmsd mutates image_molecules trajectory?", not np.allclose(before, after))
