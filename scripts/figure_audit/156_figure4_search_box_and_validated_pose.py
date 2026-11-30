#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""156_figure4_search_box_and_validated_pose.py -- Figure 4, rebuilt around the real finding.

The old Figure 4 showed one thing: a docked BPA pose sitting in the H11 sub-pocket of a
schematic receptor, plus a 2D interaction diagram of that pose.  That pose is now known to be a
product of the search box (the grid centre was the midpoint between the two crystallographic
BRL-49653 molecules, 20 A from either of them), and the validated protocol places BPA in the
Cys285 / Arg288 / Ile341 region instead.  The figure therefore shows the geometry of the
mistake, the corrected pose against the measured one, and the control that supports each claim:

    A  where the box was: two BRL-49653 copies, their midpoint, and the 20 A search box
    B  where BPA goes: the old H11 pose, the crystallographic bisphenol, the validated pose
    C  redocking control, top-ranked pose per seed, four protocols, 2 A criterion
    D  the same control scored on the best of the nine returned modes

Coordinates are projected onto the x-z plane; the projection is stated in the caption.
"""

import glob
import io
import os
import sys

import numpy as np

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.lines import Line2D

BASE = r"D:\DSH Desktop\BPA与MASLD"
TMP = os.path.join(os.environ.get("TEMP", "."), "bpa_vina")
DOCK = os.path.join(BASE, "tools", "docking")
PRG = os.path.join(DOCK, "2PRG.pdb")
CRY = os.path.join(DOCK, "9F7W.pdb")
OLDPOSE = os.path.join(BASE, "BPA_MASLD_Repository", "inputs", "docking",
                       "complex_with_BPA.pdb")
SWEEP = os.path.join(BASE, "results", "docking", "protocol_sweep.csv")
OUTDIRS = [os.path.join(BASE, "CBI_submission", "figures"),
           os.path.join(BASE, "TAP_submission", "figures")]

plt.rcParams.update({"font.family": "serif",
                     "font.serif": ["Times New Roman", "DejaVu Serif"],
                     "font.size": 8})

BOX_CENTRE = np.array([54.7, -21.0, 30.5])
BOX = 20.0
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
            if name == "CA":
                ca[resi] = (T2O[resn], p)
        elif ligand_res and resn == ligand_res and el != "H":
            lig.setdefault(resi, []).append(p)
    return ca, {k: np.array(v) for k, v in lig.items()}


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


# ------------------------------------------------------------------ coordinates
ca_a, _ = parse(PRG, chain="A")
ca_b, _ = parse(PRG, chain="B")
_caa, brl_a = parse(PRG, chain="A", ligand_res="BRL")
_cab, brl_b = parse(PRG, chain="B", ligand_res="BRL")
brlA = brl_a[max(brl_a, key=lambda k: len(brl_a[k]))]
brlB = brl_b[max(brl_b, key=lambda k: len(brl_b[k]))]
midpoint = (brlA.mean(0) + brlB.mean(0)) / 2.0

old_ca, old_lig = parse(OLDPOSE, ligand_res="BPA")
old_xyz = old_lig[max(old_lig, key=lambda k: len(old_lig[k]))]

cry_ca, cry_lig = parse(CRY, chain="A", ligand_res="2OH")
keys_p, keys_c = sorted(ca_a), sorted(cry_ca)
pairs = align("".join(cry_ca[k][0] for k in keys_c), "".join(ca_a[k][0] for k in keys_p))
P = np.array([cry_ca[keys_c[i]][1] for i, _ in pairs])
Q = np.array([ca_a[keys_p[j]][1] for _, j in pairs])
R, t = kabsch(P, Q)
cry = {k: (R @ v.T).T + t for k, v in cry_lig.items()}
cry501 = cry[min(cry)]

new_xyz = None
for f in sorted(glob.glob(os.path.join(TMP, "bpa_pose_*.pdbqt"))) or []:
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
        new_xyz = np.array([[float(l[30:38]), float(l[38:46]), float(l[46:54])]
                            for l in models[0] if l[77:79].strip() not in ("H", "HD", "HS")])
        break
if new_xyz is None:
    raise SystemExit("no validated BPA pose found; run script 153 first")

d_centre = float(np.linalg.norm(brlA.mean(0) - midpoint))
dmin_old_cry = float(np.min(np.linalg.norm(old_xyz[:, None, :] - cry501[None, :, :], axis=2)))
dmin_new_cry = float(np.min(np.linalg.norm(new_xyz[:, None, :] - cry501[None, :, :], axis=2)))
d_old_new = float(np.linalg.norm(old_xyz.mean(0) - new_xyz.mean(0)))
print("box centre = midpoint of the two BRL copies, %.1f A from each" % d_centre)
print("old H11 pose to crystallographic BPA: min %.1f A; new pose: min %.1f A; "
      "old to new: %.1f A" % (dmin_old_cry, dmin_new_cry, d_old_new))


def proj(p):
    """x-z projection."""
    p = np.atleast_2d(p)
    return p[:, 0], p[:, 2]


# ------------------------------------------------------------------ figure
fig = plt.figure(figsize=(15.0, 9.4))
gs = fig.add_gridspec(2, 2, hspace=0.30, wspace=0.24, height_ratios=[1.25, 1.0])

C_A = "#c9cdd4"
C_B = "#e4e7ec"
C_BRL_A = "#1E8449"
C_BRL_B = "#D35400"
C_BOX = "#566573"
C_OLD = "#C0392B"
C_CRY = "#2E86C1"
C_NEW = "#7D3C98"

# ---------------- panel A: the search box -------------------------------
ax = fig.add_subplot(gs[0, 0])
for ca, col in ((ca_a, C_A), (ca_b, C_B)):
    xyz = np.array([ca[k][1] for k in sorted(ca)])
    x, z = proj(xyz)
    ax.plot(x, z, ".", ms=1.6, color=col, zorder=1)
for lig, col, label in ((brlA, C_BRL_A, "BRL-49653 (chain A)"),
                        (brlB, C_BRL_B, "BRL-49653 (chain B)")):
    x, z = proj(lig)
    ax.plot(x, z, "o", ms=3.4, color=col, zorder=4)
    c = lig.mean(0)
    ax.plot(c[0], c[2], "*", ms=13, color=col, markeredgecolor="white", zorder=6)
mx, mz = float(midpoint[0]), float(midpoint[2])
ax.plot(mx, mz, "x", ms=11, mew=2.2, color="black", zorder=7)
bx, bz = float(BOX_CENTRE[0]), float(BOX_CENTRE[2])
ax.add_patch(mpatches.Rectangle((bx - BOX / 2, bz - BOX / 2), BOX, BOX, fill=False,
                                ls="--", lw=1.2, ec=C_BOX, zorder=5))
ax.plot([mx, float(brlA.mean(0)[0])], [mz, float(brlA.mean(0)[2])], lw=0.9,
        color="#444444", zorder=6)
ax.text(mx - 2.0, mz - 4.4, "%.1f Å" % d_centre, fontsize=7.5, ha="center")
ax.set_title("A. The 20 Å search box was centred between the two BRL-49653 copies",
             fontsize=9.6, fontweight="bold", loc="left")
ax.set_xlabel("x (Å)", fontsize=8)
ax.set_ylabel("z (Å)", fontsize=8)
ax.legend(handles=[Line2D([], [], marker="*", ls="", color=C_BRL_A,
                          label="BRL-49653 centroid, chain A"),
                   Line2D([], [], marker="*", ls="", color=C_BRL_B,
                          label="BRL-49653 centroid, chain B"),
                   Line2D([], [], marker="x", ls="", color="black", mew=2,
                          label="box centre (their midpoint)"),
                   mpatches.Patch(fc="none", ec=C_BOX, ls="--",
                                  label="20 × 20 × 20 Å search box")],
          fontsize=6.4, loc="lower left", framealpha=0.95)
ax.set_aspect("equal", adjustable="datalim")

# ---------------- panel B: the poses ------------------------------------
ax = fig.add_subplot(gs[0, 1])
xyz = np.array([ca_a[k][1] for k in sorted(ca_a)])
x, z = proj(xyz)
ax.plot(x, z, ".", ms=1.6, color=C_A, zorder=1)
ax.add_patch(mpatches.Rectangle((bx - BOX / 2, bz - BOX / 2), BOX, BOX, fill=False,
                                ls="--", lw=1.2, ec=C_BOX, zorder=2))
for arr, col, ms, label in ((old_xyz, C_OLD, 4.2, "docked BPA, manuscript grid (H11 pose)"),
                            (cry501, C_CRY, 4.2, "crystallographic BPA (PDB 9F7W)"),
                            (new_xyz, C_NEW, 3.2, "docked BPA, validated protocol")):
    x, z = proj(arr)
    ax.plot(x, z, "o", ms=ms, color=col, alpha=0.9, zorder=4)
c_old, c_cry, c_new = old_xyz.mean(0), cry501.mean(0), new_xyz.mean(0)
ax.plot([c_cry[0], c_new[0]], [c_cry[2], c_new[2]], lw=2.0, color=C_NEW, alpha=0.5, zorder=3)
ax.text(c_new[0] - 12.5, c_new[2] - 5.5, "min %.1f Å" % dmin_new_cry,
        fontsize=7.5, color=C_NEW)
ax.text(c_old[0] - 6.0, c_old[2] + 3.2, "H11 pose\n%.1f Å from BPA" % dmin_old_cry,
        fontsize=7.5, color=C_OLD)
ax.set_title("B. The validated protocol puts BPA where the crystal puts it",
             fontsize=9.6, fontweight="bold", loc="left")
ax.set_xlabel("x (Å)", fontsize=8)
ax.set_ylabel("z (Å)", fontsize=8)
ax.legend(handles=[Line2D([], [], marker="o", ls="", color=C_OLD, label="H11 pose (manuscript grid)"),
                   Line2D([], [], marker="o", ls="", color=C_CRY, label="crystallographic BPA (9F7W)"),
                   Line2D([], [], marker="o", ls="", color=C_NEW, label="validated protocol"),
                   mpatches.Patch(fc="none", ec=C_BOX, ls="--", label="manuscript search box")],
          fontsize=6.4, loc="lower left", framealpha=0.95)
ax.set_aspect("equal", adjustable="datalim")

# ---------------- panels C and D: the control ---------------------------
import csv
rows = list(csv.DictReader(open(SWEEP, encoding="utf-8-sig")))
VAR_LABEL = {"A_box20_ex32": "dry\n$ex$=32",
             "B_box20_ex64": "dry\n$ex$=64",
             "C_box20_ex32_waters": "+ crystal\nwaters",
             "D_box24_ex32": "24 Å box\ndry"}
variant_order = [v for v in VAR_LABEL if any(r["variant"] == v for r in rows)]

for panel, col, title in (
        (gs[1, 0], "top_pose_rmsd_A",
         "C. Redocking control: the top-ranked pose"),
        (gs[1, 1], "best_of_9_rmsd_A",
         "D. The same control scored on the best of nine modes")):
    ax = fig.add_subplot(panel)
    for i, v in enumerate(variant_order):
        vals = [float(r[col]) for r in rows if r["variant"] == v]
        jitter = np.linspace(-0.12, 0.12, len(vals))
        ax.plot(np.full(len(vals), i) + jitter, vals, "o", ms=6,
                color=("#1E8449" if v.startswith("C") else "#7F8C8D"),
                markeredgecolor="white", zorder=3)
        ax.hlines(np.mean(vals), i - 0.28, i + 0.28, color="black", lw=1.4, zorder=4)
        ax.text(i, max(vals) + 0.35, "%.2f" % np.mean(vals), fontsize=7, ha="center")
    ax.axhline(2.0, ls="--", lw=1.1, color="#C0392B")
    ax.text(len(variant_order) - 0.5, 2.15, "2 Å criterion", fontsize=6.8,
            color="#C0392B", ha="right")
    ax.set_xticks(range(len(variant_order)))
    ax.set_xticklabels([VAR_LABEL[v] for v in variant_order], fontsize=7)
    ax.set_ylabel("RMSD to crystal pose (Å)", fontsize=8)
    ax.set_title(title, fontsize=9.6, fontweight="bold", loc="left")
    ax.grid(axis="y", alpha=0.25)
    ax.set_ylim(0, max(10.5, max(float(r[col]) for r in rows) + 1.0))

fig.text(0.5, 0.012,
         "All panels use the same coordinate frame; structure panels are projections onto the "
         "x–z plane. Redocking: BRL-49653 from 2PRG, five seeds per protocol; the dashed line "
         "marks the conventional 2 Å criterion.",
         ha="center", fontsize=6.8, color="#444444")

tmp_png = os.path.join(BASE, "_tmp_fig4_new.png")
fig.savefig(tmp_png, dpi=600, bbox_inches="tight", facecolor="white")
for d in OUTDIRS:
    os.makedirs(d, exist_ok=True)
    fig.savefig(os.path.join(d, "Figure_4_Docking.pdf"), bbox_inches="tight",
                facecolor="white")
plt.close(fig)

from PIL import Image
img = Image.open(tmp_png).convert("RGB")
for d in OUTDIRS:
    img.save(os.path.join(d, "Figure_4_Docking.png"), dpi=(600, 600))
    img.save(os.path.join(d, "Figure_4_Docking.tiff"), dpi=(600, 600),
             compression="tiff_lzw")
print("wrote Figure_4_Docking .png/.tiff/.pdf to both editions (%d x %d px)" % img.size)
os.remove(tmp_png)
