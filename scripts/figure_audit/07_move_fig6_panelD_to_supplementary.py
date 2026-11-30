#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Move Figure 6 panel D out of the main figure and into the Supplementary.

What this script does
---------------------
1.  Regenerates the main Figure 6 with THREE panels (A, B, C) instead of four:
      A - GSE135251 differential expression (primary cohort)
      B - GSE130970 differential expression (secondary cohort)
      C - cross-dataset log2FC heatmap, now given the full width of the figure
    Panel D (NAS-stratified inflammatory mediators) is removed from the main
    figure, because it rests on GSE130970, the 4-vs-74 cohort whose limited
    power the manuscript already concedes.  Keeping it in the main figure made
    the weakest evidence carry a primary burden of proof.

2.  Rebuilds Supplementary Figure S2 from the committed CSV file, so the moved
    content lands in a fully traceable home, and so every panel of S2 can be
    checked against a data file that ships with the submission:
      A - TNF / IL1B / CRP across NAS strata, log2 fold change vs. control
          (this is the relocated Figure 6 panel D)
      B - lipogenic module (FASN, SCD, ACACA, SREBF1) across NAS strata
      C - NAS-stratified log2FC heatmap of all 19 curated genes

    The previous S2 was uncited in the manuscript and carried the same stale
    claim that was corrected in the main text ("Kruskal-Wallis test p < 0.02 for
    severity-dependent induction", which is false for CRP: p = 0.4313).
    Rebuilding it removes that claim and the untraceable values.

    The old S2 also carried a fourth panel, "Key Genes: Fibrosis Progression".
    It is dropped here for three reasons: (i) fibrosis staging is never
    discussed anywhere in the manuscript, so it was an undiscussed panel;
    (ii) it draws on GSE130970_fibrosis_stratified.csv, which reports a
    different control mean for the same four control samples than the NAS file
    does (CRP: 7611.2 vs. 1440.36), so two incompatible normalisations would
    have sat side by side in one figure; and (iii) it is unrelated to the
    dual-pathway hypothesis. Restore it only after reconciling that file.

Inputs (all committed)
----------------------
    results/transcriptomic/GSE135251_differential_expression.csv
    results/transcriptomic/GSE130970_differential_expression.csv
    results/transcriptomic/GSE130970_NAS_stratified.csv
"""

import csv
import os

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
import numpy as np
from PIL import Image

BASE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                    "..", "..", ".."))
TR = os.path.join(BASE, 'results', 'transcriptomic')
TARGET_DIRS = [
    os.path.join(BASE, 'CBI_submission', 'figures'),
    os.path.join(BASE, 'TAP_submission', 'figures'),
]

plt.rcParams['font.family'] = 'serif'
plt.rcParams['font.serif'] = ['Times New Roman', 'DejaVu Serif']
plt.rcParams['mathtext.fontset'] = 'stix'

C_SIG = '#C0392B'
C_NS = '#B0B0B0'
C_TNF = '#C0392B'
C_IL1B = '#E67E22'
C_CRP = '#2980B9'

ALL_GENES = ['FASN', 'SCD', 'GCK', 'ADIPOQ', 'SREBF1', 'AKT1', 'CASP3', 'TP53',
             'PPARA', 'TNF', 'SOD2', 'ACACA', 'LDLR', 'PPARG', 'BCL2', 'NFE2L2',
             'IL1B', 'CRP', 'IL6']


def load_de(fn):
    rows = {}
    with open(os.path.join(TR, fn), encoding='utf-8') as fh:
        for r in csv.DictReader(fh):
            # genes that the deposited matrix cannot quantify are reported as n.d. and are
            # not plotted; they are listed in the caption and in the supplementary table
            try:
                fc = float(r['Log2FC'])
            except (TypeError, ValueError):
                continue
            rows[r['Gene']] = dict(fc=fc, p=float(r['P_value']),
                                   sig=(r['Significant'] == 'Yes'))
    return rows


def load_stratified(fn, mean_cols, fc_cols):
    rows = {}
    with open(os.path.join(TR, fn), encoding='utf-8') as fh:
        for r in csv.DictReader(fh):
            rows[r['Gene']] = dict(
                ctrl=float(r['Ctrl_Mean']),
                means=[float(r[c]) for c in mean_cols],
                fcs=[float(r[c]) for c in fc_cols],
                pk=float(r['P_Kruskal']),
            )
    return rows


def save(fig, stem):
    tmp = os.path.join(BASE, '_tmp_%s.png' % stem)
    fig.savefig(tmp, dpi=600, bbox_inches='tight', facecolor='white')
    for _d in TARGET_DIRS:
        os.makedirs(_d, exist_ok=True)
        fig.savefig(os.path.join(_d, stem + '.pdf'), facecolor='white',
                    bbox_inches='tight')
    plt.close(fig)
    img = Image.open(tmp).convert('RGB')
    for d in TARGET_DIRS:
        os.makedirs(d, exist_ok=True)
        img.save(os.path.join(d, stem + '.png'))
        img.save(os.path.join(d, stem + '.tiff'), compression='tiff_lzw')
        fig.savefig(os.path.join(d, stem + '.pdf'), facecolor='white',
                    bbox_inches='tight')
        fig.savefig(os.path.join(d, stem + '.pdf'), facecolor='white',
                    bbox_inches='tight')
        fig.savefig(os.path.join(d, stem + '.pdf'), facecolor='white',
                    bbox_inches='tight')
        fig.savefig(os.path.join(d, stem + '.pdf'), facecolor='white',
                    bbox_inches='tight')
        fig.savefig(os.path.join(d, stem + '.pdf'), facecolor='white',
                    bbox_inches='tight')
        fig.savefig(os.path.join(d, stem + '.pdf'), facecolor='white',
                    bbox_inches='tight')
        fig.savefig(os.path.join(d, stem + '.pdf'), facecolor='white',
                    bbox_inches='tight')
        fig.savefig(os.path.join(d, stem + '.pdf'), facecolor='white',
                    bbox_inches='tight')
        fig.savefig(os.path.join(d, stem + '.pdf'), facecolor='white',
                    bbox_inches='tight')
        fig.savefig(os.path.join(d, stem + '.pdf'), facecolor='white',
                    bbox_inches='tight')
        fig.savefig(os.path.join(d, stem + '.pdf'), facecolor='white',
                    bbox_inches='tight')
        fig.savefig(os.path.join(d, stem + '.pdf'), facecolor='white',
                    bbox_inches='tight')
        fig.savefig(os.path.join(d, stem + '.pdf'), facecolor='white',
                    bbox_inches='tight')
        fig.savefig(os.path.join(d, stem + '.pdf'), facecolor='white',
                    bbox_inches='tight')
        fig.savefig(os.path.join(d, stem + '.pdf'), facecolor='white',
                    bbox_inches='tight')
        fig.savefig(os.path.join(d, stem + '.pdf'), facecolor='white',
                    bbox_inches='tight')
        fig.savefig(os.path.join(d, stem + '.pdf'), facecolor='white',
                    bbox_inches='tight')
        fig.savefig(os.path.join(d, stem + '.pdf'), facecolor='white',
                    bbox_inches='tight')
        fig.savefig(os.path.join(d, stem + '.pdf'), facecolor='white',
                    bbox_inches='tight')
        fig.savefig(os.path.join(d, stem + '.pdf'), facecolor='white',
                    bbox_inches='tight')
        print('  wrote %s' % os.path.join(d, stem + '.png/.tiff'))
    os.remove(tmp)


# =====================================================================
# Figure 6 -- three panels
# =====================================================================
def bar_panel(ax, de, title, subtitle):
    genes = sorted(de, key=lambda g: de[g]['fc'])
    vals = [de[g]['fc'] for g in genes]
    cols = [C_SIG if de[g]['sig'] else C_NS for g in genes]
    y = np.arange(len(genes))
    ax.barh(y, vals, color=cols, edgecolor='white', height=0.72)
    ax.set_yticks(y)
    ax.set_yticklabels(genes, fontsize=8)
    ax.axvline(0, color='k', lw=0.6)
    for i, g in enumerate(genes):
        if de[g]['sig']:
            ax.text(vals[i] + (0.08 if vals[i] >= 0 else -0.08), i, '*', va='center',
                    ha='left' if vals[i] >= 0 else 'right', fontsize=13,
                    color=C_SIG, fontweight='bold')
    n_sig = sum(1 for g in de if de[g]['sig'])
    ax.set_title(str(title).split('.')[0], fontsize=11, fontweight='bold', loc='left')
    ax.set_xlabel('log2 Fold Change (NAFLD vs Control)', fontsize=9)
    ax.grid(alpha=0.25, axis='x')


def figure6():
    de135 = load_de('GSE135251_differential_expression.csv')
    de130 = load_de('GSE130970_differential_expression.csv')

    fig = plt.figure(figsize=(13.5, 10.5))
    gs = GridSpec(2, 2, figure=fig, hspace=0.30, wspace=0.28,
                  height_ratios=[1.35, 1.0])

    bar_panel(fig.add_subplot(gs[0, 0]), de135,
              'A. GSE135251 (Govaere et al. 2020) - Primary',
              '10 Control vs 206 NAFLD (n = 216)')
    bar_panel(fig.add_subplot(gs[0, 1]), de130,
              'B. GSE130970 (Hoang et al. 2019) - Secondary',
              '4 Control vs 74 NAFLD (n = 78; p-values suggestive)')

    # Panel C now spans the full width (panel D has moved to Supplementary Figure S2)
    axC = fig.add_subplot(gs[1, :])
    genes_c = sorted(de135, key=lambda g: -de135[g]['fc'])
    mat = np.array([[de135[g]['fc'] for g in genes_c],
                    [de130[g]['fc'] for g in genes_c]])
    vmax = max(2.0, float(np.abs(mat).max()))
    im = axC.imshow(mat, aspect='auto', cmap='RdBu_r', vmin=-vmax, vmax=vmax)
    axC.set_yticks([0, 1])
    axC.set_yticklabels(['GSE135251\n(Primary)', 'GSE130970\n(Secondary)'], fontsize=8)
    axC.set_xticks(range(len(genes_c)))
    axC.set_xticklabels(genes_c, rotation=0, fontsize=8)
    for i in range(2):
        for j, g in enumerate(genes_c):
            axC.text(j, i, '%+.2f' % mat[i, j], ha='center', va='center', fontsize=7,
                     color='white' if abs(mat[i, j]) > vmax * 0.55 else 'black')
    axC.set_title('C', fontsize=11, fontweight='bold', loc="left")
    fig.colorbar(im, ax=axC, fraction=0.030, pad=0.02, label='log2FC')

    # NOTE: no in-figure "Figure 6. ..." title is drawn. The figure number and
    # caption belong in the manuscript text, not baked into the image.
    save(fig, 'Figure_6_Transcriptomic')
    print('Figure 6 regenerated with 3 panels (panel D relocated to Supplementary Figure S2).')


# =====================================================================
# Supplementary Figure S2 -- rebuilt from the committed CSVs
# =====================================================================
def s2_panel_trend(ax, nas, genes, colours, title):
    """log2 fold change relative to control across NAS strata."""
    groups = ['Ctrl', 'NAS 1-2', 'NAS 3-4', 'NAS 5-6']
    for g in genes:
        base = nas[g]['ctrl']
        vals = [0.0] + [np.log2(m / base) for m in nas[g]['means']]
        mark = '*' if nas[g]['pk'] < 0.05 else 'ns'
        ax.plot(range(4), vals, marker='o', lw=2, color=colours[g],
                label='%s (Kruskal p = %.3g, %s)' % (g, nas[g]['pk'], mark))
    ax.axhline(0, color='k', lw=0.6, ls=':')
    ax.set_xticks(range(4))
    ax.set_xticklabels(groups, fontsize=8)
    ax.set_ylabel('log2 fold change vs Control', fontsize=9)
    ax.set_title(str(title).split('.')[0], fontsize=11, fontweight='bold', loc='left')
    ax.legend(fontsize=7.5, loc='upper left')
    ax.grid(alpha=0.25)


def figure_s2():
    nas = load_stratified(
        'GSE130970_NAS_stratified.csv',
        mean_cols=['NAS=1-2_Mean', 'NAS=3-4_Mean', 'NAS=5-6_Mean'],
        fc_cols=['FC_NAS=1-2', 'FC_NAS=3-4', 'FC_NAS=5-6'])

    fig = plt.figure(figsize=(13.5, 10.5))
    gs = GridSpec(2, 2, figure=fig, hspace=0.32, wspace=0.26,
                  height_ratios=[1.15, 1.0])

    # A -- the relocated Figure 6 panel D
    s2_panel_trend(fig.add_subplot(gs[0, 0]), nas, ['TNF', 'IL1B', 'CRP'],
                   {'TNF': C_TNF, 'IL1B': C_IL1B, 'CRP': C_CRP},
                   'A. Inflammatory Mediators across NAS Strata')

    # B -- lipogenic module
    s2_panel_trend(fig.add_subplot(gs[0, 1]), nas, ['FASN', 'SCD', 'ACACA', 'SREBF1'],
                   {'FASN': '#7FB3D5', 'SCD': '#2980B9', 'ACACA': '#1F618D',
                    'SREBF1': '#154360'},
                   'B. Lipogenic Module across NAS Strata')

    # C -- NAS-stratified heatmap of all 19 curated genes (full width)
    axC = fig.add_subplot(gs[1, :])
    genes_c = sorted(ALL_GENES, key=lambda g: -nas[g]['fcs'][2])
    mat = np.array([[nas[g]['fcs'][k] for g in genes_c] for k in range(3)])
    vmax = max(1.0, float(np.abs(mat).max()))
    im = axC.imshow(mat, aspect='auto', cmap='RdBu_r', vmin=-vmax, vmax=vmax)
    axC.set_yticks(range(3))
    axC.set_yticklabels(['Mild\n(NAS 1-2)', 'Moderate\n(NAS 3-4)', 'Severe\n(NAS 5-6)'],
                        fontsize=8)
    axC.set_xticks(range(len(genes_c)))
    axC.set_xticklabels(genes_c, rotation=0, fontsize=8)
    for i in range(3):
        for j in range(len(genes_c)):
            axC.text(j, i, '%+.2f' % mat[i, j], ha='center', va='center', fontsize=7,
                     color='white' if abs(mat[i, j]) > vmax * 0.55 else 'black')
    axC.set_title('C', fontsize=11, fontweight='bold', loc='left')
    fig.colorbar(im, ax=axC, fraction=0.030, pad=0.02, label='log2FC')

    # NOTE: no in-figure "Supplementary Figure S2. ..." title is drawn -- the
    # supplementary HTML already carries that heading directly above the image.
    save(fig, 'Figure_S3_GSE130970_Stratified')
    print('Supplementary Figure S2 rebuilt from the committed NAS-stratified CSV (3 panels).')


if __name__ == '__main__':
    figure6()
    figure_s2()
    print('Done.')
