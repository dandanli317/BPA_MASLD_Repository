#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Regenerate Figure 6 (Transcriptomic) with corrected layout matching the manuscript legend.

Fixes vs the old figure:
  * Panel A = GSE135251 (primary cohort, n=216); Panel B = GSE130970 (secondary, n=78)
    (the old figure had them reversed AND mislabelled GSE130970 as "Primary")
  * significance markers taken directly from the DE result files (old figure showed 11 for
    GSE130970; the data support 7)
  * added Panel D (NAS-stratified TNF / IL1B / CRP in GSE130970), which the legend describes
"""
import os
import csv
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec

BASE = r"D:\DSH Desktop\BPA与MASLD"
TR = os.path.join(BASE, "results", "transcriptomic")

def load_de(fn):
    rows = {}
    with open(os.path.join(TR, fn), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            rows[r["Gene"]] = dict(fc=float(r["Log2FC"]), p=float(r["P_value"]),
                                   sig=(r["Significant"] == "Yes"))
    return rows

def load_nas():
    rows = {}
    with open(os.path.join(TR, "GSE130970_NAS_stratified.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            rows[r["Gene"]] = dict(
                ctrl=float(r["Ctrl_Mean"]),
                nas12=float(r["NAS=1-2_Mean"]), nas34=float(r["NAS=3-4_Mean"]), nas56=float(r["NAS=5-6_Mean"]),
                pk=float(r["P_Kruskal"]), sigk=(r["Sig_Kruskal"] == "Yes"))
    return rows

de135 = load_de("GSE135251_differential_expression.csv")
de130 = load_de("GSE130970_differential_expression.csv")
nas = load_nas()

GENES = list(de135.keys())
C_SIG = "#C0392B"; C_NS = "#B0B0B0"

fig = plt.figure(figsize=(15, 11))
gs = GridSpec(2, 2, figure=fig, hspace=0.28, wspace=0.30, height_ratios=[1.15, 1.0])

def bar_panel(ax, de, title, subtitle):
    genes = sorted(de, key=lambda g: de[g]["fc"])
    vals = [de[g]["fc"] for g in genes]
    cols = [C_SIG if de[g]["sig"] else C_NS for g in genes]
    y = np.arange(len(genes))
    ax.barh(y, vals, color=cols, edgecolor="white", height=0.72)
    ax.set_yticks(y); ax.set_yticklabels(genes, fontsize=8)
    ax.axvline(0, color="k", lw=0.6)
    for i, g in enumerate(genes):
        if de[g]["sig"]:
            ax.text(vals[i] + (0.08 if vals[i] >= 0 else -0.08), i, "*", va="center",
                    ha="left" if vals[i] >= 0 else "right", fontsize=13, color=C_SIG, fontweight="bold")
    n_sig = sum(1 for g in de if de[g]["sig"])
    ax.set_title(f"{title}\n{subtitle}  ({n_sig} significant)", fontsize=10, fontweight="bold")
    ax.set_xlabel("log2 Fold Change (NAFLD vs Control)", fontsize=9)
    ax.grid(alpha=0.25, axis="x")

# A: GSE135251 (primary)
bar_panel(fig.add_subplot(gs[0, 0]), de135,
          "A. GSE135251 (Govaere et al. 2020) — Primary",
          "10 Control vs 206 NAFLD (n = 216)")
# B: GSE130970 (secondary)
bar_panel(fig.add_subplot(gs[0, 1]), de130,
          "B. GSE130970 (Hoang et al. 2019) — Secondary",
          "4 Control vs 74 NAFLD (n = 78; p-values suggestive)")

# C: cross-dataset heatmap
axC = fig.add_subplot(gs[1, 0])
genes_c = sorted(GENES, key=lambda g: -(de135[g]["fc"]))
mat = np.array([[de135[g]["fc"] for g in genes_c], [de130[g]["fc"] for g in genes_c]])
vmax = max(2.0, np.abs(mat).max())
im = axC.imshow(mat, aspect="auto", cmap="RdBu_r", vmin=-vmax, vmax=vmax)
axC.set_yticks([0, 1]); axC.set_yticklabels(["GSE135251\n(Primary)", "GSE130970\n(Secondary)"], fontsize=8)
axC.set_xticks(range(len(genes_c))); axC.set_xticklabels(genes_c, rotation=90, fontsize=7)
for i in range(2):
    for j, g in enumerate(genes_c):
        axC.text(j, i, f"{mat[i, j]:+.2f}", ha="center", va="center", fontsize=6,
                 color="white" if abs(mat[i, j]) > vmax*0.55 else "black")
axC.set_title("C. Cross-Dataset Concordance (log2FC)", fontsize=10, fontweight="bold")
fig.colorbar(im, ax=axC, fraction=0.046, pad=0.04, label="log2FC")

# D: NAS-stratified (TNF, IL1B, CRP) — 以相对 Ctrl 的 log2 倍数变化呈现，避免 CRP 量级压制 TNF/IL1B
axD = fig.add_subplot(gs[1, 1])
groups = ["Ctrl", "NAS 1-2", "NAS 3-4", "NAS 5-6"]
keys = ["ctrl", "nas12", "nas34", "nas56"]
colors = {"TNF": "#C0392B", "IL1B": "#E67E22", "CRP": "#2980B9"}
for g in ["TNF", "IL1B", "CRP"]:
    base = nas[g]["ctrl"]
    vals = [np.log2(nas[g][k] / base) for k in keys]
    pk = nas[g]["pk"]
    mark = "*" if nas[g]["sigk"] else "ns"
    axD.plot(range(4), vals, marker="o", lw=2, color=colors[g],
             label=f"{g} (Kruskal p = {pk:.3g}, {mark})")
axD.axhline(0, color="k", lw=0.6, ls=":")
axD.set_xticks(range(4)); axD.set_xticklabels(groups, fontsize=8)
axD.set_ylabel("log2 fold change vs Control", fontsize=9)
axD.set_title("D. NAS-Stratified Inflammatory Mediators (GSE130970)", fontsize=10, fontweight="bold")
axD.legend(fontsize=7.5, loc="upper left"); axD.grid(alpha=0.25)

# NOTE: the in-figure "Figure 6. ..." title is no longer drawn anywhere in this
# project -- the figure number and caption belong in the manuscript text.
fig.savefig(os.path.join(BASE, "_tmp_fig6.png"), dpi=200, bbox_inches="tight", facecolor="white")
plt.close()

from PIL import Image
# SUPERSEDED -- do not point this at the submission folders. This produced the
# original 4-panel Figure 6; the delivered figure is now the 3-panel version from
# 07_move_fig6_panelD_to_supplementary.py. Output is redirected so that running
# this file cannot silently overwrite the delivered Figure 6.
for d in [os.path.join(BASE, "_deprecated_figure6_output")]:
    img = Image.open(os.path.join(BASE, "_tmp_fig6.png")).convert("RGB")
    img.save(os.path.join(d, "Figure_6_Transcriptomic.png"))
    img.save(os.path.join(d, "Figure_6_Transcriptomic.tiff"), compression="tiff_lzw")
    print(f"Updated: {d}\\Figure_6_Transcriptomic.png/.tiff")
os.remove(os.path.join(BASE, "_tmp_fig6.png"))
print(f"GSE135251 significant: {sum(1 for g in de135 if de135[g]['sig'])}")
print(f"GSE130970 significant: {sum(1 for g in de130 if de130[g]['sig'])}")

# NOTE (superseded): this generated the original 4-panel Figure 6, including panel D.
# Panel D has since been relocated to Supplementary Figure S2 -- see
# 07_move_fig6_panelD_to_supplementary.py, which regenerates Figure 6 with three
# panels and rebuilds Figure S2 from the committed NAS-stratified CSV.
