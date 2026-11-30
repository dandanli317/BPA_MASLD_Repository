#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""162_figure4_ribbon.py -- Figure 4 with a ribbon-style structure rendering, drawn locally.

Replaces the C-alpha dot plot of script 156 with a trace that reads like a cartoon: the C-alpha
path is drawn as a depth-shaded tube whose width and colour follow the secondary structure that
mdtraj assigns (helix / strand / coil), and the ligands are drawn as ball-and-stick.  Nothing
outside the Python stack is needed, so the figure is reproducible on this machine.

Layout is unchanged:

    A  the 20 A search box, the two BRL-49653 copies and their midpoint
    B  the H11 pose, the crystallographic BPA and the pose from the validated protocol
    C  redocking control, top-ranked pose per seed, four protocols, 2 A criterion
    D  the same runs scored on the best of the nine returned modes

Projection stays x-z so that the search box is drawn to scale (its edges run along x and z).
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
from matplotlib.collections import LineCollection
from matplotlib.lines import Line2D

import mdtraj as md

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

SS_COLOUR = {"H": "#B03A2E", "E": "#D4AC0D", "C": "#7F8C8D"}


# ------------------------------------------------------------------ geometry
def parse_ligands(path, chain=None, ligand_res=None):
    lig = {}
    for line in open(path, encoding="utf-8", errors="replace"):
        if line[:6] not in ("HETATM", "ATOM  "):
            continue
        if chain is not None and line[21] != chain:
            continue
        resn = line[17:20].strip()
        if ligand_res and resn == ligand_res:
            name = line[12:16].strip()
            el = (line[76:78].strip() or name[0]).upper()
            if el == "H":
                continue
            p = np.array([float(line[30:38]), float(line[38:46]), float(line[46:54])])
            lig.setdefault(int(line[22:26]), []).append((name, el, p))
    return lig


def as_arrays(recs):
    xyz = np.array([r[2] for r in recs])
    els = [r[1] for r in recs]
    return xyz, els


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


# ------------------------------------------------------------------ protein trace
traj = md.load(PRG)
ss = md.compute_dssp(traj, simplified=True)[0]
ca_idx = traj.topology.select("name CA")
chains = {}
for i, atom in zip(ca_idx, traj.topology.atoms):
    pass
ca_atoms = [traj.topology.atom(i) for i in ca_idx]
res_ss = {}
for i, a in zip(ca_idx, ca_atoms):
    res_ss[a.residue.index] = ss[a.residue.index]
print("C-alpha atoms: %d ; secondary structure %s"
      % (len(ca_idx), {k: list(res_ss.values()).count(k) for k in "HEC"}))

xyz_all = traj.xyz[0]


def trace(residue_filter):
    pts, cols, widths, depth = [], [], [], []
    for i, atom in zip(ca_idx, ca_atoms):
        if not residue_filter(atom.residue):
            continue
        p = xyz_all[atom.index]
        code = res_ss.get(atom.residue.index, "C")
        pts.append(p)
        cols.append(SS_COLOUR.get(code, SS_COLOUR["C"]))
        widths.append({"H": 3.6, "E": 2.8, "C": 1.9}.get(code, 1.9))
        depth.append(p[1])
    return np.array(pts), cols, np.array(widths), np.array(depth)


def draw_trace(ax, recs, alpha=1.0, lighten=0.55, zbase=2):
    pts, cols, widths, depth = recs
    if len(pts) < 2:
        return
    dmin, dmax = depth.min(), depth.max()
    segs, seg_cols, seg_lw, seg_depth = [], [], [], []
    for k in range(len(pts) - 1):
        segs.append([(pts[k][0], pts[k][2]), (pts[k + 1][0], pts[k + 1][2])])
        t = (depth[k] - dmin) / (dmax - dmin + 1e-9)
        r, g, b = matplotlib.colors.to_rgb(cols[k])
        f = lighten * (1.0 - t)                     # far segments are lighter
        seg_cols.append((r + (1 - r) * f, g + (1 - g) * f, b + (1 - b) * f, alpha))
        seg_lw.append(widths[k])
        seg_depth.append(depth[k])
    segs = [s for _d, s in sorted(zip(seg_depth, segs), key=lambda x: -x[0])]
    seg_cols = [c for _d, c in sorted(zip(seg_depth, seg_cols), key=lambda x: -x[0])]
    seg_lw = [w for _d, w in sorted(zip(seg_depth, seg_lw), key=lambda x: -x[0])]
    ax.add_collection(LineCollection(segs, colors=seg_cols, linewidths=seg_lw,
                                     capstyle="round", zorder=zbase))


