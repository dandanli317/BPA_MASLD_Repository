#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""52_md50_interaction_figures.py — BPA-PPARG interaction figure.

Completes the requested panel set: protein-ligand hydrogen bonds and contacts.

  (a) number of BPA-protein hydrogen bonds (< 3.5 A, O/N ... O/N) vs time
  (b) number of protein residues within 3.5 A of BPA vs time
  (c) H-bond occupancy per residue, split into the docked H11 pose and the
      secondary site
  (d) contact occupancy along the sequence for the two states

Outputs results_md50/Figure_MD50_interactions.{png,pdf,tiff}
"""
import csv
import os
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

OUT = r"D:\DSH Desktop\BPA与MASLD\results_md50"
D = np.load(os.path.join(OUT, "derived.npz"), allow_pickle=True)
S = np.load(os.path.join(OUT, "site_timeline.npz"), allow_pickle=True)

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "DejaVu Serif"],
    "mathtext.fontset": "stix",
    "font.size": 8, "axes.labelsize": 8,
    "xtick.labelsize": 7, "ytick.labelsize": 7, "legend.fontsize": 6.5,
    "axes.linewidth": 0.7,
    "axes.spines.top": False, "axes.spines.right": False,
    "xtick.direction": "out", "ytick.direction": "out",
    "xtick.major.width": 0.7, "ytick.major.width": 0.7,
    "xtick.major.size": 2.6, "ytick.major.size": 2.6,
    "legend.frameon": False, "savefig.dpi": 300,
    "pdf.fonttype": 42, "ps.fonttype": 42,
})
BLUE, VERM, GREEN, PURPLE = "#0072B2", "#D55E00", "#009E73", "#CC79A7"
ORANGE, SKY, GREY = "#E69F00", "#56B4E9", "#555555"
MM = 1 / 25.4


def lab(ax, letter, title, fontsize=8.5):
    """Bold "A. Title" panel heading (house style of Figures 3/4/6)."""
    ax.set_title("%s. %s" % (str(letter).upper(), title), fontsize=fontsize,
                 fontweight="bold")


def shade_sites(ax, t, site):
    start = 0
    for i in range(1, len(site) + 1):
        if i == len(site) or site[i] != site[start]:
            s = str(site[start])
            if s == "site A":
                ax.axvspan(t[start], t[min(i, len(t) - 1)], color=ORANGE, alpha=0.16, lw=0)
            elif s == "site B":
                ax.axvspan(t[start], t[min(i, len(t) - 1)], color=SKY, alpha=0.16, lw=0)
            start = i


def main():
    t = D["time_ns"]
    site = S["site"]

    hb = np.asarray(D["hb_count"], float)
    contacts = np.asarray(D["n_contact_res"] if "n_contact_res" in D else
                          (D["res_min"] < 3.5).sum(axis=1), float)

    # per-residue H-bond occupancy table
    rows = []
    with open(os.path.join(OUT, "site_hbonds.csv"), encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            rows.append((int(r["protein_resid"]), r["protein_resname"],
                         float(r["occupancy_siteA"]), float(r["occupancy_siteB"]),
                         r.get("BPA_atom", "")))
    rows.sort(key=lambda x: -(x[2] + x[3]))
    top = rows[:14][::-1]

    fig, ax = plt.subplots(2, 2, figsize=(180 * MM, 138 * MM))

    a = ax[0, 0]
    shade_sites(a, t, site)
    a.plot(t, hb, lw=0.45, color=BLUE)
    a.set(xlabel="Time (ns)", ylabel="BPA–protein H-bonds", xlim=(0, t[-1]))
    a.set_ylim(bottom=0)
    a.legend(handles=[Patch(color=ORANGE, alpha=0.5, label="H11 pose"),
                      Patch(color=SKY, alpha=0.5, label="secondary site")],
             loc="upper left", handlelength=1.1)
    lab(a, "a", "Hydrogen Bonds")

    a = ax[0, 1]
    shade_sites(a, t, site)
    a.plot(t, contacts, lw=0.45, color=GREEN)
    a.set(xlabel="Time (ns)", ylabel="Contacting residues (< 3.5 Å)", xlim=(0, t[-1]))
    a.set_ylim(bottom=0)
    lab(a, "b", "Contacting Residues")

    a = ax[1, 0]
    y = np.arange(len(top))
    a.barh(y - 0.19, [r[2] * 100 for r in top], height=0.36, color=ORANGE,
           label="H11 pose (site A)")
    a.barh(y + 0.19, [r[3] * 100 for r in top], height=0.36, color=SKY,
           label="secondary site (B)")
    a.set_yticks(y)
    a.set_yticklabels(["%s%d %s" % (r[1].capitalize(), r[0], r[4]) for r in top],
                      fontsize=6)
    a.set(xlabel="H-bond occupancy (% of state frames)", xlim=(0, None))
    a.legend(loc="lower right", handlelength=1.0)
    lab(a, "c", "Hydrogen-Bond Occupancy")

    a = ax[1, 1]
    res = S["uniq_res"]
    a.plot(res, S["occA"] * 100, lw=0.8, color=ORANGE, label="site A (H11 pose)")
    a.plot(res, S["occB"] * 100, lw=0.8, color=SKY, label="site B")
    a.set(xlabel="Residue number", ylabel="Contact occupancy (%)",
          xlim=(res.min(), res.max()), ylim=(0, None))
    a.legend(loc="upper left", handlelength=1.1)
    for lo, hi, nm in ((281, 305, "H3"), (434, 448, "H11")):
        a.axvspan(lo, hi, color=GREY, alpha=0.12, lw=0)
        a.text((lo + hi) / 2, a.get_ylim()[1] * 0.55, nm, ha="center", fontsize=6,
               color=GREY, va="top")
    lab(a, "d", "Contact Occupancy by Residue")

    fig.tight_layout(w_pad=1.6, h_pad=1.3)
    for ext in ("png", "pdf", "tiff"):
        p = os.path.join(OUT, "Figure_MD50_interactions." + ext)
        fig.savefig(p, dpi=300, bbox_inches="tight", facecolor="white")
        print("wrote", p)
    plt.close(fig)


if __name__ == "__main__":
    main()
