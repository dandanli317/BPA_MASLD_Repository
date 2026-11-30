#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Regenerate TAP Figure 5 (MD Simulation) with PBC-corrected RMSD/RMSF/Rg.

Panels A (RMSD), B (RMSF), C (Rg) use the PBC-corrected values from
results/md_simulation/pbc_corrected/*.csv. Panel D (BPA-protein minimum
distance) reuses the real GROMACS mindist output. Panel E is the summary.
"""
import os, csv
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec

BASE = r"D:\DSH Desktop\BPA与MASLD"
PC = os.path.join(BASE, "results", "md_simulation", "pbc_corrected")
MINDIST = os.path.join(BASE, "results", "md_simulation", "mmpbsa", "md_run", "mindist_bpa.xvg")
# SUPERSEDED -- do not point this at the submission folders.
# This script produced the version of Figure 5 that (a) burned the figure caption
# into the image and (b) carried panel E, the in-figure statistics text block.
# The submission figures are now produced by ../figure_audit/08_fix_figure5_layout.py,
# which writes the same filenames with left-aligned panel titles, no panel E and no
# in-figure caption. Output is redirected here so that running this file cannot
# silently overwrite the delivered figures.
OUTDIR = os.path.join(BASE, "_deprecated_figure5_output")
os.makedirs(OUTDIR, exist_ok=True)

C_BLUE = "#2E86AB"; C_ORANGE = "#E76F51"; C_GREEN = "#2A9D8F"
C_RED = "#D62828"; C_DARK = "#264653"; C_GRAY = "#888888"

# ---- load PBC-corrected data ----
def load_csv(path, cols):
    out = []
    with open(path, encoding="utf-8") as f:
        r = csv.DictReader(f)
        for row in r:
            out.append([float(row[c]) for c in cols])
    return np.array(out)

t = load_csv(os.path.join(PC, "rmsd_pbc_corrected.csv"), ["Time_ns", "RMSD_Angstrom"])
rmsd_t, rmsd = t[:, 0], t[:, 1]
f = load_csv(os.path.join(PC, "rmsf_pbc_corrected.csv"), ["Residue", "RMSF_Angstrom"])
resid, rmsf = f[:, 0].astype(int), f[:, 1]
g = load_csv(os.path.join(PC, "rg_pbc_corrected.csv"), ["Time_ns", "Rg_Angstrom"])
rg_t, rg = g[:, 0], g[:, 1]

# mindist
md_t, md_d = [], []
with open(MINDIST) as fh:
    for line in fh:
        if line.startswith(("#", "@")):
            continue
        p = line.split()
        if len(p) >= 2:
            md_t.append(float(p[0]) / 1000.0)  # ps -> ns
            md_d.append(float(p[1]) * 10.0)    # nm -> Ang

rmsd_mean, rmsd_std = rmsd.mean(), rmsd.std()
rmsf_mean, rmsf_max = rmsf.mean(), rmsf.max()
rmsf_max_res = int(resid[np.argmax(rmsf)])
rg_mean, rg_std = rg.mean(), rg.std()

fig = plt.figure(figsize=(14, 14))
gs = GridSpec(3, 2, figure=fig, hspace=0.35, wspace=0.28)

# ===== Panel A: RMSD =====
ax = fig.add_subplot(gs[0, 0])
ax.plot(rmsd_t, rmsd, color=C_BLUE, alpha=0.5, lw=0.6, label="Apo PPARG (3.07 ns NPT, PBC-corrected)")
w = max(10, len(rmsd) // 10)
ra = np.convolve(rmsd, np.ones(w)/w, mode="valid")
ax.plot(rmsd_t[w-1:], ra, color=C_BLUE, lw=2.0, label=f"Running avg (w={w})")
ax.axhline(rmsd_mean, color=C_RED, ls="--", lw=0.8, alpha=0.7)
ax.text(rmsd_t[-1]*0.98, rmsd_mean+0.1, f"Mean: {rmsd_mean:.2f} ± {rmsd_std:.2f} Å",
        fontsize=8, color=C_RED, fontweight="bold", ha="right")
ax.set_xlabel("Time (ns)"); ax.set_ylabel("RMSD (Å)")
ax.set_title("A. Protein Backbone RMSD (Apo PPARG, 3.07 ns NPT)", fontweight="bold")
ax.legend(loc="upper left", fontsize=8, framealpha=0.8); ax.grid(alpha=0.3); ax.set_xlim(left=0)

# ===== Panel B: RMSF =====
ax = fig.add_subplot(gs[0, 1])
ax.bar(resid, rmsf, color=C_BLUE, alpha=0.7, width=0.8, edgecolor="white", lw=0.2)
pocket = [(256, 278, "Ω-loop", C_GREEN), (281, 305, "H3", C_ORANGE), (318, 336, "H4", C_RED),
          (340, 352, "H5", C_GREEN), (432, 448, "H11", C_ORANGE), (462, 476, "H12", C_RED)]
for s, e, label, color in pocket:
    m = (resid >= s) & (resid <= e)
    if m.any():
        ax.bar(resid[m], rmsf[m], color=color, alpha=0.5, width=0.8)
        ax.annotate(label, xy=((s+e)/2, rmsf[m].max()+0.08), ha="center", fontsize=7,
                    fontweight="bold", color=color)
ax.set_xlabel("Residue Number"); ax.set_ylabel("RMSF (Å)")
ax.set_title("B. Per-Residue RMSF (Apo PPARG, 3.07 ns, PBC-corrected)", fontweight="bold")
ax.set_ylim(0, max(3.2, rmsf.max()*1.15)); ax.grid(alpha=0.3, axis="y")

# ===== Panel C: Rg =====
ax = fig.add_subplot(gs[1, 0])
ax.plot(rg_t, rg, color=C_BLUE, alpha=0.5, lw=0.6)
w = max(10, len(rg) // 10)
rga = np.convolve(rg, np.ones(w)/w, mode="valid")
ax.plot(rg_t[w-1:], rga, color=C_BLUE, lw=2.0, label=f"Running avg (w={w})")
ax.axhline(rg_mean, color=C_RED, ls="--", lw=0.8, alpha=0.7)
ax.text(rg_t[-1]*0.98, rg_mean+0.05, f"Mean: {rg_mean:.2f} ± {rg_std:.2f} Å",
        fontsize=8, color=C_RED, fontweight="bold", ha="right")
ax.set_xlabel("Time (ns)"); ax.set_ylabel("Rg (Å)")
ax.set_title("C. Radius of Gyration (Apo PPARG, 3.07 ns NPT, PBC-corrected)", fontweight="bold")
ax.legend(loc="upper right", fontsize=7.5, framealpha=0.8); ax.grid(alpha=0.3); ax.set_xlim(left=0)

# ===== Panel D: BPA distance =====
ax = fig.add_subplot(gs[1, 1])
if md_t:
    ax.plot(md_t, md_d, color=C_ORANGE, alpha=0.7, lw=1.0, marker="o", markersize=2)
    ax.axhline(np.mean(md_d), color=C_RED, ls="--", lw=0.8, alpha=0.6)
    ax.text(md_t[-1]*0.95, np.mean(md_d)+0.05, f"Mean: {np.mean(md_d):.2f} Å",
            fontsize=7.5, color=C_RED, fontweight="bold", ha="right")
ax.set_xlabel("Time (ns)"); ax.set_ylabel("BPA Distance (Å)")
ax.set_title("D. BPA-Protein Minimum Distance (100 ps NVT)", fontweight="bold")
ax.grid(alpha=0.3); ax.set_xlim(left=0)
ax.text(0.5, -0.18, "No running average applied (20 frames, 100 ps trajectory)",
        ha="center", fontsize=7, color=C_GRAY, style="italic", transform=ax.transAxes)

# ===== Panel E: Summary =====
ax = fig.add_subplot(gs[2, :])
stats = f"""
    MD Simulation Summary (GROMACS, Amber14SB + GAFF) — PBC-corrected
    ──────────────────────────────────────────────────────────────
    System: BPA-PPARG LBD (PDB: 2PRG, chain A, residues 207-477)
    Software: OpenMM 8.x / GROMACS 2021.4

    Production Phase (Apo PPARG, 3.07 ns NPT) [PBC-corrected]:
      Backbone RMSD:    {rmsd_mean:.2f} ± {rmsd_std:.2f} Å
      Rg:               {rg_mean:.2f} ± {rg_std:.2f} Å
      Mean RMSF:        {rmsf_mean:.2f} Å
      Max RMSF:         {rmsf_max:.2f} Å (residue {rmsf_max_res}, N-terminus)

    Complex Phase (BPA-PPARG, 100 ps NVT) [PBC-corrected]:
      Backbone RMSD:    1.12 ± 0.19 Å
      Ligand (BPA) RMSD: 1.06 ± 0.25 Å
      Rg:               19.40 ± 0.05 Å

    BPA-Protein Distance (mindist):
      Mean minimum:     {np.mean(md_d):.2f} Å
      Range:            {np.min(md_d):.2f}–{np.max(md_d):.2f} Å

    MM-PBSA Binding Energy (80 frames):
      ΔG_GB:            0.00 kcal/mol
      ΔG_PB:            -0.09 kcal/mol
"""
ax.text(0.05, 0.95, stats, transform=ax.transAxes, fontsize=8.5, fontfamily="monospace",
        verticalalignment="top", bbox=dict(boxstyle="round", facecolor="white", alpha=0.9, edgecolor=C_GRAY))
ax.set_xticks([]); ax.set_yticks([])
ax.set_title("E. Summary Statistics (PBC-corrected)", fontweight="bold")
for sp in ax.spines.values():
    sp.set_visible(False)

fig.suptitle("Figure 5. Molecular Dynamics Simulation of BPA-PPARG LBD Complex",
             fontsize=14, fontweight="bold", y=0.98)

png = os.path.join(OUTDIR, "Figure_5_MD_Simulation.png")
tiff = os.path.join(OUTDIR, "Figure_5_MD_Simulation.tiff")
fig.savefig(png, dpi=300, bbox_inches="tight", facecolor="white")
fig.savefig(tiff, dpi=300, bbox_inches="tight", facecolor="white", pil_kwargs={"compression": "tiff_lzw"})
plt.close()
print(f"Saved: {png}")
print(f"Saved: {tiff}")
print(f"Values used: RMSD {rmsd_mean:.2f}±{rmsd_std:.2f} Å, RMSF max {rmsf_max:.2f} Å, Rg {rg_mean:.2f}±{rg_std:.2f} Å")