# ------------------------------------------------------------------ ligand drawing
COVALENT = {"C": 0.77, "N": 0.75, "O": 0.73, "S": 1.05}
ELEM_COLOUR = {"C": "#4D5656", "N": "#2E86C1", "O": "#C0392B", "S": "#B7950B"}


def draw_ligand(ax, xyz, els, colour, alpha=1.0, zorder=6, lw=1.5, ms=28):
    atoms = np.array([ELEM_COLOUR.get(e, "#4D5656") if e == "C" else ELEM_COLOUR.get(e, "#4D5656")
                      for e in els])
    n = len(xyz)
    for i in range(n):
        for j in range(i + 1, n):
            d = float(np.linalg.norm(xyz[i] - xyz[j]))
            lim = COVALENT.get(els[i], 0.8) + COVALENT.get(els[j], 0.8) + 0.35
            if d <= lim:
                ax.plot([xyz[i][0], xyz[j][0]], [xyz[i][2], xyz[j][2]],
                        "-", lw=lw, color=colour, alpha=alpha, zorder=zorder,
                        solid_capstyle="round")
    ax.scatter(xyz[:, 0], xyz[:, 2], s=ms, facecolor=colour, edgecolor="white",
               linewidth=0.6, alpha=alpha, zorder=zorder + 1)


# ------------------------------------------------------------------ data
brlA = parse_ligands(PRG, chain="A", ligand_res="BRL")
brlB = parse_ligands(PRG, chain="B", ligand_res="BRL")
brlA = brlA[max(brlA, key=lambda k: len(brlA[k]))]
brlB = brlB[max(brlB, key=lambda k: len(brlB[k]))]
brlA_xyz, brlA_el = as_arrays(brlA)
brlB_xyz, brlB_el = as_arrays(brlB)
midpoint = (brlA_xyz.mean(0) + brlB_xyz.mean(0)) / 2.0
d_centre = float(np.linalg.norm(brlA_xyz.mean(0) - midpoint))

old = parse_ligands(OLDPOSE, ligand_res="BPA")
old_xyz, old_el = as_arrays(old[max(old, key=lambda k: len(old[k]))])

# crystal BPA, superposed on 2PRG chain A.
# The column parser is used on purpose: mdtraj's chain 0 in 9F7W is not the ligand-binding
# chain, and pairing through it gave a spurious 0.18 A fit that placed the crystal BPA ~50 A
# from the pocket. With the parser the numbers reproduce the verified ones (1.77 A fit, crystal
# BPA 0.6 A from the validated pose and 28.8 A from the H11 pose).
def pdb_chain_ca(path, chain):
    out = []
    for line in open(path, encoding="utf-8", errors="replace"):
        if line[:6] == "ATOM  " and line[21] == chain and line[12:16].strip() == "CA":
            out.append((int(line[22:26]), line[17:20].strip(),
                        np.array([float(line[30:38]), float(line[38:46]), float(line[46:54])])))
    return out


prg_ca_col = pdb_chain_ca(PRG, "A")
cry_ca_col = pdb_chain_ca(CRY, "A")
pairs = align("".join(T2O.get(r[1], "X") for r in cry_ca_col),
              "".join(T2O.get(r[1], "X") for r in prg_ca_col))
P = np.array([cry_ca_col[i][2] for i, _ in pairs])
Q = np.array([prg_ca_col[j][2] for _, j in pairs])
R, t = kabsch(P, Q)
sup_rmsd = float(np.sqrt((((R @ P.T).T + t - Q) ** 2).sum(1).mean()))
print("9F7W on 2PRG chain A: %.2f A over %d C-alpha" % (sup_rmsd, len(pairs)))
cry_lig = parse_ligands(CRY, chain="A", ligand_res="2OH")
cry_xyz_all = {}
for k, recs in cry_lig.items():
    xyz, els = as_arrays(recs)
    cry_xyz_all[k] = ((R @ xyz.T).T + t, els)
cry501_xyz, cry501_el = cry_xyz_all[min(cry_xyz_all)]
print("crystal BPA centroid after superposition: %s" % np.round(cry501_xyz.mean(0), 1))

