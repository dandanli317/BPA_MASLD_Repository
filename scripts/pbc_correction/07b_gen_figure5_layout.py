#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Figure 5 layout fixes: left-align the panel titles, and drop panel E.

Two problems addressed
----------------------
1.  Title alignment.  Panel titles were set with matplotlib's default centred
    alignment.  Because the titles have different lengths -- "A. Protein
    Backbone RMSD (Apo PPARG, 3.07 ns NPT)" vs. "C. Radius of Gyration (Apo
    PPARG, 3.07 ns NPT, PBC-corrected)" -- their left edges did not line up,
    so C and D appeared indented relative to A and B.  All titles now use
    loc="left", which anchors each title to the left edge of its own axes and
    makes the four titles align exactly.

2.  Panel E removed.  Panel E was a text dump of the simulation summary
    statistics rendered inside the figure.  Every value it contained is already
    reported in Supplementary Table S7 (structural stability metrics, pocket
    RMSF, MM-PBSA components) and in Section 3.8 of the manuscript, and Elsevier
    style discourages embedding result tables as image text.  The figure is now
    a clean 2 x 2 panel figure; the caption no longer describes a panel E.
    Nothing numerical is lost: the same numbers remain in Table S7 (now cited in
    Section 3.8) and in the main text.

Output
------
Writes Figure_5_MD_Simulation.png/.tiff to both submission figure folders.
The previous version wrote only to TAP_submission/figures, so the CBI copy had
to be placed by hand; this script keeps the two in sync.
"""

import csv
import os

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
import numpy as np
from PIL import Image

BASE = r"D:\DSH Desktop\BPA与MASLD"
PC = os.path.join(BASE, "results", "md_simulation", "pbc_corrected")
MINDIST = os.path.join(BASE, "results", "md_simulation", "mmpbsa", "md_run", "mindist_bpa.xvg")
TARGET_DIRS = [
    os.path.join(BASE, "CBI_submission", "figures"),
    os.path.join(BASE, "TAP_submission", "figures"),
]

C_BLUE = "#2E86AB"
C_ORANGE = "#E76F51"
C_GREEN = "#2A9D8F"
C_RED = "#D62828"
C_GRAY = "#888888"


def load_csv(path, cols):
    out = []
    with open(path, encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            out.append([float(row[c]) for c in cols])
    return np.array(out)


def main():
    t = load_csv(os.path.join(PC, "rmsd_pbc_corrected.csv"), ["Time_ns", "RMSD_Angstrom"])
    rmsd_t, rmsd = t[:, 0], t[:, 1]
    f = load_csv(os.path.join(PC, "rmsf_pbc_corrected.csv"), ["Residue", "RMSF_Angstrom"])
    resid, rmsf = f[:, 0].astype(int), f[:, 1]
    g = load_csv(os.path.join(PC, "rg_pbc_corrected.csv"), ["Time_ns", "Rg_Angstrom"])
    rg_t, rg = g[:, 0], g[:, 1]

    md_t, md_d = [], []
    with open(MINDIST) as fh:
        for line in fh:
            if line.startswith(("#", "@")):
                continue
            p = line.split()
            if len(p) >= 2:
                md_t.append(float(p[0]) / 1000.0)   # ps -> ns
                md_d.append(float(p[1]) * 10.0)     # nm -> Angstrom

    rmsd_mean, rmsd_std = rmsd.mean(), rmsd.std()
    rg_mean, rg_std = rg.mean(), rg.std()

    fig = plt.figure(figsize=(14, 9.5))
    gs = GridSpec(2, 2, figure=fig, hspace=0.32, wspace=0.26)

    # ===== Panel A: RMSD =====
    ax = fig.add_subplot(gs[0, 0])
    ax.plot(rmsd_t, rmsd, color=C_BLUE, alpha=0.5, lw=0.6,
            label="Apo PPARG (3.07 ns NPT, PBC-corrected)")
    w = max(10, len(rmsd) // 10)
    ra = np.convolve(rmsd, np.ones(w) / w, mode="valid")
    ax.plot(rmsd_t[w - 1:], ra, color=C_BLUE, lw=2.0, label=f"Running avg (w={w})")
    ax.axhline(rmsd_mean, color=C_RED, ls="--", lw=0.8, alpha=0.7)
    ax.text(rmsd_t[-1] * 0.98, rmsd_mean + 0.1,
            f"Mean: {rmsd_mean:.2f} \u00b1 {rmsd_std:.2f} \u00c5",
            fontsize=8, color=C_RED, fontweight="bold", ha="right")
    ax.set_xlabel("Time (ns)")
    ax.set_ylabel("RMSD (\u00c5)")
    ax.set_title("A. Protein Backbone RMSD (Apo PPARG, 3.07 ns NPT)",
                 fontweight="bold", loc="left")
    ax.legend(loc="upper left", fontsize=8, framealpha=0.8)
    ax.grid(alpha=0.3)
    ax.set_xlim(left=0)

    # ===== Panel B: RMSF =====
    ax = fig.add_subplot(gs[0, 1])
    ax.bar(resid, rmsf, color=C_BLUE, alpha=0.7, width=0.8, edgecolor="white", lw=0.2)
    pocket = [(256, 278, "\u03a9-loop", C_GREEN), (281, 305, "H3", C_ORANGE),
              (318, 336, "H4", C_RED), (340, 352, "H5", C_GREEN),
              (432, 448, "H11", C_ORANGE), (462, 476, "H12", C_RED)]
    for s, e, label, color in pocket:
        m = (resid >= s) & (resid <= e)
        if m.any():
            ax.bar(resid[m], rmsf[m], color=color, alpha=0.5, width=0.8)
            ax.annotate(label, xy=((s + e) / 2, rmsf[m].max() + 0.08), ha="center",
                        fontsize=7, fontweight="bold", color=color)
    ax.set_xlabel("Residue Number")
    ax.set_ylabel("RMSF (\u00c5)")
    ax.set_title("B. Per-Residue RMSF (Apo PPARG, 3.07 ns, PBC-corrected)",
                 fontweight="bold", loc="left")
    ax.set_ylim(0, max(3.2, rmsf.max() * 1.15))
    ax.grid(alpha=0.3, axis="y")

    # ===== Panel C: Rg =====
    ax = fig.add_subplot(gs[1, 0])
    ax.plot(rg_t, rg, color=C_BLUE, alpha=0.5, lw=0.6)
    w = max(10, len(rg) // 10)
    rga = np.convolve(rg, np.ones(w) / w, mode="valid")
    ax.plot(rg_t[w - 1:], rga, color=C_BLUE, lw=2.0, label=f"Running avg (w={w})")
    ax.axhline(rg_mean, color=C_RED, ls="--", lw=0.8, alpha=0.7)
    ax.text(rg_t[-1] * 0.98, rg_mean + 0.05,
            f"Mean: {rg_mean:.2f} \u00b1 {rg_std:.2f} \u00c5",
            fontsize=8, color=C_RED, fontweight="bold", ha="right")
    ax.set_xlabel("Time (ns)")
    ax.set_ylabel("Rg (\u00c5)")
    ax.set_title("C. Radius of Gyration (Apo PPARG, 3.07 ns NPT, PBC-corrected)",
                 fontweight="bold", loc="left")
    ax.legend(loc="upper right", fontsize=7.5, framealpha=0.8)
    ax.grid(alpha=0.3)
    ax.set_xlim(left=0)

    # ===== Panel D: BPA-protein minimum distance =====
    ax = fig.add_subplot(gs[1, 1])
    ax.plot(md_t, md_d, color=C_ORANGE, alpha=0.7, lw=1.0, marker="o", markersize=2)
    ax.axhline(np.mean(md_d), color=C_RED, ls="--", lw=0.8, alpha=0.6)
    ax.text(md_t[-1] * 0.95, np.mean(md_d) + 0.05,
            f"Mean: {np.mean(md_d):.2f} \u00c5",
            fontsize=7.5, color=C_RED, fontweight="bold", ha="right")
    ax.set_xlabel("Time (ns)")
    ax.set_ylabel("BPA Distance (\u00c5)")
    ax.set_title("D. BPA-Protein Minimum Distance (100 ps NVT)",
                 fontweight="bold", loc="left")
    ax.grid(alpha=0.3)
    ax.set_xlim(left=0)
    ax.text(0.5, -0.20, "No running average applied (20 frames, 100 ps trajectory)",
            ha="center", fontsize=7, color=C_GRAY, style="italic",
            transform=ax.transAxes)

    # NOTE: no in-figure "Figure 5. ..." title is drawn. The figure number and
    # caption belong in the manuscript text, not baked into the image.

    tmp = os.path.join(BASE, "_tmp_Figure_5_MD_Simulation.png")
    fig.savefig(tmp, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)

    img = Image.open(tmp).convert("RGB")
    for d in TARGET_DIRS:
        os.makedirs(d, exist_ok=True)
        img.save(os.path.join(d, "Figure_5_MD_Simulation.png"))
        img.save(os.path.join(d, "Figure_5_MD_Simulation.tiff"), compression="tiff_lzw")
        print("  wrote %s" % os.path.join(d, "Figure_5_MD_Simulation.png/.tiff"))
    os.remove(tmp)

    print("Figure 5: 4 panels (E removed), all titles left-aligned.")
    print("Values used: RMSD %.2f+/-%.2f Ang, Rg %.2f+/-%.2f Ang"
          % (rmsd_mean, rmsd_std, rg_mean, rg_std))


if __name__ == "__main__":
    main()
