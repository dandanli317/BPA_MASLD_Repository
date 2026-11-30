#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""148_prepare_ligand_with_meeko.py -- a PDBQT the Vina parser accepts.

Open Babel's PDBQT writer emitted two ROOT blocks for the crystal ligand, and Vina rejects
that ("Unknown or inappropriate tag found in flex residue or ligand. > ROOT").  Meeko is the
preparer that ships with AutoDock Vina, so the ligand is rebuilt with it: the crystal PDB is
read into RDKit, hydrogens are added, and Meeko writes a single ROOT with an explicit torsion
tree.
"""

import io
import os
import sys

import numpy as np

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = r"D:\DSH Desktop\BPA与MASLD"
DOCK = os.path.join(BASE, "tools", "docking")
REF = os.path.join(DOCK, "brl49653_crystal.pdb")
OUT = os.path.join(DOCK, "brl49653_meeko.pdbqt")

from rdkit import Chem
from rdkit.Chem import AllChem
from meeko import MoleculePreparation, PDBQTWriterLegacy

block = open(REF, encoding="utf-8", errors="replace").read()
# The PDB carries connectivity but no bond orders, so RDKit's direct read gives an all-single
# bond molecule (it turned the pyridine into a piperidine).  Bond orders are therefore taken
# from the chemical template of rosiglitazone and mapped onto the crystallographic coordinates.
TEMPLATE = "CN(CCOc1ccc(CC2SC(=O)NC2=O)cc1)c1ccccn1"      # BRL-49653 / rosiglitazone
ref_mol = Chem.MolFromSmiles(TEMPLATE)
pdb_mol = Chem.MolFromPDBBlock(block, removeHs=False, sanitize=False)
if pdb_mol is None:
    raise SystemExit("RDKit could not read %s" % REF)
from rdkit.Chem import AllChem as _A
mol = _A.AssignBondOrdersFromTemplate(ref_mol, pdb_mol)
print("crystal ligand: %d atoms, %d heavy" % (mol.GetNumAtoms(), mol.GetNumHeavyAtoms()))
from rdkit.Chem.rdMolDescriptors import CalcMolFormula
print("  formula from the crystal coordinates: %s (expected C18H19N3O3S)"
      % CalcMolFormula(mol))

mol = Chem.AddHs(mol, addCoords=True)
print("after adding hydrogens: %d atoms" % mol.GetNumAtoms())

# keep the crystallographic conformer for reference
conf = mol.GetConformer()
ref_xyz = np.array([[conf.GetAtomPosition(i).x, conf.GetAtomPosition(i).y,
                     conf.GetAtomPosition(i).z]
                    for i in range(mol.GetNumAtoms()) if mol.GetAtomWithIdx(i).GetAtomicNum() > 1])
print("reference heavy-atom coordinates: %d" % len(ref_xyz))

preparator = MoleculePreparation()
setups = preparator.prepare(mol)
if not setups:
    raise SystemExit("Meeko produced no setup")
try:                                    # meeko >= 0.7
    pdbqt, ok, err = PDBQTWriterLegacy.write_string(setups[0])
except AttributeError:                  # meeko 0.5/0.6
    pdbqt, ok, err = PDBQTWriterLegacy.write_from_mol_setup(setups[0])
if not ok:
    raise SystemExit("Meeko writer failed: %s" % err)
open(OUT, "w", encoding="utf-8", newline="\n").write(pdbqt)
print("wrote %s" % OUT)

txt = pdbqt.splitlines()
print("  ROOT blocks : %d" % sum(1 for l in txt if l.startswith("ROOT")))
print("  BRANCH lines: %d" % sum(1 for l in txt if l.startswith("BRANCH")))
print("  TORSDOF     : %s" % next((l for l in txt if l.startswith("TORSDOF")), "none"))
print("  atoms       : %d" % sum(1 for l in txt if l.startswith(("ATOM", "HETATM"))))
