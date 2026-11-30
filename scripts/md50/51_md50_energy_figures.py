#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""51_md50_energy_figures.py — thermostat / barostat / energy stability from md.edr.

md.edr contains 25 001 frames (every 2 ps) over 0-50 000 ps and 49 terms including
Potential, Kinetic En., Total Energy, Conserved En., Temperature, T-Protein,
Pressure, Pres-XX/YY/ZZ, Volume, Density and Box-X/Y/Z.

Outputs
  results_md50/Figure_MD50_energy_stability.{png,pdf,tiff}   6 panels
  results_md50/edr_summary.csv, edr_summary.json
"""
import json
import os
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

import numpy as np
import pandas as pd
import panedr
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

EDR = r"D:\DSH Desktop\BPA与MASLD\BPA-md-50ns\md.edr"
OUT = r"D:\DSH Desktop\BPA与MASLD\results_md50"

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
BLUE, VERM, GREEN, PURPLE, ORANGE, SKY = ("#0072B2", "#D55E00", "#009E73",
                                          "#CC79A7", "#E69F00", "#56B4E9")
GREY = "#555555"
MM = 1 / 25.4


def lab(ax, letter, title, fontsize=8.5):
    """Bold "A. Title" panel heading (house style of Figures 3/4/6)."""
    ax.set_title("%s. %s" % (str(letter).upper(), title), fontsize=fontsize,
                 fontweight="bold")


def stat(x):
    x = np.asarray(x, float)
    return dict(mean=round(float(x.mean()), 3), sd=round(float(x.std()), 3),
                min=round(float(x.min()), 3), max=round(float(x.max()), 3))


def main():
    print("reading", EDR)
    df = panedr.edr_to_df(EDR)
    df = df.reset_index() if "Time" not in df.columns else df
    if df.index.name is not None or "Time" not in df.columns:
        df["Time"] = df.index
    t = df["Time"].to_numpy(float) / 1000.0          # ns
    print("frames %d, 0-%.1f ns" % (len(df), t[-1]))

    # drop the first 1 ns (relaxation) for the statistics
    keep = t >= 1.0
    S = {}
    for col in ("Potential", "Kinetic En.", "Total Energy", "Conserved En.",
                "Temperature", "T-Protein", "Pressure", "Density",
                "Volume", "Constr. rmsd"):
        if col in df.columns:
            S[col] = stat(df[col].to_numpy(float)[keep])

    fig, ax = plt.subplots(3, 2, figsize=(180 * MM, 165 * MM))

    def panel(a, col, ylab, colour, letter, title, conv=1.0, ref=None, band=False):
        y = df[col].to_numpy(float) * conv
        a.plot(t, y, lw=0.45, color=colour, alpha=0.55)
        w = 101
        num = np.convolve(y, np.ones(w), mode="same")
        den = np.convolve(np.ones_like(y), np.ones(w), mode="same")
        a.plot(t, num / den, lw=1.2, color=colour)
        a.set(xlabel="Time (ns)", ylabel=ylab, xlim=(0, t[-1]))
        if ref is not None:
            a.axhline(ref, color=GREY, lw=0.6, ls="--")
        st = stat(y[keep])
        a.text(0.98, 0.96, "%.3g ± %.3g" % (st["mean"], st["sd"]),
               transform=a.transAxes, ha="right", va="top", fontsize=6.5, color=GREY)
        lab(a, letter, title)
        return st

    panel(ax[0, 0], "Potential", r"Potential energy (kJ mol$^{-1}$)", BLUE, "a",
          "Potential Energy")
    panel(ax[0, 1], "Temperature", "Temperature (K)", VERM, "b",
          "Temperature", ref=300.0)
    panel(ax[1, 0], "Pressure", "Pressure (bar)", GREEN, "c", "Pressure")
    ax[1, 0].set_ylim(-1500, 2000)
    panel(ax[1, 1], "Density", r"Density (kg m$^{-3}$)", PURPLE, "d", "Density")
    panel(ax[2, 0], "Volume", r"Box volume (nm$^{3}$)", ORANGE, "e", "Box Volume")
    # (f) box lengths: the standard NPT-equilibration diagnostic.
    # "Conserved En." is deliberately NOT plotted: under NPT with the
    # Parrinello-Rahman barostat it is not a conserved quantity (it drifts as the
    # barostat exchanges energy with the box degrees of freedom), so plotting it
    # would look like an integration error when it is not one.
    for col, colour, nm in (("Box-X", BLUE, "a"), ("Box-Y", GREEN, "b"),
                            ("Box-Z", ORANGE, "c")):
        if col in df.columns:
            ax[2, 1].plot(t, df[col].to_numpy(float), lw=0.45, color=colour,
                          alpha=0.65, label=nm)
    ax[2, 1].set(xlabel="Time (ns)", ylabel="Box length (nm)", xlim=(0, t[-1]))
    ax[2, 1].legend(loc="upper right", ncol=3, handlelength=1.0, columnspacing=0.9)
    lab(ax[2, 1], "f", "Box Lengths")

    # overlay protein temperature in (b)
    if "T-Protein" in df.columns:
        ax[0, 1].plot(t, df["T-Protein"].to_numpy(float), lw=0.4, color=SKY,
                      alpha=0.6, label="protein")
        ax[0, 1].legend(loc="lower left", handlelength=1.1)

    fig.tight_layout(w_pad=1.5, h_pad=1.2)
    for ext in ("png", "pdf", "tiff"):
        p = os.path.join(OUT, "Figure_MD50_energy_stability." + ext)
        fig.savefig(p, dpi=300, bbox_inches="tight", facecolor="white")
        print("wrote", p)
    plt.close(fig)

    rows = [("Potential", "kJ mol^-1"), ("Kinetic En.", "kJ mol^-1"),
            ("Total Energy", "kJ mol^-1"), ("Conserved En.", "kJ mol^-1"),
            ("Temperature", "K"), ("T-Protein", "K"), ("Pressure", "bar"),
            ("Density", "kg m^-3"), ("Volume", "nm^3"), ("Constr. rmsd", "nm")]
    with open(os.path.join(OUT, "edr_summary.csv"), "w", encoding="utf-8-sig",
              newline="") as f:
        f.write("quantity,mean,sd,min,max,unit\n")
        for col, unit in rows:
            if col in S:
                s = S[col]
                f.write("%s,%s,%s,%s,%s,%s\n" % (col, s["mean"], s["sd"],
                                                 s["min"], s["max"], unit))
    with open(os.path.join(OUT, "edr_summary.json"), "w", encoding="utf-8") as f:
        json.dump({"frames": int(len(df)),
                   "time_range_ns": [round(float(t[0]), 2), round(float(t[-1]), 2)],
                   "statistics_from_1ns": S,
                   "energy_terms_available": [c for c in df.columns if c != "Time"]},
                  f, indent=2, ensure_ascii=False)
    print()
    print(json.dumps(S, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
