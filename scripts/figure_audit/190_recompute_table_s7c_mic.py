#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""190_recompute_table_s7c_mic.py -- the same recomputation, with periodic images removed.

The first attempt gave contact occupancies well below the deposited ones because the trajectory
coordinates are wrapped and the distances were computed across the box.  Here every ligand-protein
vector is reduced to its minimum image before the distance is taken, which is what the deposited
analysis did.

    site A / site B / all-frame occupancies per residue, 3.5 A heavy-atom criterion
    hydrogen-bond occupancy from the deposit checked against the recomputed contact occupancy
"""

import csv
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
OUT = os.path.join(BASE, "results_md50", "table_s7c_recomputed.csv")
CUTOFF = 0.35
STRIDE = 5

tmp = tempfile.mkdtemp(prefix="s7c_")
xtc_t = os.path.join(tmp, "md.xtc")
top_t = os.path.join(tmp, "top.pdb")
shutil.copy2(XTC, xtc_t)
shutil.copy2(TOPO, top_t)

traj = md.load(xtc_t, top=top_t, stride=STRIDE)
print("loaded %d frames, %d atoms" % (traj.n_frames, traj.n_atoms))
print("box lengths (nm):", np.round(traj.unitcell_lengths[0], 3),
      "angles:", np.round(traj.unitcell_angles[0], 2))

lig = [r for r in traj.topology.residues if r.name in ("BPA", "UNL", "LIG")][0]
lig_atoms = np.array([a.index for a in lig.atoms if a.element.symbol != "H"])
prot = traj.topology.select("protein and not element H")
res_of_atom = np.array([traj.topology.atom(i).residue.index for i in prot])
res_info = {}
for i in prot:
    r = traj.topology.atom(i).residue
    res_info.setdefault(r.index, (r.resSeq, r.name))

# minimum image: subtract the box vector component in every direction
lengths = traj.unitcell_lengths
mind = np.empty((traj.n_frames, len(prot)))
for f in range(traj.n_frames):
    lig_xyz = traj.xyz[f, lig_atoms, :]
    prot_xyz = traj.xyz[f, prot, :]
    delta = prot_xyz[:, None, :] - lig_xyz[None, :, :]
    delta -= lengths[f] * np.round(delta / lengths[f])
    mind[f] = np.linalg.norm(delta, axis=2).min(axis=1)

contact = mind <= CUTOFF

S = np.load(TL, allow_pickle=True)
site = S["site"][::STRIDE][: traj.n_frames]
st = {"siteA": site == "site A", "siteB": site == "site B"}
print("frames: siteA %d, siteB %d, unbound %d of %d"
      % (st["siteA"].sum(), st["siteB"].sum(), (site == "unbound").sum(), traj.n_frames))

rows = []
for ri, (resseq, resname) in sorted(res_info.items(), key=lambda kv: kv[1][0]):
    m = res_of_atom == ri
    cA = contact[st["siteA"]][:, m].any(axis=1) if st["siteA"].any() else np.zeros(0, bool)
    cB = contact[st["siteB"]][:, m].any(axis=1) if st["siteB"].any() else np.zeros(0, bool)
    occA = float(cA.mean()) if len(cA) else 0.0
    occB = float(cB.mean()) if len(cB) else 0.0
    if occA == 0 and occB == 0:
        continue
    rows.append((resseq, resname, occA, occB, float(contact[:, m].any(axis=1).mean())))

rows.sort(key=lambda r: -max(r[2], r[3]))
with open(OUT, "w", encoding="utf-8", newline="") as fh:
    fh.write("resSeq,resName,occupancy_siteA,occupancy_siteB,occupancy_all_frames\n")
    for r in rows:
        fh.write("%d,%s,%.4f,%.4f,%.4f\n" % r)
print("wrote %s (%d residues)" % (OUT, len(rows)))

print("\n  %-6s %-5s %8s %8s %8s | %s" % ("resSeq", "name", "siteA %", "siteB %", "all %",
                                           "deposited A/B"))
DEP = {444: (96.5, 0.0), 447: (83.6, 0.0), 443: (75.7, 0.1), 440: (60.6, 0.3),
       252: (0.0, 43.2), 256: (0.0, 42.6), 448: (42.6, 0.0), 280: (0.0, 41.9),
       255: (0.0, 40.9), 277: (0.0, 39.7), 259: (0.0, 38.4), 451: (35.4, 0.0),
       253: (0.0, 33.2), 441: (30.6, 0.1)}
for r in rows[:18]:
    dep = "%.1f / %.1f" % DEP[r[0]] if r[0] in DEP else ""
    print("  %-6d %-5s %8.1f %8.1f %8.1f | %s"
          % (r[0], r[1], 100 * r[2], 100 * r[3], 100 * r[4], dep))

occ = {r[0]: r for r in rows}
print("\nhydrogen bond versus recomputed contact")
bad = 0
for row in csv.DictReader(open(os.path.join(BASE, "results_md50", "site_hbonds.csv"),
                               encoding="utf-8-sig")):
    resid = int(row["protein_resid"])
    for state, key in (("siteA", 2), ("siteB", 3)):
        h = float(row["occupancy_" + state])
        if h <= 0 or resid not in occ:
            continue
        c = occ[resid][key]
        flag = "" if h <= c + 1e-9 else "   <-- exceeds contact"
        if h > c + 1e-9:
            bad += 1
        print("  %-4d %-4s %-6s H-bond %.3f  contact %.3f%s"
              % (resid, occ[resid][1], state, h, c, flag))
print("\n  pairs where a hydrogen bond exceeds contact: %d" % bad)
