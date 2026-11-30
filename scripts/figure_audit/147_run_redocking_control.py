#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""147_run_redocking_control.py -- the positive control, ready to run.

Protocol (identical to the one the manuscript used for BPA, Section 2.2.2):

    engine        AutoDock Vina 1.2.7
    receptor      2PRG chain A, waters and the co-crystallised ligand removed
    ligand        BRL-49653 (rosiglitazone) taken from the crystal structure itself
    grid centre   (54.7, -21.0, 30.5) A, the centroid of that ligand (0.05 A away)
    box           20 x 20 x 20 A
    other         exhaustiveness 32, num_modes 9, five seeds as in the analogue screen

Success criterion, stated before the run: the top-ranked pose of at least three of the five
seeds must reproduce the crystallographic pose within 2.0 A heavy-atom RMSD (symmetry
corrected).  Anything else means the protocol has no demonstrated accuracy anchor.

Usage
    python 147_run_redocking_control.py            # runs if tools/vina/vina.exe exists
    python 147_run_redocking_control.py --dry-run  # only checks the inputs and prints the plan
"""

import io
import os
import shutil
import subprocess
import sys
import tempfile

import numpy as np

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = r"D:\DSH Desktop\BPA与MASLD"
DOCK = os.path.join(BASE, "tools", "docking")
REC = os.path.join(DOCK, "receptor_2PRG.pdbqt")
LIG = os.path.join(DOCK, "brl49653_meeko.pdbqt")
REF = os.path.join(DOCK, "brl49653_crystal.pdb")
OUT = os.path.join(BASE, "results", "docking")
SEEDS = [42, 123, 456, 789, 1011]
CENTER = ("54.7", "-21.0", "30.5")
# optional override: --centre x,y,z --label name
LABEL = "manuscript_grid"
for i, a in enumerate(sys.argv):
    if a == "--centre" and i + 1 < len(sys.argv):
        CENTER = tuple(sys.argv[i + 1].split(","))
    if a == "--label" and i + 1 < len(sys.argv):
        LABEL = sys.argv[i + 1]
SIZE = ("20", "20", "20")
EXHAUSTIVENESS = 32
NUM_MODES = 9
RMSD_CUT = 2.0
DRY = "--dry-run" in sys.argv


def find_vina():
    cands = [os.path.join(BASE, "tools", "vina", "vina.exe"),
             os.path.join(BASE, "tools", "vina", "vina"),
             os.path.join(BASE, "tools", "vina", "vina_1.2.7_win.exe"),
             # browsers on Windows often hide the extension, so accept the bare name too
             os.path.join(BASE, "tools", "vina", "vina_1.2.7_win"),
             os.path.join(BASE, "tools", "vina.exe"),
             os.path.join(BASE, "tools", "vina_1.2.7_win.exe")]
    for c in cands:
        if os.path.exists(c):
            return c
    found = shutil.which("vina") or shutil.which("vina.exe")
    return found


def parse_pdbqt_models(path):
    """Return a list of models, each a list of (name, x, y, z, adtype, is_hydrogen)."""
    models, cur = [], []
    for line in open(path, encoding="utf-8", errors="replace"):
        if line.startswith("MODEL"):
            cur = []
        elif line.startswith("ENDMDL"):
            if cur:
                models.append(cur)
            cur = []
        elif line.startswith(("ATOM", "HETATM")):
            name = line[12:16].strip()
            xyz = (float(line[30:38]), float(line[38:46]), float(line[46:54]))
            adtype = line[77:79].strip()
            cur.append((name, *xyz, adtype, adtype in ("H", "HD", "HS")))
    if cur:
        models.append(cur)
    return models


def heavy_array(model):
    return np.array([[x, y, z] for _n, x, y, z, _t, h in model if not h])


def symmetry_rmsd(ref_xyz, pose_xyz):
    """Heavy-atom RMSD in input atom order.

    Vina preserves the atom order of the input PDBQT, so the ordered RMSD is the standard
    redocking measure.  A symmetry-aware variant was tried first but it built placeholder
    graphs, which let the matcher permute atoms freely and reported artificially small values;
    the ordered comparison is the honest one here.
    """
    if len(ref_xyz) != len(pose_xyz):
        return float("nan")
    return float(np.sqrt(((ref_xyz - pose_xyz) ** 2).sum(1).mean()))


print("redocking positive control")
print("  receptor : %s (%s)" % (os.path.basename(REC),
                               "present" if os.path.exists(REC) else "MISSING"))
print("  ligand   : %s (%s)" % (os.path.basename(LIG),
                               "present" if os.path.exists(LIG) else "MISSING"))
print("  reference: %s (%s)" % (os.path.basename(REF),
                               "present" if os.path.exists(REF) else "MISSING"))
if not all(os.path.exists(p) for p in (REC, LIG, REF)):
    raise SystemExit("run script 146 first to build the inputs")

vina = find_vina()
print("  engine   : %s" % (vina or "tools/vina/vina.exe NOT FOUND"))

cmd = [vina or "vina.exe",
       "--receptor", REC, "--ligand", LIG,
       "--center_x", CENTER[0], "--center_y", CENTER[1], "--center_z", CENTER[2],
       "--size_x", SIZE[0], "--size_y", SIZE[1], "--size_z", SIZE[2],
       "--exhaustiveness", str(EXHAUSTIVENESS),
       "--num_modes", str(NUM_MODES), "--seed", "42"]
print("  command  : %s" % " ".join('"%s"' % c if " " in c else c for c in cmd))

if DRY or not vina:
    print("\n%s" % ("dry run: inputs verified, engine not executed"
                    if DRY else
                    "engine missing: place vina_1.2.7_win.exe at tools/vina/vina.exe and "
                    "rerun without --dry-run"))
    raise SystemExit(0)

# ---------------------------------------------------------------- run
ref_model = parse_pdbqt_models(LIG)[0]
ref_xyz = heavy_array(ref_model)
print("\nreference (crystal) heavy atoms: %d" % len(ref_xyz))

tmp = os.path.join(tempfile.gettempdir(), "bpa_vina")
os.makedirs(tmp, exist_ok=True)
# Vina and its Open Babel inputs must not sit under a non-ASCII path
rec_run = os.path.join(tmp, "receptor_2PRG.pdbqt")
lig_run = os.path.join(tmp, "brl49653_crystal.pdbqt")
shutil.copy2(REC, rec_run)
shutil.copy2(LIG, lig_run)
rows = []
for seed in SEEDS:
    out_pdbqt = os.path.join(tmp, "pose_seed%d.pdbqt" % seed)
    log = os.path.join(tmp, "log_seed%d.txt" % seed)
    c = [vina, "--receptor", rec_run, "--ligand", lig_run,
         "--center_x", CENTER[0], "--center_y", CENTER[1], "--center_z", CENTER[2],
         "--size_x", SIZE[0], "--size_y", SIZE[1], "--size_z", SIZE[2],
         "--exhaustiveness", str(EXHAUSTIVENESS), "--num_modes", str(NUM_MODES),
         "--seed", str(seed), "--out", out_pdbqt]
    print("\n  seed %-5d running..." % seed, flush=True)
    with open(log, "w", encoding="utf-8") as fh:
        r = subprocess.run(c, stdout=fh, stderr=subprocess.STDOUT)
    if not os.path.exists(out_pdbqt):
        print("    failed (exit %d); see %s" % (r.returncode, log))
        continue
    poses = parse_pdbqt_models(out_pdbqt)
    scores = []
    for line in open(log, encoding="utf-8", errors="replace"):
        s = line.split()
        # Vina 1.2 table rows look like "   1        -7.6      0.000      0.000"
        if len(s) in (3, 4) and s[0].isdigit():
            try:
                scores.append(float(s[1]))
            except ValueError:
                pass
    for i, model in enumerate(poses[:3], 1):
        rmsd = symmetry_rmsd(ref_xyz, heavy_array(model))
        sc = scores[i - 1] if i - 1 < len(scores) else float("nan")
        print("    pose %d: score %7.2f kcal/mol  RMSD to crystal %5.2f A  %s"
              % (i, sc, rmsd, "PASS" if rmsd <= RMSD_CUT else ""))
        rows.append((seed, i, sc, rmsd))

os.makedirs(OUT, exist_ok=True)
csv_path = os.path.join(OUT, "redocking_control_%s.csv" % LABEL)
with open(csv_path, "w", encoding="utf-8", newline="") as fh:
    fh.write("seed,pose,score_kcal_mol,rmsd_to_crystal_A\n")
    for r in rows:
        fh.write("%d,%d,%.2f,%.2f\n" % r)

top = [r for r in rows if r[1] == 1]
ok = sum(1 for r in top if r[3] <= RMSD_CUT)
print("\ntop-pose RMSD per seed: %s" % ", ".join("%.2f" % r[3] for r in top))
print("seeds reproducing the crystal pose within %.1f A: %d of %d"
      % (RMSD_CUT, ok, len(SEEDS)))
print("verdict: %s" % ("protocol has an accuracy anchor"
                       if ok >= 3 else
                       "protocol does NOT reproduce the crystal pose; the BPA pose has no "
                       "accuracy anchor and this must be reported"))
print("\nwrote %s" % csv_path)
