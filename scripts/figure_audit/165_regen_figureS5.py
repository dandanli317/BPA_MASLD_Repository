#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""165_regen_figureS5.py -- Supplementary Figure S5 (apo control), rebuilt from its data.

Why this script exists: S5 used to be produced inside 69_panel_letter_with_title.py, which was
retired when the panel headings became letters only. The delivered S5 was therefore left as the
last file that the old script wrote, and it still carried headings above its panels.

This script draws the three panels directly from the deposited PBC-corrected series and follows
the Figure 4 convention: bold 11 pt letter at the top-left of each panel, nothing else above the
axes; run identity, the H11 shading and the statistics stay in the caption and in the in-panel
annotation for H11 only.

    results/md_simulation/pbc_corrected/rmsd_pbc_corrected.csv
    results/md_simulation/pbc_corrected/rg_pbc_corrected.csv
    results/md_simulation/pbc_corrected/rmsf_pbc_corrected.csv

Output: Figure_S5_MD_apo_control.{png,tiff,pdf} in both submission figure folders.
"""

import csv
import io
import os
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE = r"D:\DSH Desktop\BPA与MASLD"
DATA = os.path.join(BASE, "results", "md_simulation", "pbc_corrected")
OUTDIRS = [os.path.join(BASE, "CBI_submission", "figures"),
           os.path.join(BASE, "TAP_submission", "figures")]

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "DejaVu Serif"],
    "font.size": 8, "axes.labelsize": 8,
    "xtick.labelsize": 7, "ytick.labelsize": 7, "legend.fontsize": 6.5,
    "axes.linewidth": 0.7, "axes.spines.top": False, "axes.spines.right": False,
    "xtick.direction": "out", "ytick.direction": "out",
    "xtick.major.width": 0.7, "ytick.major.width": 0.7,
    "xtick.major.size": 2.6, "ytick.major.size": 2.6,
    "legend.frameon": False, "savefig.dpi": 600,
    "pdf.fonttype": 42, "ps.fonttype": 42,
})


def load(name):
    return list(csv.DictReader(open(os.path.join(DATA, name), encoding="utf-8-sig")))


rmsd = load("rmsd_pbc_corrected.csv")
rg = load("rg_pbc_corrected.csv")
rmsf = load("rmsf_pbc_corrected.csv")

tr = [float(r["Time_ns"]) for r in rmsd]
yr = [float(r["RMSD_Angstrom"]) for r in rmsd]
tg = [float(r["Time_ns"]) for r in rg]
yg = [float(r["Rg_Angstrom"]) for r in rg]
rr = [int(r["Residue"]) for r in rmsf]
yf = [float(r["RMSF_Angstrom"]) for r in rmsf]
print("apo series: RMSD %d frames, Rg %d frames, RMSF %d residues"
      % (len(tr), len(tg), len(rr)))

fig, ax = plt.subplots(1, 3, figsize=(180 / 25.4, 52 / 25.4))

a = ax[0]
a.plot(tr, yr, lw=0.7, color="#0072B2")
a.set(xlabel="Time (ns)", ylabel="Backbone RMSD (\u00c5)", xlim=(0, tr[-1]), ylim=(0, None))
a.set_title("A", fontsize=11, fontweight="bold", loc="left")

a = ax[1]
a.plot(rr, yf, lw=0.8, color="#D55E00")
a.axvspan(434, 448, color="#E69F00", alpha=0.25, lw=0)
a.text(441, max(yf) * 0.92, "H11", ha="center", fontsize=6, color="#555555")
a.set(xlabel="Residue number", ylabel="C\u03b1 RMSF (\u00c5)", xlim=(min(rr), max(rr)))
a.set_title("B", fontsize=11, fontweight="bold", loc="left")

a = ax[2]
a.plot(tg, yg, lw=0.7, color="#009E73")
a.set(xlabel="Time (ns)", ylabel="Radius of gyration (\u00c5)", xlim=(0, tg[-1]))
a.set_title("C", fontsize=11, fontweight="bold", loc="left")

fig.tight_layout(w_pad=1.4)

tmp_png = os.path.join(BASE, "_tmp_Figure_S5.png")
fig.savefig(tmp_png, dpi=600, bbox_inches="tight", facecolor="white")
for d in OUTDIRS:
    os.makedirs(d, exist_ok=True)
    fig.savefig(os.path.join(d, "Figure_S5_MD_apo_control.pdf"), bbox_inches="tight",
                facecolor="white")
plt.close(fig)

from PIL import Image
img = Image.open(tmp_png).convert("RGB")
for d in OUTDIRS:
    img.save(os.path.join(d, "Figure_S5_MD_apo_control.png"), dpi=(600, 600))
    img.save(os.path.join(d, "Figure_S5_MD_apo_control.tiff"), dpi=(600, 600),
             compression="tiff_lzw")
print("wrote Figure_S5_MD_apo_control .png/.tiff/.pdf to both editions (%d x %d px)"
      % img.size)
os.remove(tmp_png)
