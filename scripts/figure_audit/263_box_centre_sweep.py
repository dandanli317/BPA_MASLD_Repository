#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""263_box_centre_sweep.py -- how does the search-box centre create (or avoid) the artefact?

The manuscript reports a single comparison: a box centred on the crystallographic agonist gives the
ligand-centred pose, a box centred mid-way between the two BRL-49653 copies of 2PRG gives the H11
pose. That is one anecdote. This sweeps the box centre along the line joining the two centres, in
five steps, and re-docks both the crystallographic agonist (BRL-49653) and BPA at each step, five
seeds each, under the validated protocol (20 A box, exhaustiveness 32, crystal waters kept).

Two further offsets move the box the same distance perpendicular to that line, as a control: if the
effect is caused by mis-centring towards the H11 face, it should appear along the line and not in
the perpendicular directions.

Outputs:
    results/docking/box_centre_sweep.csv    one row per run
    results/docking/box_centre_sweep.md     summary table
"""

import csv
import io
import os
import subprocess
import sys
import tempfile
import time

import numpy as np

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = r"D:\DSH Desktop\BPA与MASLD"
DOCK = os.path.join(BASE, "tools", "docking")
VINA = os.path.join(BASE, "tools", "vina", "vina.exe")
OUT = os.path.join(BASE, "results", "docking")
REC = os.path.join(DOCK, "receptor_wet.pdbqt")           # crystal waters within 8 A of the ligand
LIG_BRL = os.path.join(DOCK, "brl49653_meeko.pdbqt")
LIG_BPA = os.path.join(DOCK, "bpa_meeko.pdbqt")
REF_BRL = os.path.join(DOCK, "brl49653_crystal.pdb")
REF_BPA = os.path.join(DOCK, "9F7W.pdb")
PRG = os.path.join(DOCK, "2PRG.pdb")

C_VALID = np.array([49.7, -37.0, 19.3])       # A-chain BRL centroid (validated protocol)
C_ARTEFACT = np.array([54.74, -20.97, 30.48])  # midpoint of the two BRL copies (original grid)
AXIS = C_ARTEFACT - C_VALID
DIST = float(np.linalg.norm(AXIS))
SEEDS = [42, 123, 456, 789, 1011]
SEEDS_PERP = [42, 123, 456]
BOX = 20
EXH = 32

T2O = {"ALA": "A", "ARG": "R", "ASN": "N", "ASP": "D", "CYS": "C", "GLN": "Q", "GLU": "E",
       "GLY": "G", "HIS": "H", "HIE": "H", "HID": "H", "HIP": "H", "ILE": "I", "LEU": "L",
       "LYS": "K", "MET": "M", "PHE": "F", "PRO": "P", "SER": "S", "THR": "T", "TRP": "W",
       "TYR": "Y", "VAL": "V", "MSE": "M"}


def pdb_heavy(path, chain=None, resn=None, resi=None, protein=False):
    out = []
    for line in open(path, encoding="utf-8", errors="replace"):
        if line[:6] not in ("ATOM  ", "HETATM"):
            continue
        if chain and line[21] != chain:
            continue
        rn = line[17:20].strip()
        if resn and rn != resn:
            continue
        if resi is not None and int(line[22:26]) != resi:
            continue
        if protein and rn not in T2O:
            continue
        name = line[12:16].strip()
        el = (line[76:78].strip() or name[0]).upper()
        if el == "H":
            continue
        out.append((int(line[22:26]), rn, name, el,
                    np.array([float(line[30:38]), float(line[38:46]), float(line[46:54])])))
    return out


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
    U, _s, Vt = np.linalg.svd(Pc.T @ Qc)
    d = np.sign(np.linalg.det(Vt.T @ U.T))
    R = Vt.T @ np.diag([1.0, 1.0, d]) @ U.T
    return R, Q.mean(0) - R @ P.mean(0)


# 9F7W BPA copy 501, superposed on the 2PRG frame (same protocol as script 209)
prg_ca = [(r[0], r[1], r[4]) for r in pdb_heavy(PRG, chain="A", protein=True) if r[2] == "CA"]
cry_ca = [(r[0], r[1], r[4]) for r in pdb_heavy(REF_BPA, chain="A", protein=True) if r[2] == "CA"]
pairs = align("".join(T2O.get(r[1], "X") for r in cry_ca),
              "".join(T2O.get(r[1], "X") for r in prg_ca))
P = np.array([cry_ca[i][2] for i, _ in pairs])
Q = np.array([prg_ca[j][2] for _, j in pairs])
R, t = kabsch(P, Q)
print("receptor superposition: %.2f A over %d CA"
      % (np.sqrt((((R @ P.T).T + t - Q) ** 2).sum(1).mean()), len(pairs)))
cry_rows = pdb_heavy(REF_BPA, chain="A", resn="2OH", resi=501)
CRY_BPA = (R @ np.array([r[4] for r in cry_rows]).T).T + t

# BRL crystal reference, ordered by atom (atom-order RMSD, as in script 151)
REFXYZ = np.array([[x, y, z] for _, _, _, el, (x, y, z)
                   in pdb_heavy(REF_BRL) if el not in ("H",)])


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
            cur.append(line)
    if cur:
        models.append(cur)
    return models


def pose_heavy(model):
    """Heavy atoms of a PDBQT model, with their AutoDock type, in file order."""
    out = []
    for l in model:
        ad = l[77:79].strip().upper()
        if ad in ("H", "HD", "HS") or l[12:16].strip().startswith("H"):
            continue
        out.append((float(l[30:38]), float(l[38:46]), float(l[46:54])))
    return np.array(out)


def brl_rmsd(models):
    rms = []
    for m in models[:9]:
        h = pose_heavy(m)
        if len(h) != len(REFXYZ):
            rms.append(float("nan"))
            continue
        rms.append(float(np.sqrt(((REFXYZ - h) ** 2).sum(1).mean())))
    return rms


def bpa_distances(models):
    """Minimum heavy-atom distance and centroid distance to the crystallographic BPA."""
    out = []
    for m in models[:9]:
        h = pose_heavy(m)
        if not len(h):
            out.append((float("nan"), float("nan")))
            continue
        dmin = float(np.min(np.linalg.norm(h[:, None, :] - CRY_BPA[None, :, :], axis=2)))
        dc = float(np.linalg.norm(h.mean(0) - CRY_BPA.mean(0)))
        out.append((dmin, dc))
    return out


def run_vina(centre, ligand, seed, out_pdbqt):
    cmd = [VINA, "--receptor", REC, "--ligand", ligand,
           "--center_x", "%.2f" % centre[0], "--center_y", "%.2f" % centre[1],
           "--center_z", "%.2f" % centre[2],
           "--size_x", str(BOX), "--size_y", str(BOX), "--size_z", str(BOX),
           "--exhaustiveness", str(EXH), "--num_modes", "9",
           "--seed", str(seed), "--out", out_pdbqt]
    # Write Vina's output to a file rather than pipes: a pipe reader thread dies on the
    # locale-encoded byte Vina emits under this console, leaving stdout as None (script 151 does the
    # same thing for the same reason).
    log = out_pdbqt.replace(".pdbqt", ".log")
    with open(log, "wb") as fh:
        subprocess.run(cmd, stdout=fh, stderr=subprocess.STDOUT, cwd=os.path.dirname(ligand))
    out = open(log, "rb").read().decode("utf-8", errors="replace")
    scores = []
    for line in out.splitlines():
        s = line.split()
        if len(s) >= 4 and s[0].isdigit():
            try:
                scores.append(float(s[1]))
            except ValueError:
                pass
    return scores


def main():
    # geometry of the sweep
    step = AXIS / DIST
    u1 = np.array([-step[1], step[0], 0.0])              # orthogonal to the axis
    u1 = u1 / np.linalg.norm(u1)
    u2 = np.cross(step, u1)

    offsets = []
    for f in (0.0, 0.25, 0.5, 0.75, 1.0):
        offsets.append(("line_%03d" % round(f * 100), C_VALID + f * AXIS, f, "line"))
    mid = C_VALID + 0.5 * AXIS
    offsets.append(("perp_u1_%03d" % round(0.5 * DIST), mid + 0.5 * DIST * u1,
                    0.5, "perpendicular"))
    offsets.append(("perp_u2_%03d" % round(0.5 * DIST), mid + 0.5 * DIST * u2,
                    0.5, "perpendicular"))

    tmp = os.path.join(tempfile.gettempdir(), "bpa_box_sweep")
    os.makedirs(tmp, exist_ok=True)

    rows = []
    t0 = time.time()
    for label, centre, f, kind in offsets:
        seeds = SEEDS if kind == "line" else SEEDS_PERP
        for ligand, lig_path in (("BRL", LIG_BRL), ("BPA", LIG_BPA)):
            for seed in seeds:
                outp = os.path.join(tmp, "%s_%s_%d.pdbqt" % (label, ligand, seed))
                scores = run_vina(centre, lig_path, seed, outp)
                models = parse_models(outp) if os.path.exists(outp) else []
                if ligand == "BRL":
                    rms = brl_rmsd(models)
                    top = rms[0] if rms else float("nan")
                    best = float(np.nanmin(rms)) if rms else float("nan")
                    row = dict(label=label, kind=kind, fraction=f,
                               centre=" %.2f %.2f %.2f" % tuple(centre),
                               ligand="BRL", seed=seed,
                               score=scores[0] if scores else float("nan"),
                               rmsd_top=top, rmsd_best=best,
                               bpa_dmin=float("nan"), bpa_dcentroid=float("nan"))
                else:
                    dd = bpa_distances(models)
                    dmin, dc = dd[0] if dd else (float("nan"), float("nan"))
                    row = dict(label=label, kind=kind, fraction=f,
                               centre=" %.2f %.2f %.2f" % tuple(centre),
                               ligand="BPA", seed=seed,
                               score=scores[0] if scores else float("nan"),
                               rmsd_top=float("nan"), rmsd_best=float("nan"),
                               bpa_dmin=dmin, bpa_dcentroid=dc)
                rows.append(row)
                el = time.time() - t0
                print("%-16s %-3s seed %-5d score %7.2f  | done %d/%d  (%.0f s)"
                      % (label, ligand, seed, row["score"], len(rows),
                         sum(len(SEEDS if k == "line" else SEEDS_PERP)
                             for _, _, _, k in offsets) * 2, el), flush=True)

    path = os.path.join(OUT, "box_centre_sweep.csv")
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print("wrote %s (%d runs)" % (path, len(rows)))


if __name__ == "__main__":
    main()
