#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""142_crystal_reconciliation.py -- put the docked pose next to the measured one.

Reviewers R1-M1/M5 and R3-M5 make the same point: the manuscript says BPA binds an H11
sub-pocket, cites the bisphenol co-crystal structure of Useini et al. 2024, and never measures
the relationship between the two.  That reconciliation needs no docking engine, only the
coordinates.

    our pose     BPA_MASLD_Repository/inputs/docking/complex_with_BPA.pdb  (docked, "BPA 272")
    measured     PDB 9F7W, PPARgamma x BPA, two BPA molecules (2OH 501 and 502)
    reference    PDB 2PRG, PPARgamma LBD with rosiglitazone, the docking receptor

The script superposes 9F7W onto the deposited complex by C-alpha atoms, then reports, in one
frame: the centroid and minimum heavy-atom distance between the docked BPA and each
crystallographic BPA, the residues that line each site, and whether each site lies inside the
20 x 20 x 20 A box centred on (54.7, -21.0, 30.5) that the docking used.
"""

import io
import os
import sys

import numpy as np

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = r"D:\DSH Desktop\BPA与MASLD"
OURS = os.path.join(BASE, "BPA_MASLD_Repository", "inputs", "docking", "complex_with_BPA.pdb")
CRYST = os.path.join(BASE, "tools", "docking", "9F7W.pdb")
GRID_CENTRE = np.array([54.7, -21.0, 30.5])
BOX = 20.0

THREE2ONE = {
    "ALA": "A", "ARG": "R", "ASN": "N", "ASP": "D", "CYS": "C", "GLN": "Q", "GLU": "E",
    "GLY": "G", "HIS": "H", "HIE": "H", "HID": "H", "HIP": "H", "ILE": "I", "LEU": "L",
    "LYS": "K", "MET": "M", "PHE": "F", "PRO": "P", "SER": "S", "THR": "T", "TRP": "W",
    "TYR": "Y", "VAL": "V", "MSE": "M", "SEC": "U", "PYL": "O",
}


def parse(path, chain=None):
    prot, lig, ca = [], [], {}
    for line in open(path, encoding="utf-8", errors="replace"):
        rec = line[:6]
        if rec not in ("ATOM  ", "HETATM"):
            continue
        name = line[12:16].strip()
        resn = line[17:20].strip()
        ch = line[21]
        resi = int(line[22:26])
        element = line[76:78].strip() or name[0]
        xyz = (float(line[30:38]), float(line[38:46]), float(line[46:54]))
        if chain is not None and ch != chain:
            continue
        if resn in THREE2ONE:
            prot.append((ch, resi, resn, name, xyz, element))
            if name == "CA":
                ca[(ch, resi)] = (THREE2ONE[resn], np.array(xyz))
        else:
            lig.append((resn, ch, resi, name, xyz, element))
    return prot, lig, ca


def align(seqA, seqB, gap=-2.0, match=1.0, mismatch=-1.0):
    n, m = len(seqA), len(seqB)
    S = np.zeros((n + 1, m + 1))
    S[0, :] = np.arange(m + 1) * gap
    S[:, 0] = np.arange(n + 1) * gap
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            S[i, j] = max(S[i - 1, j - 1] + (match if seqA[i - 1] == seqB[j - 1] else mismatch),
                          S[i - 1, j] + gap, S[i, j - 1] + gap)
    i, j, pairs = n, m, []
    while i > 0 and j > 0:
        d = match if seqA[i - 1] == seqB[j - 1] else mismatch
        if abs(S[i, j] - (S[i - 1, j - 1] + d)) < 1e-9:
            pairs.append((i - 1, j - 1))
            i, j = i - 1, j - 1
        elif abs(S[i, j] - (S[i - 1, j] + gap)) < 1e-9:
            i -= 1
        else:
            j -= 1
    return pairs[::-1]


def kabsch(P, Q):
    Pc, Qc = P - P.mean(0), Q - Q.mean(0)
    H = Pc.T @ Qc
    U, _S, Vt = np.linalg.svd(H)
    d = np.sign(np.linalg.det(Vt.T @ U.T))
    D = np.diag([1.0, 1.0, d])
    R = Vt.T @ D @ U.T
    t = Q.mean(0) - R @ P.mean(0)
    return R, t


_, our_lig, our_ca = parse(OURS)
_, cry_lig, cry_ca = parse(CRYST, chain="A")
print("our complex: %d C-alpha, %d ligand atoms" % (len(our_ca), len(our_lig)))
print("9F7W      : %d C-alpha, %d ligand atoms (two BPA copies)"
      % (len(cry_ca), len(cry_lig)))

our_keys = sorted(our_ca)
cry_keys = sorted(cry_ca)
our_seq = "".join(our_ca[k][0] for k in our_keys)
cry_seq = "".join(cry_ca[k][0] for k in cry_keys)
pairs = align(cry_seq, our_seq)
print("\nsequence alignment: %d of %d crystallographic residues paired (identity %.0f %%)"
      % (len(pairs), len(cry_seq),
         100.0 * sum(cry_seq[i] == our_seq[j] for i, j in pairs) / max(len(pairs), 1)))

P = np.array([cry_ca[cry_keys[i]][1] for i, _ in pairs])
Q = np.array([our_ca[our_keys[j]][1] for _, j in pairs])
R, t = kabsch(P, Q)
moved = (R @ P.T).T + t
rmsd = float(np.sqrt(((moved - Q) ** 2).sum(1).mean()))
print("C-alpha superposition of 9F7W onto the deposited complex: RMSD %.2f A over %d "
      "residues" % (rmsd, len(pairs)))


def heavy(lig):
    return np.array([a[4] for a in lig if a[5] != "H"])


ours = heavy([a for a in our_lig if a[0] == "BPA"])
copies = {}
for resi in sorted({a[2] for a in cry_lig}):
    sel = [a for a in cry_lig if a[2] == resi]
    xyz = heavy(sel)
    if len(xyz) >= 10:
        copies[resi] = (R @ xyz.T).T + t

print("\nBPA positions in one frame (our docking coordinates)")
print("  docked BPA 272 centroid: %s" % np.round(ours.mean(0), 2))
for resi, xyz in copies.items():
    c = xyz.mean(0)
    d_cent = float(np.linalg.norm(c - ours.mean(0)))
    dmin = float(np.min(np.linalg.norm(ours[:, None, :] - xyz[None, :, :], axis=2)))
    close = float(np.mean(np.min(np.linalg.norm(ours[:, None, :] - xyz[None, :, :], axis=2),
                                 axis=1) < 2.0))
    print("  crystal 2OH %d centroid: %s | centroid distance to docked %.1f A | "
          "min heavy-atom distance %.1f A | fraction of docked atoms within 2 A: %.0f %%"
          % (resi, np.round(c, 2), d_cent, dmin, 100 * close))

# ---------------------------------------------------------------- pocket residues
def pocket(prot, xyz, cut=4.0):
    seen = {}
    for ch, resi, resn, name, pos, el in prot:
        d = np.min(np.linalg.norm(np.array(pos)[None, :] - xyz, axis=1))
        if d <= cut:
            seen[(resi, resn)] = min(seen.get((resi, resn), 99.0), d)
    return sorted(seen)


our_prot, _, _ = parse(OURS)
print("\nresidues within 4 A of the docked BPA (our numbering, 2PRG offset applied below):")
print("  " + ", ".join("%s%d" % (r, i) for i, r in pocket(our_prot, ours)))

cr_prot, _, _ = parse(CRYST, chain="A")
for resi, xyz in copies.items():
    moved_prot = [(ch, i, rn, name, tuple((R @ np.array(pos)) + t), el)
                  for ch, i, rn, name, pos, el in cr_prot]
    print("residues within 4 A of crystal 2OH %d (crystallographic numbering):" % resi)
    print("  " + ", ".join("%s%d" % (r, i) for i, r in pocket(moved_prot, xyz)))

# ---------------------------------------------------------------- grid audit
print("\ngrid audit (box 20 A, half-width 10 A, centre %s)" % np.round(GRID_CENTRE, 2))
for label, xyz in [("docked BPA", ours)] + [("crystal 2OH %d" % k, v)
                                            for k, v in copies.items()]:
    d = np.linalg.norm(xyz - GRID_CENTRE, axis=1)
    print("  %-18s centroid distance to grid centre %5.2f A | furthest atom %5.2f A | %s"
          % (label, float(np.linalg.norm(xyz.mean(0) - GRID_CENTRE)), float(d.max()),
             "inside the box" if d.max() <= BOX / 2 else "OUTSIDE the box"))
