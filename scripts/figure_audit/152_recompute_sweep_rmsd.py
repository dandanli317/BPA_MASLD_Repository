#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""152_recompute_sweep_rmsd.py -- RMSD with the reference in the correct atom order.

Meeko writes the ligand PDBQT in torsion-tree order, so the pose files do not follow the atom
order of the crystal PDB.  Comparing the two directly inflates the RMSD.  The reference must be
the meeko PDBQT itself (same order as every pose Vina returns), and that is what this script
uses to recompute the sweep results.
"""

import glob
import io
import os
import sys

import numpy as np

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = r"D:\DSH Desktop\BPA与MASLD"
TMP = os.path.join(os.environ.get("TEMP", "."), "bpa_vina")
LIG = os.path.join(BASE, "tools", "docking", "brl49653_meeko.pdbqt")
OUT = os.path.join(BASE, "results", "docking")
CUT = 2.0


def heavy(lines):
    return np.array([[float(l[30:38]), float(l[38:46]), float(l[46:54])]
                     for l in lines if l.startswith(("ATOM", "HETATM"))
                     and l[77:79].strip() not in ("H", "HD", "HS")])


ref = heavy(open(LIG, encoding="utf-8", errors="replace").read().splitlines())
print("reference (meeko ligand, heavy atoms): %d" % len(ref))


def models(path):
    out, cur = [], []
    for line in open(path, encoding="utf-8", errors="replace"):
        if line.startswith("MODEL"):
            cur = []
        elif line.startswith("ENDMDL"):
            if cur:
                out.append(cur)
            cur = []
        elif line.startswith(("ATOM", "HETATM")):
            cur.append(line)
    if cur:
        out.append(cur)
    return out


rows = []
for f in sorted(glob.glob(os.path.join(TMP, "pose_*_*.pdbqt"))):
    name = os.path.basename(f)[5:-6]              # strip pose_ and .pdbqt
    variant, seed = name.rsplit("_", 1)
    if variant.startswith("seed"):
        continue
    ms = models(f)
    rms = []
    for m in ms[:9]:
        h = heavy(m)
        rms.append(float(np.sqrt(((ref - h) ** 2).sum(1).mean()))
                   if len(h) == len(ref) else float("nan"))
    if not rms:
        continue
    log = os.path.join(TMP, "log_%s_%s.txt" % (variant, seed))
    score = float("nan")
    if os.path.exists(log):
        for line in open(log, encoding="utf-8", errors="replace"):
            s = line.split()
            if len(s) in (3, 4) and s[0].isdigit() and s[1].count(".") == 1:
                try:
                    score = float(s[1])
                except ValueError:
                    pass
                break
    rows.append((variant, int(seed), score, rms[0], float(np.nanmin(rms))))

rows.sort(key=lambda r: (r[0], r[1]))
csv_path = os.path.join(OUT, "protocol_sweep.csv")
with open(csv_path, "w", encoding="utf-8", newline="") as fh:
    fh.write("variant,seed,top_score_kcal_mol,top_pose_rmsd_A,best_of_9_rmsd_A\n")
    for r in rows:
        fh.write("%s,%d,%.2f,%.2f,%.2f\n" % r)

print("\n%-24s %-6s %7s %8s %10s" % ("variant", "seed", "score", "top RMSD", "best-of-9"))
for r in rows:
    print("%-24s %-6d %7.2f %8.2f %10.2f" % (r[0], r[1], r[2], r[3], r[4]))

print("\nsummary")
variants = sorted({r[0] for r in rows})
for v in variants:
    sub = [r for r in rows if r[0] == v]
    tops = [r[3] for r in sub]
    bests = [r[4] for r in sub]
    ok = sum(1 for t in tops if t <= CUT)
    print("  %-24s top %.2f +/- %.2f (pass %d/%d)   best-of-9 %.2f +/- %.2f (pass %d/%d)"
          % (v, np.mean(tops), np.std(tops), ok, len(tops),
             np.mean(bests), np.std(bests),
             sum(1 for b in bests if b <= CUT), len(bests)))
print("\nwrote %s" % csv_path)
