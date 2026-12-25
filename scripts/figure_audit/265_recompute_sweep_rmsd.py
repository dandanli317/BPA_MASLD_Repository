#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""265_recompute_sweep_rmsd.py -- fix the BRL-49653 RMSD in the box-centre sweep.

263 compared each pose against the crystal PDB, whose atom order differs from Meeko's torsion-tree
order, so the top pose read as 4.7 A although it is the crystal pose (1.3 A with the reference in the
right order).  Script 152 hit the same trap for the original sweep and fixed it by taking the
reference from the Meeko PDBQT itself.  This does the same for the new sweep, using the pose files
already written, so nothing is re-docked.
"""

import csv
import glob
import io
import os
import sys
import tempfile

import numpy as np

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = r"D:\DSH Desktop\BPA与MASLD"
CSV = os.path.join(BASE, "results", "docking", "box_centre_sweep.csv")
LIG = os.path.join(BASE, "tools", "docking", "brl49653_meeko.pdbqt")
TMP = os.path.join(tempfile.gettempdir(), "bpa_box_sweep")


def heavy(lines):
    return np.array([[float(l[30:38]), float(l[38:46]), float(l[46:54])]
                     for l in lines if l.startswith(("ATOM", "HETATM"))
                     and l[77:79].strip() not in ("H", "HD", "HS")])


REF = heavy(open(LIG, encoding="utf-8", errors="replace").read().splitlines())
print("reference heavy atoms (meeko order): %d" % len(REF))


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


rows = list(csv.DictReader(open(CSV, encoding="utf-8-sig")))
fixed = 0
for r in rows:
    if r["ligand"] != "BRL":
        continue
    p = os.path.join(TMP, "%s_BRL_%s.pdbqt" % (r["label"], r["seed"]))
    if not os.path.exists(p):
        print("missing pose: %s" % p)
        continue
    ms = models(p)
    rms = []
    for m in ms[:9]:
        h = heavy(m)
        rms.append(float(np.sqrt(((REF - h) ** 2).sum(1).mean()))
                   if len(h) == len(REF) else float("nan"))
    if rms:
        r["rmsd_top"] = "%.3f" % rms[0]
        r["rmsd_best"] = "%.3f" % float(np.nanmin(rms))
        fixed += 1

with open(CSV, "w", encoding="utf-8", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)
print("recomputed %d BRL rows" % fixed)

for lab in ("line_000", "line_025", "line_050", "line_075", "line_100"):
    vals = [float(r["rmsd_top"]) for r in rows if r["label"] == lab and r["ligand"] == "BRL"]
    if vals:
        print("  %-10s top RMSD mean %.2f  pass %d/%d"
              % (lab, float(np.mean(vals)), sum(1 for v in vals if v <= 2.0), len(vals)))
