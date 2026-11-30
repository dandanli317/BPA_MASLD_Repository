#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""146_prepare_redocking_inputs.py -- everything the positive control needs except the engine.

The control that reviewers ask for (R1-M1, R2-M9) is a redocking of the ligand that came out of
the crystal structure the docking grid was built around: BRL-49653 (rosiglitazone) in PDB 2PRG.
If the protocol cannot put that ligand back within about 2 A of its crystallographic position,
the pose it assigns to BPA has no accuracy anchor.

What this script does (no Vina required):

    1. splits 2PRG into receptor (protein, chain A, no waters, no ligands) and the BRL-49653
       molecule with its crystallographic coordinates;
    2. converts both to PDBQT with Open Babel (receptor rigid, `-xr`; ligand with hydrogens
       added), which is the input format AutoDock Vina reads;
    3. verifies the conversions (atom counts, rotatable-bond tree, absence of waters) and
       checks that the grid centre the manuscript used really is the centroid of BRL-49653.

The run itself is script 147 and needs tools/vina/vina.exe.
"""

import io
import os
import subprocess
import sys

import numpy as np

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = r"D:\DSH Desktop\BPA与MASLD"
SRC = os.path.join(BASE, "tools", "docking", "2PRG.pdb")
OUT = os.path.join(BASE, "tools", "docking")
GRID_CENTRE = np.array([54.7, -21.0, 30.5])

if not os.path.exists(SRC):
    raise SystemExit("2PRG.pdb missing; run script 141 first")

rec_lines, lig_lines, water, hetero = [], [], 0, {}
lig_resname = None
for line in open(SRC, encoding="utf-8", errors="replace"):
    rec = line[:6]
    # 2PRG holds two LBD chains, each with one BRL-49653; the control uses chain A only
    if line[21] != "A":
        continue
    if rec == "ATOM  ":
        rec_lines.append(line)
    elif rec == "HETATM":
        resn = line[17:20].strip()
        if resn == "HOH":
            water += 1
            continue
        hetero[resn] = hetero.get(resn, 0) + 1
        lig_lines.append(line)
    elif rec == "CONECT":
        lig_lines.append(line)
    elif rec in ("TER   ", "END   "):
        rec_lines.append(line)

print("2PRG: %d protein atoms, %d water atoms, hetero residues %s"
      % (len(rec_lines), water, hetero))
# the agonist is the largest hetero residue
lig_resname = max(hetero, key=hetero.get)
print("crystallographic ligand: %s (%d atoms)" % (lig_resname, hetero[lig_resname]))

# keep only the ligand's own records (plus its CONECT lines)
keep, serials = [], set()
for line in lig_lines:
    if line.startswith("HETATM") and line[17:20].strip() == lig_resname:
        keep.append(line)
        serials.add(int(line[6:11]))
conect = [l for l in lig_lines if l.startswith("CONECT")
          and int(l[6:11]) in serials]
lig_pdb = os.path.join(OUT, "brl49653_crystal.pdb")
with open(lig_pdb, "w", encoding="utf-8", newline="\n") as f:
    f.writelines(keep)
    f.writelines(conect)
    f.write("END\n")

rec_pdb = os.path.join(OUT, "receptor_2PRG.pdb")
with open(rec_pdb, "w", encoding="utf-8", newline="\n") as f:
    f.writelines(l for l in rec_lines if l.startswith("ATOM"))
    f.write("END\n")
print("wrote %s (%d atoms) and %s (%d atoms)"
      % (os.path.basename(rec_pdb), len([l for l in rec_lines if l.startswith("ATOM")]),
         os.path.basename(lig_pdb), len(keep)))

# ---------------------------------------------------------------- crystallographic centroid
xyz = np.array([[float(l[30:38]), float(l[38:46]), float(l[46:54])] for l in keep])
centroid = xyz.mean(0)
print("\ncrystal BRL-49653 centroid: %s" % np.round(centroid, 2))
print("grid centre used for docking: %s" % GRID_CENTRE)
print("distance between them: %.2f A" % float(np.linalg.norm(centroid - GRID_CENTRE)))
print("=> the grid centre %s the crystallographic ligand centroid"
      % ("is" if np.linalg.norm(centroid - GRID_CENTRE) < 2.0 else "is NOT"))

# ---------------------------------------------------------------- PDBQT conversion
def obabel(args, out):
    cmd = [sys.executable, "-c",
           "from openbabel import openbabel as ob;"
           "import sys;"
           "ob.OBConversion.SetInAndOutFormats;"
           ]
    return None


def run_obabel(inp, outp, extra):
    """Call Open Babel through its Python API (the obabel CLI is not on PATH).

    Open Babel cannot open files under a non-ASCII path, so both files are handled through a
    temporary ASCII directory.
    """
    import shutil
    import tempfile
    from openbabel import openbabel as ob

    tmp = os.path.join(tempfile.gettempdir(), "bpa_vina")
    os.makedirs(tmp, exist_ok=True)
    tin = os.path.join(tmp, os.path.basename(inp))
    tout = os.path.join(tmp, os.path.basename(outp))
    shutil.copy2(inp, tin)
    conv = ob.OBConversion()
    conv.SetInAndOutFormats("pdb", "pdbqt")
    for k, v in extra:
        conv.AddOption(k, conv.OUTOPTIONS, v)
    mol = ob.OBMol()
    if not conv.ReadFile(mol, tin):
        raise SystemExit("Open Babel could not read %s" % inp)
    if not conv.WriteFile(mol, tout):
        raise SystemExit("Open Babel could not write %s" % outp)
    conv.CloseOutFile()
    shutil.copy2(tout, outp)
    return mol


rec_mol = run_obabel(rec_pdb, os.path.join(OUT, "receptor_2PRG.pdbqt"), [("r", "")])
# the ligand must stay flexible: only hydrogens are added, no rigid option
lig_mol = run_obabel(lig_pdb, os.path.join(OUT, "brl49653_crystal.pdbqt"), [("h", "")])
print("\nreceptor PDBQT atoms: %d" % rec_mol.NumAtoms())
print("ligand   PDBQT atoms: %d" % lig_mol.NumAtoms())

types = {}
for a in ob.OBMolAtomIter(lig_mol) if False else []:
    pass

for name in ("receptor_2PRG.pdbqt", "brl49653_crystal.pdbqt"):
    p = os.path.join(OUT, name)
    txt = open(p, encoding="utf-8", errors="replace").read().splitlines()
    adtypes = {}
    for line in txt:
        if line.startswith(("ATOM", "HETATM")):
            t = line[77:79].strip()
            adtypes[t] = adtypes.get(t, 0) + 1
    roots = sum(1 for l in txt if l.startswith("ROOT"))
    branches = sum(1 for l in txt if l.startswith("BRANCH"))
    torsdof = [l for l in txt if l.startswith("TORSDOF")]
    print("  %-26s %5d atoms  types %s  ROOT %d BRANCH %d %s"
          % (name, sum(adtypes.values()), adtypes, roots, branches,
             torsdof[0] if torsdof else "no TORSDOF"))