new_xyz = None
for f in sorted(glob.glob(os.path.join(TMP, "bpa_pose_*.pdbqt"))):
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
    raise SystemExit("run script 153 first (no validated BPA pose found)")

dmin_new = float(np.min(np.linalg.norm(new_xyz[:, None, :] - cry501_xyz[None, :, :], axis=2)))
dmin_old = float(np.min(np.linalg.norm(old_xyz[:, None, :] - cry501_xyz[None, :, :], axis=2)))
print("box centre %.1f A from each BRL copy; new pose %.1f A from crystal; old %.1f A"
      % (d_centre, dmin_new, dmin_old))

# ------------------------------------------------------------------ figure
fig = plt.figure(figsize=(15.0, 9.6))
gs = fig.add_gridspec(2, 2, hspace=0.26, wspace=0.24, height_ratios=[1.3, 1.0])

C_BRL_A, C_BRL_B = "#1E8449", "#D35400"
C_OLD, C_CRY, C_NEW = "#C0392B", "#2E86C1", "#7D3C98"
C_BOX = "#566573"

# ---------------- A
ax = fig.add_subplot(gs[0, 0])
trace_B = trace(lambda r: r.chain.index == 1)
draw_trace(ax, trace_B, alpha=0.35, lighten=0.8, zbase=1)
draw_trace(ax, trace(lambda r: r.chain.index == 0), zbase=2)
draw_ligand(ax, brlA_xyz, brlA_el, C_BRL_A, zorder=6)
draw_ligand(ax, brlB_xyz, brlB_el, C_BRL_B, zorder=6)
mx, mz = float(midpoint[0]), float(midpoint[2])
bx, bz = float(BOX_CENTRE[0]), float(BOX_CENTRE[2])
ax.add_patch(mpatches.Rectangle((bx - BOX / 2, bz - BOX / 2), BOX, BOX, fill=False,
                                ls="--", lw=1.2, ec=C_BOX, zorder=8))
ax.plot([mx, float(brlA_xyz.mean(0)[0])], [mz, float(brlA_xyz.mean(0)[2])],
        lw=1.0, color="#333333", zorder=9)
ax.plot(mx, mz, "x", ms=12, mew=2.4, color="black", zorder=10)
ax.text(mx - 1.5, mz - 4.2, "%.1f Å" % d_centre, fontsize=8, ha="center", zorder=10,
        bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85))
ax.set_title("A. The search box was centred between the two BRL-49653 copies",
             fontsize=9.6, fontweight="bold", loc="left")
ax.set_xlabel("x (Å)", fontsize=8)
ax.set_ylabel("z (Å)", fontsize=8)
ax.legend(handles=[Line2D([], [], marker="o", ls="", color=C_BRL_A, label="BRL-49653, chain A"),
                   Line2D([], [], marker="o", ls="", color=C_BRL_B, label="BRL-49653, chain B"),
                   Line2D([], [], marker="x", ls="", color="black", mew=2,
                          label="box centre (their midpoint)"),
                   mpatches.Patch(fc="none", ec=C_BOX, ls="--", label="20 × 20 × 20 Å box"),
                   Line2D([], [], color=SS_COLOUR["H"], lw=3.0, label="helix"),
                   Line2D([], [], color=SS_COLOUR["E"], lw=2.4, label="strand"),
                   Line2D([], [], color=SS_COLOUR["C"], lw=1.8, label="coil")],
          fontsize=6.2, loc="lower left", framealpha=0.95, ncol=1)
ax.set_aspect("equal", adjustable="datalim")

# ---------------- B
ax = fig.add_subplot(gs[0, 1])
draw_trace(ax, trace(lambda r: r.chain.index == 0), zbase=2)
ax.add_patch(mpatches.Rectangle((bx - BOX / 2, bz - BOX / 2), BOX, BOX, fill=False,
                                ls="--", lw=1.2, ec=C_BOX, zorder=8))
