#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""154_where_does_bpa_go_now.py -- geometry of the BPA pose from the validated protocol.

Compares three poses in one frame (2PRG chain A):

    new    BPA docked with the protocol that redocks BRL-49653 to 1.56 A (script 153)
    old    BPA docked with the manuscript grid, i.e. the pose the paper reports as H11
           (BPA_MASLD_Repository/inputs/docking/complex_with_BPA.pdb, residue BPA 272)
    crystal bisphenol A from PDB 9F7W, both copies, after superposing the crystal structure
           onto 2PRG chain A

and lists the residues within 4 A of the new pose, which is what decides whether it is the
same site the crystal and the trajectory point to.
"""

import glob
import io
import os
import sys

import numpy as np

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = r"D:\DSH Desktop\BPA与MASLD"
TMP = os.path.join(os.environ.get("TEMP", "."), "bpa_vina")
PRG = os.path.join(BASE, "tools", "docking", "2PRG.pdb")
CRY = os.path.join(BASE, "tools", "docking", "9F7W.pdb")
OLDPOSE = os.path.join(BASE, "BPA_MASLD_Repository", "inputs", "docking",
                       "complex_with_BPA.pdb")

T2O = {"ALA": "A", "ARG": "R", "ASN": "N", "ASP": "D", "CYS": "C", "GLN": "Q", "GLU": "E",
       "GLY": "G", "HIS": "H", "HIE": "H", "HID": "H", "HIP": "H", "ILE": "I", "LEU": "L",
       "LYS": "K", "MET": "M", "PHE": "F", "PRO": "P", "SER": "S", "THR": "T", "TRP": "W",
       "TYR": "Y", "VAL": "V", "MSE": "M"}


def parse(path, chain=None, ligand_res=None):
    prot, ca, lig = [], {}, {}
    for line in open(path, encoding="utf-8", errors="replace"):
        if line[:6] not in ("ATOM  ", "HETATM"):
            continue
        if chain is not None and line[21] != chain:
            continue
        name, resn = line[12:16].strip(), line[17:20].strip()
        resi = int(line[22:26])
        el = line[76:78].strip() or name[0]
        p = np.array([float(line[30:38]), float(line[38:46]), float(line[46:54])])
        if resn in T2O:
            prot.append((resi, resn, p))
            if name == "CA":
                ca[resi] = (T2O[resn], p)
        elif ligand_res and resn == ligand_res and el != "H":
            lig.setdefault(resi, []).append(p)
    return prot, ca, {k: np.array(v) for k, v in lig.items()}


def align(a, b):
    n, m = len(a), len(b)
    S = np.zeros((n + 1, m + 1))
    S[0, :] = np.arange(m + 1) * -2.0
    S[:, 0] = np.arange(n + 1) * -2.0
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            S[i, j] = max(S[i - 1, j - 1] + (1.0 if a[i - 1] == b[j - 1] else -1.0),
                          S[i - 1, j] - 2.0, S[i, j - 1] - 2.0)
    i, j, out = n, m, []
    while i > 0 and j > 0:
        d = 1.0 if a[i - 1] == b[j - 1] else -1.0
        if abs(S[i, j] - (S[i - 1, j - 1] + d)) < 1e-9:
            out.append((i - 1, j - 1))
            i, j = i - 1, j - 1
        elif abs(S[i, j] - (S[i - 1, j] - 2.0)) < 1e-9:
            i -= 1
        else:
            j -= 1
    return out[::-1]


def kabsch(P, Q):
    Pc, Qc = P - P.mean(0), Q - Q.mean(0)
    U, _S, Vt = np.linalg.svd(Pc.T @ Qc)
    d = np.sign(np.linalg.det(Vt.T @ U.T))
    R = Vt.T @ np.diag([1.0, 1.0, d]) @ U.T
    return R, Q.mean(0) - R @ P.mean(0)


# reference frame: 2PRG chain A
prg_prot, prg_ca, _ = parse(PRG, chain="A")
cry_prot, cry_ca, cry_lig = parse(CRY, chain="A", ligand_res="2OH")
prg_keys, cry_keys = sorted(prg_ca), sorted(cry_ca)
pairs = align("".join(cry_ca[k][0] for k in cry_keys),
              "".join(prg_ca[k][0] for k in prg_keys))
# pairs are (index in crystal, index in 2PRG)
P = np.array([cry_ca[cry_keys[i]][1] for i, _ in pairs])
Q = np.array([prg_ca[prg_keys[j]][1] for _, j in pairs])
R, t = kabsch(P, Q)
rmsd = float(np.sqrt((((R @ P.T).T + t - Q) ** 2).sum(1).mean()))
print("9F7W superposed on 2PRG chain A: %.2f A over %d C-alpha" % (rmsd, len(pairs)))
cry = {k: (R @ v.T).T + t for k, v in cry_lig.items()}

# old pose (docking frame of complex_with_BPA.pdb)
old_prot, old_ca, old_lig = parse(OLDPOSE, ligand_res="BPA")
old_xyz = old_lig[max(old_lig, key=lambda k: len(old_lig[k]))]
print("old pose (manuscript grid): %d heavy atoms, centroid %s"
      % (len(old_xyz), np.round(old_xyz.mean(0), 2)))

# new poses
new_files = sorted(glob.glob(os.path.join(TMP, "bpa_pose_*.pdbqt")))
tops = []
for f in new_files:
    models, cur = [], []
    for line in open(f, encoding="utf-8", errors="replace"):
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
    if models:
        m = models[0]
        xyz = np.array([[float(l[30:38]), float(l[38:46]), float(l[46:54])] for l in m
                        if l[77:79].strip() not in ("H", "HD", "HS")])
        tops.append((os.path.basename(f), xyz))
print("new poses found: %d" % len(tops))

if tops:
    name, xyz = tops[0]
    print("\nnew pose (%s): centroid %s" % (name, np.round(xyz.mean(0), 2)))
    for resi, v in cry.items():
        d_c = float(np.linalg.norm(v.mean(0) - xyz.mean(0)))
        dmin = float(np.min(np.linalg.norm(xyz[:, None, :] - v[None, :, :], axis=2)))
        frac = float(np.mean(np.min(np.linalg.norm(xyz[:, None, :] - v[None, :, :], axis=2),
                                    axis=1) < 2.0))
        print("  crystal 2OH %d : centroid distance %5.1f A | min heavy-atom %5.1f A | "
              "atoms within 2 A: %3.0f %%" % (resi, d_c, dmin, 100 * frac))
    print("  old H11 pose  : centroid distance %5.1f A | min heavy-atom %5.1f A"
          % (float(np.linalg.norm(old_xyz.mean(0) - xyz.mean(0))),
             float(np.min(np.linalg.norm(xyz[:, None, :] - old_xyz[None, :, :], axis=2)))))

    seen = {}
    for resi, resn, p in prg_prot:
        d = float(np.min(np.linalg.norm(p[None, :] - xyz, axis=1)))
        if d <= 4.0:
            seen[(resi, resn)] = min(seen.get((resi, resn), 99.0), d)
    print("\nresidues within 4 A of the new pose (2PRG numbering):")
    print("  " + ", ".join("%s%d" % (resn, resi) for resi, resn in sorted(seen)))
    md_site = {252, 253, 255, 256, 259, 277, 280, 285}
    hit = sorted({r for r, _ in seen} & md_site)
    print("  of these, shared with the trajectory's second site / crystallographic omega "
          "pocket: %s" % (", ".join("%d" % h for h in hit) or "none"))
