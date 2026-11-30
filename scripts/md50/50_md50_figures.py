#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""50_md50_figures.py — publication figures for the 50 ns BPA-PPARG complex run.

Reads results_md50/{derived.npz, site_timeline.npz} and writes

  results_md50/Figure_MD50_complex_panels.{png,pdf,tiff}      9-panel analysis
  results_md50/Figure_MD50_manuscript_layout.{png,pdf,tiff}   4-panel (Figure-5 style)
  results_md50/FIGURE_NOTES.md                                panel-by-panel caption

Style: Arial 8 pt, top/right spines removed, Okabe-Ito palette, 300 dpi, 180 mm.
"""
import json
import os
import sys
import io

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Patch

OUT = r"D:\DSH Desktop\BPA与MASLD\results_md50"
D = np.load(os.path.join(OUT, "derived.npz"), allow_pickle=True)
S = np.load(os.path.join(OUT, "site_timeline.npz"), allow_pickle=True)

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "DejaVu Serif"],
    "mathtext.fontset": "stix",
    "font.size": 8, "axes.labelsize": 8, "axes.titlesize": 8,
    "xtick.labelsize": 7, "ytick.labelsize": 7, "legend.fontsize": 6.5,
    "axes.linewidth": 0.7,
    "axes.spines.top": False, "axes.spines.right": False,
    "xtick.direction": "out", "ytick.direction": "out",
    "xtick.major.width": 0.7, "ytick.major.width": 0.7,
    "xtick.major.size": 2.6, "ytick.major.size": 2.6,
    "legend.frameon": False, "savefig.dpi": 300,
    "pdf.fonttype": 42, "ps.fonttype": 42,
})

BLUE, VERM, GREEN = "#0072B2", "#D55E00", "#009E73"
PURPLE, ORANGE, SKY = "#CC79A7", "#E69F00", "#56B4E9"
GREY = "#555555"
MM = 1 / 25.4

H3, H5, H11, H12 = (281, 305), (340, 352), (434, 448), (462, 476)


def lab(ax, letter, title=None, fontsize=11):
    """Panel letter only; the caption carries the description."""
    ax.set_title(str(letter).upper(), fontsize=fontsize, fontweight="bold", loc="left")

def rmean(y, w=101):
    """centred moving average, edge-corrected (no zero-padding bias at the ends)"""
    if len(y) < w:
        return y
    k = np.ones(w)
    num = np.convolve(y, k, mode="same")
    den = np.convolve(np.ones_like(y), k, mode="same")
    return num / den


def shade_sites(ax, t, site):
    """light background bands: site A (orange), site B (blue), unbound (white)"""
    cols = {"site A": ORANGE, "site B": SKY, "unbound": None}
    start = 0
    for i in range(1, len(site) + 1):
        if i == len(site) or site[i] != site[start]:
            c = cols.get(str(site[start]))
            if c:
                ax.axvspan(t[start], t[min(i, len(t) - 1)], color=c, alpha=0.16, lw=0)
            start = i


def fig_panels():
    t = D["time_ns"]
    site = S["site"]
    fig, ax = plt.subplots(3, 3, figsize=(180 * MM, 172 * MM))

    # (a) backbone RMSD
    a = ax[0, 0]
    a.plot(t, D["rmsd_bb"], lw=0.5, color=BLUE, alpha=0.30)
    a.plot(t, rmean(D["rmsd_bb"]), lw=1.2, color=BLUE)
    a.set(xlabel="Time (ns)", ylabel="Backbone RMSD (Å)", xlim=(0, t[-1]), ylim=(0, None))
    a.text(0.97, 0.06, "2.26 ± 0.31 Å", transform=a.transAxes, ha="right",
           fontsize=6.5, color=GREY)
    lab(a, "a", "Backbone RMSD")

    # (b) ligand: min distance + site shading
    a = ax[0, 1]
    shade_sites(a, t, site)
    a.plot(t, D["mind"], lw=0.5, color=VERM)
    a.set(xlabel="Time (ns)", ylabel="BPA–protein min. distance (Å)",
          xlim=(0, t[-1]), ylim=(0, 33))
    a.legend(handles=[Patch(color=ORANGE, alpha=0.5, label="H11 pose (site A)"),
                      Patch(color=SKY, alpha=0.5, label="secondary site (B)")],
             loc="upper left", handlelength=1.1)
    lab(a, "b", "BPA–Protein Minimum Distance")

    # (c) ligand RMSD to the docked pose
    a = ax[0, 2]
    a.plot(t, D["rmsd_lig"], lw=0.5, color=PURPLE)
    a.set(xlabel="Time (ns)", ylabel="BPA RMSD to docked pose (Å)",
          xlim=(0, t[-1]), ylim=(0, None))
    lab(a, "c", "BPA RMSD to the Docked Pose")

    # (d) Rg
    a = ax[1, 0]
    a.plot(t, D["rg"], lw=0.5, color=GREEN, alpha=0.35)
    a.plot(t, rmean(D["rg"]), lw=1.2, color=GREEN)
    a.set(xlabel="Time (ns)", ylabel="Radius of gyration (Å)", xlim=(0, t[-1]))
    a.text(0.97, 0.06, "19.28 ± 0.15 Å", transform=a.transAxes, ha="right",
           fontsize=6.5, color=GREY)
    lab(a, "d", "Radius of Gyration")

    # (e) SASA
    a = ax[1, 1]
    a.plot(D["time_sasa"], D["sasa"], lw=0.6, color=SKY)
    a.set(xlabel="Time (ns)", ylabel="SASA (nm²)", xlim=(0, t[-1]))
    lab(a, "e", "Solvent-Accessible Surface Area")

    # (f) C-alpha RMSF with helix marks
    a = ax[1, 2]
    r = D["ca_resid"]
    a.plot(r, D["rmsf_ca"], lw=0.9, color=BLUE)
    for (lo, hi), c, nm in ((H3, SKY, "H3"), (H5, GREEN, "H5"),
                            (H11, ORANGE, "H11"), (H12, PURPLE, "H12")):
        a.axvspan(lo, hi, color=c, alpha=0.22, lw=0)
    ymax = a.get_ylim()[1]
    for (lo, hi), nm, fy in ((H3, "H3", 0.98), (H5, "H5", 0.89),
                             (H11, "H11", 0.98), (H12, "H12", 0.89)):
        a.text((lo + hi) / 2, ymax * fy, nm, ha="center", fontsize=6, color=GREY)
    a.set(xlabel="Residue number", ylabel="Cα RMSF (Å)", xlim=(r.min(), r.max()))
    lab(a, "f", "Per-Residue Cα RMSF")

    # (g) secondary structure
    a = ax[2, 0]
    a.stackplot(D["time_ss"], D["ss_H"], D["ss_E"], D["ss_C"],
                colors=[BLUE, ORANGE, "#BBBBBB"], labels=["helix", "sheet", "coil"], lw=0)
    a.set(xlabel="Time (ns)", ylabel="Fraction of residues", ylim=(0, 1), xlim=(0, t[-1]))
    a.legend(loc="lower left", ncol=3, handlelength=1.0, columnspacing=0.9)
    lab(a, "g", "Secondary-Structure Fractions")

    # (h) contact occupancy: docked pose (site A) vs secondary site (B)
    a = ax[2, 1]
    occA, occB = S["occA"], S["occB"]
    res, nam = S["uniq_res"], S["uniq_name"]
    key = np.maximum(occA, occB)
    idx = [i for i in np.argsort(-key) if key[i] >= 0.15][:14][::-1]
    y = np.arange(len(idx))
    a.barh(y - 0.19, occA[idx] * 100, height=0.36, color=ORANGE, label="site A (H11 pose)")
    a.barh(y + 0.19, occB[idx] * 100, height=0.36, color=SKY, label="site B")
    a.set_yticks(y)
    a.set_yticklabels(["%s%d" % (str(nam[i]).capitalize(), res[i]) for i in idx], fontsize=6)
    a.set(xlabel="Frames in contact (%)", xlim=(0, 100))
    a.legend(loc="lower right", handlelength=1.0)
    lab(a, "h", "Contact Occupancy by Residue")

    # (i) free-energy landscape
    a = ax[2, 2]
    G = D["fel_G"]
    gmax = np.nanpercentile(G[np.isfinite(G)], 98)
    cmap = LinearSegmentedColormap.from_list("fel", ["#08306B", SKY, GREEN, ORANGE, VERM])
    im = a.pcolormesh(D["fel_xe"], D["fel_ye"], G.T, cmap=cmap, vmin=0, vmax=gmax,
                      shading="auto")
    cb = fig.colorbar(im, ax=a, pad=0.02, fraction=0.05)
    cb.set_label(r"$\Delta G$ (kcal mol$^{-1}$)", fontsize=6.5)
    cb.ax.tick_params(labelsize=6)
    a.set(xlabel="PC1 (%.0f%%)" % (D["var_ratio"][0] * 100),
          ylabel="PC2 (%.0f%%)" % (D["var_ratio"][1] * 100))
    lab(a, "i", "Free-Energy Landscape (PC1/PC2)")

    fig.tight_layout(w_pad=1.3, h_pad=1.1)
    for ext in ("png", "pdf", "tiff"):
        p = os.path.join(OUT, "Figure_MD50_complex_panels." + ext)
        fig.savefig(p, dpi=600, bbox_inches="tight", facecolor="white")
        print("wrote", p)
    plt.close(fig)


def fig_manuscript():
    t = D["time_ns"]
    fig, ax = plt.subplots(2, 2, figsize=(180 * MM, 132 * MM))

    a = ax[0, 0]
    a.plot(t, D["rmsd_bb"], lw=0.6, color=BLUE)
    a.set(xlabel="Time (ns)", ylabel="Backbone RMSD (Å)", xlim=(0, t[-1]), ylim=(0, None))
    lab(a, "A", "Backbone RMSD")

    a = ax[0, 1]
    r = D["ca_resid"]
    a.plot(r, D["rmsf_ca"], lw=0.9, color=VERM)
    for (lo, hi), c, nm in ((H3, SKY, "H3"), (H5, GREEN, "H5"),
                            (H11, ORANGE, "H11"), (H12, PURPLE, "H12")):
        a.axvspan(lo, hi, color=c, alpha=0.22, lw=0)
    ymax = a.get_ylim()[1]
    for (lo, hi), nm, fy in ((H3, "H3", 0.98), (H5, "H5", 0.89),
                             (H11, "H11", 0.98), (H12, "H12", 0.89)):
        a.text((lo + hi) / 2, ymax * fy, nm, ha="center", fontsize=6, color=GREY)
    a.set(xlabel="Residue number", ylabel="Cα RMSF (Å)", xlim=(r.min(), r.max()))
    lab(a, "B", "Per-Residue Cα RMSF")

    a = ax[1, 0]
    a.plot(t, D["rg"], lw=0.6, color=GREEN)
    a.set(xlabel="Time (ns)", ylabel="Radius of gyration (Å)", xlim=(0, t[-1]))
    lab(a, "C", "Radius of Gyration")

    a = ax[1, 1]
    shade_sites(a, t, S["site"])
    a.plot(t, D["mind"], lw=0.6, color=VERM)
    a.set(xlabel="Time (ns)", ylabel="BPA–protein minimum distance (Å)",
          xlim=(0, t[-1]), ylim=(0, None))
    lab(a, "D", "BPA–Protein Minimum Distance")

    fig.tight_layout(w_pad=1.5, h_pad=1.2)
    for ext in ("png", "pdf", "tiff"):
        p = os.path.join(OUT, "Figure_MD50_manuscript_layout." + ext)
        fig.savefig(p, dpi=600, bbox_inches="tight", facecolor="white")
        print("wrote", p)
    plt.close(fig)


NOTES = """# 50 ns BPA-PPARG complex — figure notes