draw_ligand(ax, cry501_xyz, cry501_el, C_CRY, alpha=0.95, zorder=6)
draw_ligand(ax, old_xyz, old_el, C_OLD, alpha=0.95, zorder=6)
draw_ligand(ax, new_xyz, ["C"] * len(new_xyz), C_NEW, alpha=0.95, zorder=6, ms=22, lw=1.2)
c_old, c_cry, c_new = old_xyz.mean(0), cry501_xyz.mean(0), new_xyz.mean(0)
ax.plot([c_cry[0], c_new[0]], [c_cry[2], c_new[2]], lw=2.2, color=C_NEW, alpha=0.45, zorder=5)
ax.text(c_new[0] - 13.5, c_new[2] - 4.6, "min %.1f Å" % dmin_new, fontsize=8, color=C_NEW,
        bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85))
ax.text(c_old[0] - 7.0, c_old[2] + 2.6, "H11 pose\n%.1f Å from BPA" % dmin_old, fontsize=8,
        color=C_OLD, bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85))
ax.set_title("B. Validated docking puts BPA where the co-crystal puts it",
             fontsize=9.6, fontweight="bold", loc="left")
ax.set_xlabel("x (Å)", fontsize=8)
ax.set_ylabel("z (Å)", fontsize=8)
ax.legend(handles=[Line2D([], [], marker="o", ls="", color=C_OLD, label="H11 pose (original grid)"),
                   Line2D([], [], marker="o", ls="", color=C_CRY, label="crystallographic BPA (9F7W)"),
                   Line2D([], [], marker="o", ls="", color=C_NEW, label="validated protocol"),
                   mpatches.Patch(fc="none", ec=C_BOX, ls="--", label="original search box")],
          fontsize=6.4, loc="lower left", framealpha=0.95)
ax.set_aspect("equal", adjustable="datalim")

# ---------------- C, D
import csv
rows = list(csv.DictReader(open(SWEEP, encoding="utf-8-sig")))
VAR_LABEL = {"A_box20_ex32": "dry\n$ex$ = 32",
             "B_box20_ex64": "dry\n$ex$ = 64",
             "C_box20_ex32_waters": "+ crystal\nwaters",
             "D_box24_ex32": "24 Å box\ndry"}
order = [v for v in VAR_LABEL if any(r["variant"] == v for r in rows)]

for panel, col, title in (
        (gs[1, 0], "top_pose_rmsd_A", "C. Redocking control: the top-ranked pose"),
        (gs[1, 1], "best_of_9_rmsd_A", "D. The same control scored on the best of nine modes")):
    ax = fig.add_subplot(panel)
    for i, v in enumerate(order):
        vals = [float(r[col]) for r in rows if r["variant"] == v]
        jitter = np.linspace(-0.12, 0.12, len(vals))
        ax.plot(np.full(len(vals), i) + jitter, vals, "o", ms=6.5,
                color=("#1E8449" if v.startswith("C") else "#7F8C8D"),
                markeredgecolor="white", zorder=3)
        ax.hlines(np.mean(vals), i - 0.28, i + 0.28, color="black", lw=1.5, zorder=4)
        ax.text(i, max(vals) + 0.35, "%.2f" % np.mean(vals), fontsize=7.5, ha="center")
    ax.axhline(2.0, ls="--", lw=1.1, color="#C0392B")
    ax.text(len(order) - 0.52, 2.2, "2 Å criterion", fontsize=7, color="#C0392B", ha="right")
    ax.set_xticks(range(len(order)))
    ax.set_xticklabels([VAR_LABEL[v] for v in order], fontsize=7.5)
    ax.set_ylabel("RMSD to crystal pose (Å)", fontsize=8)
    ax.set_title(title, fontsize=9.6, fontweight="bold", loc="left")
    ax.grid(axis="y", alpha=0.25)
    ax.set_ylim(0, max(10.5, max(float(r[col]) for r in rows) + 1.0))

fig.text(0.5, 0.012,
         "Cα trace coloured and weighted by secondary structure (mdtraj assignment); ligands are "
         "ball-and-stick. Structure panels are projections onto the x–z plane, in which the search "
         "box is drawn to scale. Redocking: BRL-49653 from 2PRG, five seeds per protocol.",
         ha="center", fontsize=6.8, color="#444444")

tmp_png = os.path.join(BASE, "_tmp_fig4_ribbon.png")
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
    img.save(os.path.join(d, "Figure_4_Docking.tiff"), dpi=(600, 600), compression="tiff_lzw")
print("wrote Figure_4_Docking .png/.tiff/.pdf to both editions (%d x %d px)" % img.size)
os.remove(tmp_png)
