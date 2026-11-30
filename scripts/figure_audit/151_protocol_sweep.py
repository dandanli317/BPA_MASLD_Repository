#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""151_protocol_sweep.py -- can this protocol be made to pass the 2 A redocking test?

Four variants are tried, all with the ligand-centred box (49.7, -37.0, 19.3) because the box
used in the manuscript does not contain the ligand at all (script 150):

    A  box 20 A, exhaustiveness 32                    reference point
    B  box 20 A, exhaustiveness 64                    more search
    C  box 20 A, exhaustiveness 32, pocket waters     crystallographic waters kept rigid
    D  box 24 A, exhaustiveness 32                    no truncation at the box edge

Five seeds per variant, everything else as in Section 2.2.2.  The reported quantity is the
heavy-atom RMSD between the crystallographic BRL-49653 pose and the pose Vina returns, in the
order of the input file, for the top-ranked pose and for the best of the nine returned modes.
The 2.0 A criterion is decided before the runs.
"""

import glob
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
SRC = os.path.join(DOCK, "2PRG.pdb")
LIG = os.path.join(DOCK, "brl49653_meeko.pdbqt")
REF = os.path.join(DOCK, "brl49653_crystal.pdb")
VINA = os.path.join(BASE, "tools", "vina", "vina.exe")
OUT = os.path.join(BASE, "results", "docking")
CENTRE = (49.7, -37.0, 19.3)
SEEDS = [42, 123, 456, 789, 1011]
CUT = 2.0

os.makedirs(OUT, exist_ok=True)


# ---------------------------------------------------------------- receptor variants
def ligand_xyz():
    xyz = []
    for line in open(REF, encoding="utf-8", errors="replace"):
        if line.startswith("HETATM"):
            xyz.append([float(line[30:38]), float(line[38:46]), float(line[46:54])])
    return np.array(xyz)


LIGXYZ = ligand_xyz()


def write_receptor(path, waters_cut=None):
    keep = []
    n_wat = 0
    for line in open(SRC, encoding="utf-8", errors="replace"):
        if line[21] != "A":
            continue
        if line.startswith("ATOM  "):
            keep.append(line)
        elif line.startswith("HETATM") and line[17:20].strip() == "HOH":
            if waters_cut is None:
                continue
            p = np.array([float(line[30:38]), float(line[38:46]), float(line[46:54])])
            if np.min(np.linalg.norm(LIGXYZ - p, axis=1)) <= waters_cut:
                keep.append(line)
                n_wat += 1
    tmp = os.path.join(tempfile.gettempdir(), "bpa_vina", os.path.basename(path))
    os.makedirs(os.path.dirname(tmp), exist_ok=True)
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.writelines(keep)
        f.write("END\n")
    from openbabel import openbabel as ob
    conv = ob.OBConversion()
    conv.SetInAndOutFormats("pdb", "pdbqt")
    conv.AddOption("r", conv.OUTOPTIONS)
    mol = ob.OBMol()
    if not conv.ReadFile(mol, tmp):
        raise SystemExit("Open Babel failed on %s" % tmp)
    tmpq = tmp.replace(".pdb", ".pdbqt")
    conv.WriteFile(mol, tmpq)
    conv.CloseOutFile()
    shutil.copy2(tmpq, path)
    return n_wat


print("building receptors")
rec_dry = os.path.join(DOCK, "receptor_dry.pdbqt")
rec_wet = os.path.join(DOCK, "receptor_wet.pdbqt")
n1 = write_receptor(rec_dry, None)
n2 = write_receptor(rec_wet, 8.0)
print("  dry receptor : %s" % os.path.basename(rec_dry))
print("  wet receptor : %s (waters within 8 A of the ligand: %d)" % (os.path.basename(rec_wet), n2))


# ---------------------------------------------------------------- helpers
def parse_models(path):
    models, cur = [], []
    for line in open(path, encoding="utf-8", errors="replace"):
        if line.startswith("MODEL"):
            cur = []
        elif line.startswith("ENDMDL"):
            if cur:
                models.append(cur)
            cur = []
        elif line.startswith(("ATOM", "HETATM")):
            models.append([]) if False else None
            cur.append((float(line[30:38]), float(line[38:46]), float(line[46:54]),
                        line[77:79].strip()))
    if cur:
        models.append(cur)
    return models


def heavy(model):
    return np.array([[x, y, z] for x, y, z, t in model if t not in ("H", "HD", "HS")])


def scores(log):
    out = []
    for line in open(log, encoding="utf-8", errors="replace"):
        s = line.split()
        if len(s) in (3, 4) and s[0].isdigit():
            try:
                out.append(float(s[1]))
            except ValueError:
                pass
    return out


REFXYZ = heavy([(float(l[30:38]), float(l[38:46]), float(l[46:54]), l[77:79].strip())
                for l in open(REF, encoding="utf-8", errors="replace")
                if l.startswith("HETATM")])
print("reference heavy atoms: %d" % len(REFXYZ))

tmp = os.path.join(tempfile.gettempdir(), "bpa_vina")
lig_run = os.path.join(tmp, "brl.pdbqt")
shutil.copy2(LIG, lig_run)

VARIANTS = [
    ("A_box20_ex32", rec_dry, 20, 32),
    ("B_box20_ex64", rec_dry, 20, 64),
    ("C_box20_ex32_waters", rec_wet, 20, 32),
    ("D_box24_ex32", rec_dry, 24, 32),
]

rows = []
for label, rec, box, exh in VARIANTS:
    rec_run = os.path.join(tmp, "rec_%s.pdbqt" % label)
    shutil.copy2(rec, rec_run)
    print("\n== %s (box %d A, exhaustiveness %d)" % (label, box, exh))
    for seed in SEEDS:
        outp = os.path.join(tmp, "pose_%s_%d.pdbqt" % (label, seed))
        logp = os.path.join(tmp, "log_%s_%d.txt" % (label, seed))
        cmd = [VINA, "--receptor", rec_run, "--ligand", lig_run,
               "--center_x", "%.1f" % CENTRE[0], "--center_y", "%.1f" % CENTRE[1],
               "--center_z", "%.1f" % CENTRE[2],
               "--size_x", str(box), "--size_y", str(box), "--size_z", str(box),
               "--exhaustiveness", str(exh), "--num_modes", "9",
               "--seed", str(seed), "--out", outp]
        with open(logp, "w", encoding="utf-8") as fh:
            subprocess.run(cmd, stdout=fh, stderr=subprocess.STDOUT)
        if not os.path.exists(outp):
            print("   seed %-5d FAILED" % seed)
            continue
        models = parse_models(outp)
        sc = scores(logp)
        rms = []
        for m in models[:9]:
            h = heavy(m)
            rms.append(float(np.sqrt(((REFXYZ - h) ** 2).sum(1).mean()))
                       if len(h) == len(REFXYZ) else float("nan"))
        top = rms[0] if rms else float("nan")
        best = float(np.nanmin(rms)) if rms else float("nan")
        rows.append((label, seed, sc[0] if sc else float("nan"), top, best))
        print("   seed %-5d top %6.2f A  best-of-9 %6.2f A  score %6.2f  %s"
              % (seed, top, best, sc[0] if sc else float("nan"),
                 "PASS" if top <= CUT else ""))

csv_path = os.path.join(OUT, "protocol_sweep.csv")
with open(csv_path, "w", encoding="utf-8", newline="") as fh:
    fh.write("variant,seed,top_score_kcal_mol,top_pose_rmsd_A,best_of_9_rmsd_A\n")
    for r in rows:
        fh.write("%s,%d,%.2f,%.2f,%.2f\n" % r)

print("\nsummary (top-pose RMSD, five seeds)")
print("%-24s %-34s %-10s %s" % ("variant", "per-seed RMSD / A", "mean", "pass"))
for label, _r, _b, _e in VARIANTS:
    sub = [r for r in rows if r[0] == label]
    if not sub:
        continue
    vals = [r[3] for r in sub]
    ok = sum(1 for v in vals if v <= CUT)
    print("%-24s %-34s %6.2f     %d/%d"
          % (label, " ".join("%.2f" % v for v in vals), float(np.mean(vals)), ok, len(vals)))
    bests = [r[4] for r in sub]
    print("%-24s best-of-nine: %s" % ("", " ".join("%.2f" % b for b in bests)))
print("\nwrote %s" % csv_path)
