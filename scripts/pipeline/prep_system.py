#!/usr/bin/env python3
"""Prepare protein + BPA system for MD simulation"""
import os
from openmm import Platform, XmlSerializer
from openmm.app import PDBFile, ForceField, Modeller, HBonds, PME
import openmm.unit as unit
from rdkit import Chem
from rdkit.Chem import AllChem
from openmmforcefields.generators import SMIRNOFFTemplateGenerator

BPA_SMILES = "CC(C)(c1ccc(O)cc1)c1ccc(O)cc1"
OUTPUT_DIR = "."

# 1. Generate BPA 3D from SMILES
print("[1/4] Generating BPA from SMILES...")
mol = Chem.MolFromSmiles(BPA_SMILES)
mol = Chem.AddHs(mol)
AllChem.EmbedMolecule(mol, randomSeed=42)
AllChem.MMFFOptimizeMolecule(mol)
bpa_3d = Chem.MolToPDBBlock(mol)
with open(os.path.join(OUTPUT_DIR, "bpa.pdb"), "w") as f:
    f.write(bpa_3d)
print(f"  BPA: {mol.GetNumAtoms()} atoms (with H)")

# 2. Generate BPA force field template
print("[2/4] Registering BPA SMIRNOFF template...")
from openff.toolkit import Molecule as OFFMolecule
off_mol = OFFMolecule.from_smiles(BPA_SMILES, allow_undefined_stereo=True)
smirnoff = SMIRNOFFTemplateGenerator(
    molecules=off_mol, forcefield="openff-2.0.0")
ff = ForceField("amber14-all.xml", "amber14/tip3p.xml")
ff.registerTemplateGenerator(smirnoff.generator)
print("  SMIRNOFF template registered successfully")

# 3. Read protein and add hydrogens
print("[3/4] Reading protein...")
protein = PDBFile("protein.pdb")
print(f"  Protein: {protein.topology.getNumAtoms()} atoms")

# Detect if hydrogens are missing
has_h = any(a.element.symbol == 'H' for a in protein.topology.atoms())
if not has_h:
    print("  No hydrogens detected — adding hydrogens...")
    # Use a temporary force field just for hydrogen addition
    ff_temp = ForceField("amber14-all.xml", "amber14/tip3p.xml")
    modeller = Modeller(protein.topology, protein.positions)
    modeller.addHydrogens(ff_temp, pH=7.0)
    print(f"  With hydrogens: {modeller.topology.getNumAtoms()} atoms")
else:
    modeller = Modeller(protein.topology, protein.positions)

bpa = PDBFile(os.path.join(OUTPUT_DIR, "bpa.pdb"))
print(f"  BPA PDB: {bpa.topology.getNumAtoms()} atoms")
modeller.add(bpa.topology, bpa.positions)

# 4. Solvate
print("[4/4] Solvating...")
modeller.addSolvent(ff, padding=1.0*unit.nanometer, model="tip3p",
                    ionicStrength=0.15*unit.molar, neutralize=True)
print(f"  Solvated: {modeller.topology.getNumAtoms()} atoms")

# Save topology
PDBFile.writeFile(modeller.topology, modeller.positions,
                  open(os.path.join(OUTPUT_DIR, "topology.pdb"), "w"))

# Create system
system = ff.createSystem(modeller.topology, nonbondedMethod=PME,
                         nonbondedCutoff=1.0*unit.nanometer,
                         constraints=HBonds, rigidWater=True,
                         ewaldErrorTolerance=0.0005)

with open(os.path.join(OUTPUT_DIR, "system.xml"), "w") as f:
    f.write(XmlSerializer.serialize(system))

print(f"\nSystem prepared successfully!")
print(f"  Total atoms: {modeller.topology.getNumAtoms()}")
print(f"  Files: topology.pdb, system.xml, bpa.pdb")