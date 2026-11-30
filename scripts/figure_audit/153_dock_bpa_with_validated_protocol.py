#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""153_dock_bpa_with_validated_protocol.py -- re-dock BPA once the protocol passes its control.

The sweep in script 151/152 established the one setting that reproduces the crystallographic
pose of BRL-49653 (1.56 +/- 0.04 A over five seeds, 5/5 within 2 A):

    receptor      2PRG chain A with the eleven crystallographic waters within 8 A of the ligand
    box           20 x 20 x 20 A centred on that ligand (49.7, -37.0, 19.3)
    exhaustiveness 32, num_modes 9

This script docks bisphenol A with exactly that protocol (five seeds) and prints the results,
so the pose can be compared with the crystallographic bisphenol site and with the trajectory.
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
VINA = os.path.join(BASE, "tools", "vina", "vina.exe")
OUT = os.path.join(BASE, "results", "docking")
REC = os.path.join(DOCK, "receptor_wet.pdbqt")
CENTRE = (49.7, -37.0, 19.3)
SEEDS = [42, 123, 456, 789, 1011]

os.makedirs(OUT, exist_ok=True)

# ---------------------------------------------------------------- ligand: bisphenol A
from rdkit import Chem
from rdkit.Chem import AllChem
from meeko import MoleculePreparation, PDBQTWriterLegacy

BPA_SMILES = "CC(C)(c1ccc(O)cc1)c1ccc(O)cc1"
mol = Chem.AddHs(Chem.MolFromSmiles(BPA_SMILES))
params = AllChem.ETKDGv3()
params.randomSeed = 0xC0FFEE
if AllChem.EmbedMolecule(mol, params) != 0:
    raise SystemExit("embedding failed")
AllChem.MMFFOptimizeMolecule(mol)
print("bisphenol A: %s -> %d atoms" % (Chem.MolToSmiles(Chem.RemoveHs(mol)),
                                        mol.GetNumAtoms()))

setup = MoleculePreparation().prepare(mol)[0]
try:
    pdbqt, ok, err = PDBQTWriterLegacy.write_string(setup)
except AttributeError:
    pdbqt, ok, err = PDBQTWriterLegacy.write_from_mol_setup(setup)
if not ok:
    raise SystemExit("meeko failed: %s" % err)
lig_path = os.path.join(DOCK, "bpa_meeko.pdbqt")
open(lig_path, "w", encoding="utf-8", newline="\n").write(pdbqt)
print("wrote %s (%d torsions)" % (os.path.basename(lig_path),
                                  int([l for l in pdbqt.splitlines()
                                       if l.startswith("TORSDOF")][0].split()[1])))

tmp = os.path.join(tempfile.gettempdir(), "bpa_vina")
os.makedirs(tmp, exist_ok=True)
rec_run = os.path.join(tmp, "rec_wet.pdbqt")
lig_run = os.path.join(tmp, "bpa_run.pdbqt")
shutil.copy2(REC, rec_run)
shutil.copy2(lig_path, lig_run)

rows = []
for seed in SEEDS:
    outp = os.path.join(tmp, "bpa_pose_%d.pdbqt" % seed)
    logp = os.path.join(tmp, "bpa_log_%d.txt" % seed)
    cmd = [VINA, "--receptor", rec_run, "--ligand", lig_run,
           "--center_x", "%.1f" % CENTRE[0], "--center_y", "%.1f" % CENTRE[1],
           "--center_z", "%.1f" % CENTRE[2],
           "--size_x", "20", "--size_y", "20", "--size_z", "20",
           "--exhaustiveness", "32", "--num_modes", "9",
           "--seed", str(seed), "--out", outp]
    with open(logp, "w", encoding="utf-8") as fh:
        subprocess.run(cmd, stdout=fh, stderr=subprocess.STDOUT)
    if not os.path.exists(outp):
        print("  seed %-5d FAILED" % seed)
        continue
    models, cur = [], []
    for line in open(outp, encoding="utf-8", errors="replace"):
        if line.startswith("MODEL"):
            cur = []
        elif line.startswith("ENDMDL"):
            if cur:
                models.append(cur)
            cur = []
        elif line.startswith(("ATOM", "HETATM")):
            cur.append(line)
    if cur:
        models.append(cur)
    scores = []
    for line in open(logp, encoding="utf-8", errors="replace"):
        s = line.split()
        if len(s) in (3, 4) and s[0].isdigit():
            try:
                scores.append(float(s[1]))
            except ValueError:
                pass
    print("\n  seed %d: %d poses" % (seed, len(models)))
    for i, m in enumerate(models[:5]):
        xyz = np.array([[float(l[30:38]), float(l[38:46]), float(l[46:54])] for l in m
                        if l[77:79].strip() not in ("H", "HD", "HS")])
        sc = scores[i] if i < len(scores) else float("nan")
        print("    pose %d  score %6.2f  centroid %s  %d heavy"
              % (i + 1, sc, np.round(xyz.mean(0), 2), len(xyz)))
        rows.append((seed, i + 1, sc, *xyz.mean(0), len(xyz)))

csv_path = os.path.join(OUT, "bpa_validated_protocol.csv")
with open(csv_path, "w", encoding="utf-8", newline="") as fh:
    fh.write("seed,pose,score_kcal_mol,cx,cy,cz,n_heavy\n")
    for r in rows:
        fh.write("%d,%d,%.2f,%.2f,%.2f,%.2f,%d\n" % r)
print("\nwrote %s" % csv_path)
