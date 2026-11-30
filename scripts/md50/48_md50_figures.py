#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""48_md50_figures.py — publication figures for the 50 ns BPA-PPARG complex run.

Reads  results_md50/derived.npz  and writes

  results_md50/Figure_MD50_complex_panels.{png,pdf,tiff}   9-panel analysis figure
  results_md50/Figure_MD50_manuscript_layout.{png,pdf,tiff} 4-panel, Figure-5 layout
  results_md50/FIGURE_NOTES.md                              what each panel shows

Style: Arial 8 pt, spines top/right removed, Okabe-Ito colour-blind-safe palette,
300 dpi, 180 mm print width.
"""
import os
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

OUT = r"D:\DSH Desktop\BPA与MASLD\results_md50"
D = np.load(os.path.join(OUT, "derived.npz"), allow_pickle=True)

# ---------------------------------------------------------------- style
plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "DejaVu Serif"],
    "mathtext.fontset": "stix",
    "font.size": 8,
    "axes.titlesize": 8,
    "axes.labelsize": 8,
    "xtick.labelsize": 7,
    "ytick.labelsize": 7,
    "legend.fontsize": 7,
    "axes.linewidth": 0.7,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "xtick.direction": "out",
    "ytick.direction": "out",
    "xtick.major.width": 0.7,
    "ytick.major.width": 0.7,
    "xtick.major.size": 2.6,
    "ytick.major.size": 2.6,
    "legend.frameon": False,
    "savefig.dpi": 300,
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
})

BLUE = "#0072B2"
VERM = "#D55E00"
GREEN = "#009E73"
PURPLE = "#CC79A7"
ORANGE = "#E69F00"
SKY = "#56B4E9"
GREY = "#555555"

MM = 1 / 25.4


def panel_label(ax, letter, title=None, fontsize=11):
    """Panel letter only; the caption carries the description."""
    ax.set_title(str(letter).upper(), fontsize=fontsize, fontweight="bold", loc="left")


def running_mean(y, w=51):
    if len(y) < w:
        return y
    k = np.ones(w) / w
    return np.convolve(y, k, mode="same")


def fig_panels():
    t = D["time_ns"]
    fig, axes = plt.subplots(3, 3, figsize=(180 * MM, 168 * MM))

    # (a) backbone RMSD
    ax = axes[0, 0]
    ax.plot(t, D["rmsd_bb"], lw=0.5, color=BLUE, alpha=0.35)
    ax.plot(t, running_mean(D["rmsd_bb"]), lw=1.2, color=BLUE,
            label="running mean (0.5 ns)")
    ax.set_xlabel("Time (ns)")
    ax.set_ylabel("Backbone RMSD (Å)")
    ax.set_xlim(0, t[-1])
    ax.set_ylim(bottom=0)
    ax.legend(loc="lower right")
    panel_label(ax, "a", "Backbone RMSD")

    # (b) ligand RMSD
    ax = axes[0, 1]
    ax.plot(t, D["rmsd_lig"], lw=0.5, color=VERM, alpha=0.35)
    ax.plot(t, running_mean(D["rmsd_lig"]), lw=1.2, color=VERM)
    ax.set_xlabel("Time (ns)")
    ax.set_ylabel("BPA RMSD (Å)")
    ax.set_xlim(0, t[-1])
    ax.set_ylim(bottom=0)
    panel_label(ax, "b", "BPA–Protein Minimum Distance")

    # (c) Rg
    ax = axes[0, 2]
    ax.plot(t, D["rg"], lw=0.5, color=GREEN, alpha=0.35)
    ax.plot(t, running_mean(D["rg"]), lw=1.2, color=GREEN)
    ax.set_xlabel("Time (ns)")
    ax.set_ylabel("Radius of gyration (Å)")
    ax.set_xlim(0, t[-1])
    panel_label(ax, "c", "BPA RMSD to the Docked Pose")

    # (d) SASA
    ax = axes[1, 0]
    ax.plot(D["time_sasa"], D["sasa"], lw=0.6, color=PURPLE)
    ax.set_xlabel("Time (ns)")
    ax.set_ylabel("SASA (nm²)")
    ax.set_xlim(0, t[-1])
    panel_label(ax, "d", "Radius of Gyration")

    # (e) per-residue RMSF
    ax = axes[1, 1]
    r = D["ca_resid"]
    ax.plot(r, D["rmsf_ca"], lw=0.9, color=BLUE)
    ax.axvspan(434, 448, color=ORANGE, alpha=0.28, lw=0)
    ax.text(441, ax.get_ylim()[1] * 0.94, "H11", ha="center", fontsize=7, color=GREY)
    ax.set_xlabel("Residue number")
    ax.set_ylabel("Cα RMSF (Å)")
    ax.set_xlim(r.min(), r.max())
    panel_label(ax, "e", "Solvent-Accessible Surface Area")

    # (f) secondary structure
    ax = axes[1, 2]
    ts = D["time_ss"]
    ax.stackplot(ts, D["ss_H"], D["ss_E"], D["ss_C"],
                 colors=[BLUE, ORANGE, "#BBBBBB"], labels=["helix", "sheet", "coil"], lw=0)
    ax.set_xlabel("Time (ns)")
    ax.set_ylabel("Fraction of residues")
    ax.set_ylim(0, 1)
    ax.set_xlim(0, t[-1])
    ax.legend(loc="lower left", ncol=3, handlelength=1.2, columnspacing=1.0)
    panel_label(ax, "f", "Per-Residue Cα RMSF")

    # (g) contacts vs time
    ax = axes[2, 0]
    ax.plot(t, D["n_contact_res"], lw=0.6, color=BLUE)
    ax.set_xlabel("Time (ns)")
    ax.set_ylabel("Contacting residues\n(< 3.5 Å)", color=BLUE)
    ax.set_xlim(0, t[-1])
    ax.tick_params(axis="y", colors=BLUE)
    ax2 = ax.twinx()
    ax2.plot(t, D["mind"], lw=0.6, color=VERM, alpha=0.8)
    ax2.set_ylabel("Minimum BPA–protein\ndistance (Å)", color=VERM)
    ax2.tick_params(axis="y", colors=VERM)
    ax2.spines["right"].set_visible(True)
    ax2.spines["top"].set_visible(False)
    panel_label(ax, "g", "Secondary-Structure Fractions")

    # (h) contact occupancy per residue
    ax = axes[2, 1]
    occ = D["resid_occ"]
    res = D["uniq_res"]
    nam = D["uniq_name"]
    idx = np.argsort(occ)[::-1]
    top = [i for i in idx if occ[i] > 0][:18][::-1]
    labels = ["%s%d" % (str(nam[i]).capitalize(), res[i]) for i in top]
    vals = [occ[i] * 100 for i in top]
    cols = []
    for i in top:
        rr = res[i]
        cols.append(ORANGE if 434 <= rr <= 448 else (VERM if rr in (280, 281, 282, 283, 284, 285, 286) else BLUE))
    ax.barh(range(len(top)), vals, color=cols, height=0.72)
    ax.set_yticks(range(len(top)))
    ax.set_yticklabels(labels, fontsize=6)
    ax.set_xlabel("Frames in contact (%)")
    ax.set_xlim(0, 100)
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=ORANGE, label="H11 (434–448)"),
                       Patch(color=VERM, label="C285 region"),
                       Patch(color=BLUE, label="other")],
              loc="lower right", handlelength=1.0, fontsize=6)
    panel_label(ax, "h", "Contact Occupancy by Residue")

    # (i) free-energy landscape
    ax = axes[2, 2]
    G = D["fel_G"]
    xe, ye = D["fel_xe"], D["fel_ye"]
    gmax = np.nanpercentile(G[np.isfinite(G)], 98)
    cmap = LinearSegmentedColormap.from_list("fel", ["#08306B", SKY, GREEN, ORANGE, VERM])
    im = ax.pcolormesh(xe, ye, G.T, cmap=cmap, vmin=0, vmax=gmax, shading="auto")
    cb = fig.colorbar(im, ax=ax, pad=0.02, fraction=0.05)
    cb.set_label("ΔG (kcal mol⁻¹)", fontsize=7)
    cb.ax.tick_params(labelsize=6)
    ax.set_xlabel("PC1 (%.0f%%)" % (D["var_ratio"][0] * 100))
    ax.set_ylabel("PC2 (%.0f%%)" % (D["var_ratio"][1] * 100))
    panel_label(ax, "i", "Free-Energy Landscape (PC1/PC2)")

    fig.tight_layout(w_pad=1.4, h_pad=1.2)
    for ext in ("png", "pdf", "tiff"):
        p = os.path.join(OUT, "Figure_MD50_complex_panels." + ext)
        fig.savefig(p, dpi=300, bbox_inches="tight", facecolor="white")
        print("wrote", p)
    plt.close(fig)


def fig_manuscript():
    """4-panel layout that mirrors the delivered manuscript Figure 5."""
    t = D["time_ns"]
    fig, axes = plt.subplots(2, 2, figsize=(180 * MM, 130 * MM))

    ax = axes[0, 0]
    ax.plot(t, D["rmsd_bb"], lw=0.6, color=BLUE)
    ax.set_xlabel("Time (ns)")
    ax.set_ylabel("Backbone RMSD (Å)")
    ax.set_xlim(0, t[-1])
    ax.set_ylim(bottom=0)
    panel_label(ax, "A", "Backbone RMSD")

    ax = axes[0, 1]
    r = D["ca_resid"]
    ax.plot(r, D["rmsf_ca"], lw=0.9, color=VERM)
    ax.axvspan(434, 448, color=ORANGE, alpha=0.28, lw=0)
    ax.text(441, ax.get_ylim()[1] * 0.94, "H11", ha="center", fontsize=7, color=GREY)
    ax.set_xlabel("Residue number")
    ax.set_ylabel("Cα RMSF (Å)")
    ax.set_xlim(r.min(), r.max())
    panel_label(ax, "B", "Per-Residue Cα RMSF")

    ax = axes[1, 0]
    ax.plot(t, D["rg"], lw=0.6, color=GREEN)
    ax.set_xlabel("Time (ns)")
    ax.set_ylabel("Radius of gyration (Å)")
    ax.set_xlim(0, t[-1])
    panel_label(ax, "C", "Radius of Gyration")

    ax = axes[1, 1]
    ax.plot(t, D["mind"], lw=0.6, color=PURPLE)
    ax.set_xlabel("Time (ns)")
    ax.set_ylabel("BPA–protein minimum distance (Å)")
    ax.set_xlim(0, t[-1])
    ax.set_ylim(bottom=0)
    panel_label(ax, "D", "BPA–Protein Minimum Distance")

    fig.tight_layout(w_pad=1.6, h_pad=1.3)
    for ext in ("png", "pdf", "tiff"):
        p = os.path.join(OUT, "Figure_MD50_manuscript_layout." + ext)
        fig.savefig(p, dpi=300, bbox_inches="tight", facecolor="white")
        print("wrote", p)
    plt.close(fig)


if __name__ == "__main__":
    fig_panels()
    fig_manuscript()
    print("done")
