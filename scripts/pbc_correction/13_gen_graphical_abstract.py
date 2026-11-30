#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Regenerate the Graphical Abstract with corrected layout.

Fixes:
  1. BPA / PPARG boxes were touching (no arrow) -> separate them with a right-pointing arrow
  2. MASLD box was centred at y=0 -> half of it fell below the axes and was clipped
  3. Bottom caption at y=-0.15 was clipped
  4. "SAR: alkylated > halogenated" contradicted the corrected SAR finding (no reliable trend)
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["font.sans-serif"] = ["Arial", "DejaVu Sans"]
plt.rcParams["mathtext.fontset"] = "dejavusans"

BASE = r"D:\DSH Desktop\BPA与MASLD"
OUTDIRS = [
    os.path.join(BASE, "CBI_submission", "figures"),
    os.path.join(BASE, "TAP_submission", "figures"),
]

C_BPA = "#E74C3C"; C_PPARG = "#8E44AD"; C_PATH1 = "#2980B9"; C_PATH2 = "#E67E22"
C_GREEN = "#27AE60"; C_DARK = "#2C3E50"; C_GRAY = "#7F8C8D"

def draw_box(ax, x, y, w, h, text, color, text_color="white", fontsize=9, zorder=6):
    box = FancyBboxPatch((x - w/2, y - h/2), w, h, boxstyle="round,pad=0.08",
                         facecolor=color, edgecolor="#555", linewidth=1.2, zorder=zorder)
    ax.add_patch(box)
    ax.text(x, y, text, ha="center", va="center", fontsize=fontsize,
            color=text_color, fontweight="bold", zorder=zorder+1)

def draw_arrow(ax, x1, y1, x2, y2, color, lw=2.5, style="solid", zorder=5):
    ls = "--" if style == "dashed" else "-"
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="->", color=color, lw=lw, linestyle=ls,
                                connectionstyle="arc3,rad=0"), zorder=zorder)