Data: `BPA-md-50ns/` (md.gro + md.xtc + md.edr + md.tpr + complex.top).
5001 frames x 10 ps = 50.0 ns; 42 902 atoms = protein (271 residues, 207-477)
+ BPA (33 atoms) + 44 Na+ + 39 Cl- + 12 788 waters.
Periodic images removed with `Trajectory.image_molecules()` **before**
superposition (without it the backbone RMSD is 32.6 Å — the protein is split
across the boundary).

Figure_MD50_complex_panels (9 panels)
  A. Backbone RMSD against the first frame: 2.26 ± 0.31 Å, plateau after ~3 ns,
      five consecutive 10 ns blocks 2.12 / 2.59 / 2.29 / 2.13 / 2.19 Å.
  B. Minimum BPA-protein heavy-atom distance. Background shading marks the
      ligand state: orange = the docked H11 pose (site A), blue = the secondary
      association site (site B), white = no contact.
  C. BPA RMSD to the docked pose after protein superposition.
  D. Radius of gyration: 19.28 ± 0.15 Å.
  E. Solvent-accessible surface area: 144.2 ± 2.8 nm².
  F. Per-residue C-alpha RMSF. Helices H3 (281-305), H5 (340-352), H11 (434-448)
      and H12 (462-476) are shaded. H11 mean 0.86 Å, H3 0.82 Å, H5 0.82 Å,
      H12 1.60 Å: the ligand-binding pocket is rigid.
  G. DSSP secondary-structure fractions (helix 59.5 %, sheet 4.6 %, coil 35.5 %),
      stable throughout.
  H. Per-residue contact occupancy, split between the docked pose (site A) and
      the secondary site (site B).
  I. Free-energy landscape on PC1/PC2 (37.1 % / 8.3 % of the variance).

Figure_MD50_manuscript_layout (4 panels) mirrors the layout of the manuscript's
current Figure 5 (A backbone RMSD, B C-alpha RMSF, C Rg, D ligand-protein minimum
distance) and can replace it directly.

Key result: the protein is stable, but the docked H11 pose is **not** maintained.
Site occupancy over 50 ns: H11 pose 8.6 % (0-4.1 ns only), secondary site 66.6 %,
no contact 24.7 %.
"""
with open(os.path.join(OUT, "FIGURE_NOTES.md"), "w", encoding="utf-8", newline="\n") as f:
    f.write(NOTES)


if __name__ == "__main__":
    fig_panels()
    fig_manuscript()
    print("FIGURE_NOTES.md written")
