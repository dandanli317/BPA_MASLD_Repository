#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""143_md_vs_crystal_site.py -- is the site the trajectory found the site the crystal shows?

The 50 ns simulation moves BPA out of the docked H11 pose after about 4 ns and leaves it on the
H3 / omega-loop face.  The bisphenol co-crystal structure of Useini et al. 2024 (PDB 9F7W)
places BPA in an omega sub-pocket lined by Leu255, Glu259, Arg280 and Cys285.  Those two
descriptions sound alike; this script measures whether they are the same place.

Method
    load the trajectory with a stride, take protein C-alpha atoms and the BPA ligand,
    superpose each selected frame on the crystallographic receptor (Kabsch), and report the
    distance from the simulated BPA to each crystallographic BPA molecule.
"""

import io
import os
import sys

import numpy as np

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

import mdtraj as md

BASE = r"D:\DSH Desktop\BPA与MASLD"
TOP = os.path.join(BASE, "BPA_MASLD_Repository", "inputs", "md", "complex.top")
XTC = os.path.join(BASE, "BPA_MASLD_Repository", "raw", "md", "complex_50ns.xtc")
CRYST = os.path.join(BASE, "tools", "docking", "9F7W.pdb")

print("loading trajectory (stride 50)...")
t = md.load(XTC, top=TOP, stride=50)
print("  %d frames, %d atoms, %.2f ns per frame"
      % (t.n_frames, t.n_atoms, (t.time[1] - t.time[0]) / 1e6 if t.n_frames > 1 else 0))

lig_idx = [a.index for a in t.topology.atoms if a.residue.name.upper() == "BPA"]
print("  ligand atoms: %d" % len(lig_idx))
prot = t.topology.select("protein and name CA")
print("  protein C-alpha atoms: %d" % len(prot))

# ---------------------------------------------------------------- crystallographic receptor
def parse_chainA(path):
    ca, lig = {}, {}
    for line in open(path, encoding="utf-8", errors="replace"):
        if line[:6] not in ("ATOM  ", "HETATM"):
            continue
        if line[21] != "A":
            continue
        name, resn, resi = line[12:16].strip(), line[17:20].strip(), int(line[22:26])
        el = line[76:78].strip() or name[0]
        xyz = np.array([float(line[30:38]), float(line[38:46]), float(line[46:54])])
        if name == "CA":
            ca[resi] = xyz
        elif resn == "2OH" and el != "H":
            lig.setdefault(resi, []).append(xyz)
    return ca, {k: np.array(v) for k, v in lig.items()}


cry_ca, cry_lig = parse_chainA(CRYST)
print("  crystal: %d C-alpha, %d BPA copies" % (len(cry_ca), len(cry_lig)))

# map MD C-alpha order onto the crystallographic numbering by matching residue names
md_res = [a.residue for a in t.topology.atoms if a.name == "CA" and a.residue.is_protein]
seq_md = "".join(a.residue.code for a in t.topology.atoms
                 if a.name == "CA" and a.residue.is_protein)
codes = {r: a.residue.code for a, r in zip([a for a in t.topology.atoms
                                            if a.name == "CA" and a.residue.is_protein],
                                           md_res)}
three2one = md.three_to_one if hasattr(md, "three_to_one") else None
seq_md = "".join(_c for _c in (three2one(r.name) if three2one else
                               {"ALA": "A", "ARG": "R", "ASN": "N", "ASP": "D", "CYS": "C",
                                "GLN": "Q", "GLU": "E", "GLY": "G", "HIS": "H", "ILE": "I",
                                "LEU": "L", "LYS": "K", "MET": "M", "PHE": "F", "PRO": "P",
                                "SER": "S", "THR": "T", "TRP": "W", "TYR": "Y", "VAL": "V"}
                               .get(r.name, "X")) for r in md_res)

GAP, MATCH, MIS = -2.0, 1.0, -1.0


def align(a, b):
    n, m = len(a), len(b)
    S = np.zeros((n + 1, m + 1))
    S[0, :] = np.arange(m + 1) * GAP
    S[:, 0] = np.arange(n + 1) * GAP
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            S[i, j] = max(S[i - 1, j - 1] + (MATCH if a[i - 1] == b[j - 1] else MIS),
                          S[i - 1, j] + GAP, S[i, j - 1] + GAP)
    i, j, out = n, m, []
    while i > 0 and j > 0:
        d = MATCH if a[i - 1] == b[j - 1] else MIS
        if abs(S[i, j] - (S[i - 1, j - 1] + d)) < 1e-9:
            out.append((i - 1, j - 1))
            i, j = i - 1, j - 1
        elif abs(S[i, j] - (S[i - 1, j] + GAP)) < 1e-9:
            i -= 1
        else:
            j -= 1
    return out[::-1]


def kabsch(P, Q):
    Pc, Qc = P - P.mean(0), Q - Q.mean(0)
    H = Pc.T @ Qc
    U, _S, Vt = np.linalg.svd(H)
    d = np.sign(np.linalg.det(Vt.T @ U.T))
    R = Vt.T @ np.diag([1.0, 1.0, d]) @ U.T
    return R, Q.mean(0) - R @ P.mean(0)


# crystal residue list aligned to the MD sequence
cry_keys = sorted(cry_ca)
cry_seq = "".join("X" for _ in cry_keys)   # placeholder, names come from the file below
three2one = {"ALA": "A", "ARG": "R", "ASN": "N", "ASP": "D", "CYS": "C", "GLN": "Q",
             "GLU": "E", "GLY": "G", "HIS": "H", "ILE": "I", "LEU": "L", "LYS": "K",
             "MET": "M", "PHE": "F", "PRO": "P", "SER": "S", "THR": "T", "TRP": "W",
             "TYR": "Y", "VAL": "V"}
cry_names = {}
for line in open(CRYST, encoding="utf-8", errors="replace"):
    if line[:6] == "ATOM  " and line[21] == "A" and line[12:16].strip() == "CA":
        cry_names[int(line[22:26])] = line[17:20].strip()
cry_seq = "".join(three2one.get(cry_names[k], "X") for k in cry_keys)
pairs = align(seq_md, cry_seq)
print("  alignment: %d/%d MD residues mapped (identity %.0f %%)"
      % (len(pairs), len(seq_md),
         100.0 * sum(seq_md[i] == cry_seq[j] for i, j in pairs) / max(len(pairs), 1)))

cry_P = np.array([cry_ca[cry_keys[j]] for _, j in pairs])
md_sel = np.array([i for i, _ in pairs])

xyz_ca = t.xyz[:, prot[md_sel], :]
lig = t.xyz[:, lig_idx, :].mean(axis=1)

print("\nframe-by-frame: simulated BPA versus the two crystallographic BPA molecules")
print("%8s %10s %12s %12s %s"
      % ("time/ns", "RMSD/A", "d(2OH 501)", "d(2OH 502)", "nearest"))
rows = []
for f in range(t.n_frames):
    R, tr = kabsch(xyz_ca[f], cry_P)
    rmsd = float(np.sqrt(((xyz_ca[f] @ R.T + tr - cry_P) ** 2).sum(1).mean()))
    lig_f = (R @ lig[f].T).T + tr
    ds = {resi: float(np.min(np.linalg.norm(lig_f[:, None, :] - xyz[None, :, :], axis=2)))
          for resi, xyz in cry_lig.items()}
    best = min(ds, key=ds.get)
    rows.append((t.time[f] / 1e6, rmsd, ds, best))
    if f % 4 == 0 or f == t.n_frames - 1:
        print("%8.1f %10.2f %12.1f %12.1f %s"
              % (t.time[f] / 1e6, rmsd, ds.get(501, float("nan")),
                 ds.get(502, float("nan")), best))

early = [r for r in rows if r[0] <= 4.0]
late = [r for r in rows if r[0] >= 10.0]
for label, block in (("0-4 ns (docked H11 phase)", early),
                     (">=10 ns (second site)", late)):
    if not block:
        continue
    for resi in (501, 502):
        vals = [b[2][resi] for b in block if resi in b[2]]
        if vals:
            print("%-28s min distance to 2OH %d: %.1f A (median %.1f)"
                  % (label, resi, min(vals), float(np.median(vals))))

out = os.path.join(BASE, "results", "docking",
                   "md_vs_crystal_bpa_distance.csv")
os.makedirs(os.path.dirname(out), exist_ok=True)
with open(out, "w", encoding="utf-8", newline="") as fh:
    fh.write("time_ns,ca_rmsd_A,min_dist_2OH501_A,min_dist_2OH502_A,nearest\n")
    for tm, rmsd, ds, best in rows:
        fh.write("%.2f,%.2f,%.1f,%.1f,%s\n"
                 % (tm, rmsd, ds.get(501, np.nan), ds.get(502, np.nan), best))
print("\nwrote %s" % out)