def generate_graphical_abstract(outdir):
    fig, ax = plt.subplots(1, 1, figsize=(13.28, 5.31))
    ax.set_xlim(0, 13.28); ax.set_ylim(0, 5.31); ax.axis("off")

    ax.text(6.64, 5.02, "BPA-Induced MASLD: Dual-Pathway Mechanism",
            ha="center", fontsize=13, fontweight="bold", color=C_DARK)
    ax.text(6.64, 4.68, "Solid = verified;  Dashed = computationally inferred",
            ha="center", fontsize=7.5, color=C_GRAY, style="italic")

    # ---- Left panel: mechanism ----
    # BPA 与 PPARG 分离，中间留向右箭头
    draw_box(ax, 1.30, 3.95, 1.60, 0.60, "BPA", C_BPA, fontsize=10)
    draw_box(ax, 4.15, 3.95, 2.50, 0.60, "PPARG  dG=-6.04", C_PPARG, fontsize=9)
    ax.annotate("", xy=(2.75, 3.95), xytext=(2.20, 3.95),
                arrowprops=dict(arrowstyle="->", color=C_DARK, lw=2.5))

    # Pathway 1
    ax.add_patch(FancyBboxPatch((0.3, 1.30), 3.0, 1.95, boxstyle="round,pad=0.1",
                                facecolor="#FFF3E0", edgecolor=C_PATH1, linewidth=2, zorder=1))
    ax.text(1.8, 2.98, "Pathway 1: Lipogenesis", ha="center", fontsize=8.5, fontweight="bold", color=C_PATH1)
    ax.text(1.8, 2.55, "AMPK -> SREBF1", ha="center", fontsize=7.5, color=C_DARK, style="italic")
    ax.text(1.8, 2.13, "FASN, SCD\nACACA, GCK", ha="center", fontsize=7.5, color=C_DARK)
    ax.text(1.8, 1.53, "(Computationally Inferred)", ha="center", fontsize=6.5, color=C_GRAY, style="italic")

    # Pathway 2
    ax.add_patch(FancyBboxPatch((3.8, 1.30), 3.0, 1.95, boxstyle="round,pad=0.1",
                                facecolor="#FDEBD0", edgecolor=C_PATH2, linewidth=2, zorder=1))
    ax.text(5.3, 2.98, "Pathway 2: Inflammation", ha="center", fontsize=8.5, fontweight="bold", color=C_PATH2)
    ax.text(5.3, 2.55, "TNF, IL6, IL1B, CRP", ha="center", fontsize=7.5, color=C_DARK)
    ax.text(5.3, 2.13, "Hepatocyte Injury\nKupffer Cell Activation", ha="center", fontsize=7.5, color=C_DARK)
    ax.text(5.3, 1.53, "(Inferred from Enrichment)", ha="center", fontsize=6.5, color=C_GRAY, style="italic")

    # PPARG -> Pathway（虚线，向下）
    draw_arrow(ax, 2.30, 3.60, 1.90, 3.28, C_PATH1, lw=2.5, style="dashed")
    draw_arrow(ax, 4.90, 3.60, 5.30, 3.28, C_PATH2, lw=2.5, style="dashed")

    # MASLD（移高，完整显示）
    draw_box(ax, 3.55, 0.80, 2.20, 0.50, "MASLD", "#6C3483", fontsize=10)

    # Pathway -> MASLD（实线，向下汇聚）
    ax.annotate("", xy=(2.90, 1.07), xytext=(1.90, 1.28),
                arrowprops=dict(arrowstyle="->", color=C_GREEN, lw=2.5))
    ax.annotate("", xy=(4.20, 1.07), xytext=(5.20, 1.28),
                arrowprops=dict(arrowstyle="->", color=C_GREEN, lw=2.5))

    # ---- Right panel: findings ----
    findings = [
        (9.0, 3.8, 3.8, 0.7, "19 Shared Genes", "#2980B9",
         "CTD + STRING network", "Systematic functional curation"),
        (9.0, 2.8, 3.8, 0.7, "17 Hub Genes", "#27AE60",
         "PPI degree >= 10", "124 edges, density 0.81"),
        (9.0, 1.8, 3.8, 0.7, "dG = -6.04 kcal/mol", "#E74C3C",
         "BPA-PPARG Docking", "H11 sub-pocket, THR447/GLU448"),
        (9.0, 0.8, 3.8, 0.7, "3-Et-BPA (28 screened)", "#8E44AD",
         "Virtual Screening", "SAR: no reliable trend"),
    ]
    for x, y, w, h, title, color, line1, line2 in findings:
        ax.add_patch(FancyBboxPatch((x - w/2, y - h/2), w, h, boxstyle="round,pad=0.06",
                                    facecolor="white", edgecolor=color, linewidth=2, zorder=5))
        ax.text(x, y + 0.15, title, ha="center", fontsize=9, fontweight="bold", color=color, zorder=6)
        ax.text(x, y - 0.12, line1, ha="center", fontsize=7, color=C_DARK, zorder=6)
        ax.text(x, y - 0.30, line2, ha="center", fontsize=6.5, color=C_GRAY, style="italic", zorder=6)

    # 底部说明（移高，完整显示）
    ax.text(6.64, 0.20, "PPARG = Molecular Bridge Between Metabolic & Inflammatory Signaling",
            ha="center", fontsize=8, fontweight="bold", color=C_PPARG, style="italic")

    plt.tight_layout(pad=0.3)
    os.makedirs(outdir, exist_ok=True)
    png = os.path.join(outdir, "Graphical_Abstract.png")
    fig.savefig(png, dpi=300, facecolor="white")
    plt.close()

    from PIL import Image
    img = Image.open(png)
    img = img.resize((1328, 531), Image.LANCZOS)
    img.save(os.path.join(outdir, "Graphical_Abstract.tiff"), compression="tiff_lzw")
    img.save(png)
    print(f"Saved: {png} + .tiff (1328x531)")

for d in OUTDIRS:
    generate_graphical_abstract(d)
