#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""191_find_s7c_criterion.py -- which distance criterion reproduces the deposited Table S7C?

The recomputation with the 3.5 A heavy-atom criterion gives Gln444 33.7 % at the H11 site where
the deposit reports 96.5 %.  A criterion mismatch is the likely cause, so the occupancy is
recomputed at several cutoffs and compared with the deposited numbers.
"""

import io
import os
import shutil
import sys
import tempfile

import numpy as np

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

import mdtraj as md

BASE = r"D:\DSH Desktop\BPA与MASLD"
XTC = os.path.join(BASE, "BPA-md-50ns", "md.xtc")
TOPO = os.path.join(BASE, "BPA_MASLD_Repository", "data", "md50", "topology_from_top.pdb")
TL = os.path.join(BASE, "results_md50", "site_timeline.npz")

tmp = tempfile.mkdtemp(prefix="s7c_c_")
shutil.copy2(XTC, os.path.join(tmp, "md.xtc"))
shutil.copy2(TOPO, os.path.join(tmp, "top.pdb"))
traj = md.load(os.path.join(tmp, "md.xtc"), top=os.path.join(tmp, "top.pdb"), stride=5)

lig = [r for r in traj.topology.residues if r.name in ("BPA", "UNL", "LIG")][0]
lig_atoms = np.array([a.index for a in lig.atoms if a.element.symbol != "H"])
prot = traj.topology.select("protein and not element H")
res_of_atom = np.array([traj.topology.atom(i).residue.index for i in prot])
res_seq = {}
for i in prot:
    r = traj.topology.atom(i).residue
    res_seq.setdefault(r.index, r.resSeq)

mind = np.empty((traj.n_frames, len(prot)))
for f in range(traj.n_frames):
    lig_xyz = traj.xyz[f, lig_atoms, :]
    prot_xyz = traj.xyz[f, prot, :]
    mind[f] = np.linalg.norm(prot_xyz[:, None, :] - lig_xyz[None, :, :], axis=2).min(axis=1)

S = np.load(TL, allow_pickle=True)
site = S["site"][::5][: traj.n_frames]
mA, mB = site == "site A", site == "site B"

TARGET = {444: 96.5, 447: 83.6, 443: 75.7, 440: 60.6, 448: 42.6, 451: 35.4, 441: 30.6,
          252: 43.2, 256: 42.6, 280: 41.9, 255: 40.9, 277: 39.7, 259: 38.4, 253: 33.2}

print("%-6s %-5s %8s | %s" % ("cut", "unit", "residue", "occupancy (%)"))
for cutoff in (0.35, 0.40, 0.45, 0.50, 0.55, 0.60):
    line = []
    for resid, dep in TARGET.items():
        ri = [k for k, v in res_seq.items() if v == resid]
        if not ri:
            continue
        m = res_of_atom == ri[0]
        state = mA if resid in (444, 447, 443, 440, 448, 451, 441) else mB
        occ = float((mind[state][:, m].min(axis=1) <= cutoff).mean()) * 100
        line.append("%d:%5.1f/%4.1f" % (resid, occ, dep))
    print("  %.2f nm (%3.1f A)" % (cutoff, cutoff * 10))
    print("     " + "  ".join(line))

print("\nreported in the manuscript: 3.5 A heavy-atom criterion (Table S7C note)")
print("deposited site-A occupancy for the four H11 contact residues, by cutoff")
for cutoff in (0.35, 0.40, 0.45, 0.50):
    vals = []
    for resid in (444, 447, 443, 440):
        ri = [k for k, v in res_seq.items() if v == resid][0]
        m = res_of_atom == ri
        vals.append("%d:%5.1f" % (resid, 100 * float((mind[mA][:, m].min(axis=1) <= cutoff).mean())))
    print("  %.2f nm : %s" % (cutoff, "  ".join(vals)))
