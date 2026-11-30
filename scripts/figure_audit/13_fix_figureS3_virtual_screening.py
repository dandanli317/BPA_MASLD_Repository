#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Rebuild Supplementary Figure S3 (virtual screening) so it matches its caption.

Problems found in the delivered figure
--------------------------------------
1.  The image was pixel-identical to the abandoned draft
    `manuscript/figures/Figure5_Virtual_Screening.png` and was plotted from an
    older virtual-screening result set: its bar lengths do not reproduce the
    committed `vina_results_multi_seed.csv` / `vina_results_full.csv`, and the
    panel-B "Functionalized" category sat near -2.7 kcal/mol whereas the data
    give -5.13 (the category contains a single compound).
2.  The caption promises three panels -- (A) binding energies, (B) category
    averages, (C) molecular descriptor analysis -- but the figure had only two.
3.  Panel B averaged over all 28 compounds, including the four with
    non-converged poses (BPB SD 5.35, TMBPA SD 7.86, 3-Br-BPA SD 1.70,
    3,5-diCl-BPA SD 1.39).  TMBPA and BPB produced *positive* binding energies in
    some seeds (+12.65 and +6.88 kcal/mol), so including them dragged the
    Alkylated category average up by ~1.9 kcal/mol and manufactured an apparent
    structure-activity trend that the manuscript explicitly says cannot be
    extracted.

What the rebuilt figure shows
-----------------------------
A.  All 28 analogs ranked by multi-seed mean +/- SD.  The four non-converged
    compounds are drawn hatched and grey, labelled as such, so the reader is not
    left comparing an artefact with a measurement.  The converged set (n = 24)
    spans 1.73 kcal/mol, annotated on the panel.
B.  Category-level means computed from the 24 converged compounds only, with the
    number of compounds per category and the number excluded.  A +/-2 kcal/mol
    band (the AutoDock Vina scoring-function standard error) is drawn so it is
    visually evident that every category mean lies inside the error, i.e. that no
    SAR trend is resolvable.
C.  Molecular weight versus mean binding energy for the converged compounds, with
    the Pearson r reported; the four non-converged compounds are shown as open
    grey markers for completeness.
"""

import csv
import os

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
from PIL import Image

BASE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                    "..", "..", ".."))
SRC = os.path.join(BASE, "results", "virtual_screening", "vina_results_full.csv")
TARGET_DIRS = [
    os.path.join(BASE, "CBI_submission", "figures"),
    os.path.join(BASE, "TAP_submission", "figures"),
]

COL = {
    'Parent': '#0F172A',
    'Alkylated': '#1E5A96',
    'Halogenated': '#7C3AED',
    'Functionalized': '#E67E22',
    'Single-ring': '#C0392B',
}
CAT_ORDER = ['Parent', 'Alkylated', 'Halogenated', 'Functionalized', 'Single-ring']
SD_CUT = 1.0          # compounds with seed-to-seed SD above this are non-converged
VINA_ERR = 2.0        # AutoDock Vina scoring-function standard error, kcal/mol

plt.rcParams.update({
    'font.family': 'serif',
    'font.serif': ['Times New Roman', 'DejaVu Serif'],
    'font.size': 9,
})


def main():
    with open(SRC, encoding='utf-8') as fh:
        rows = list(csv.DictReader(fh))
    for r in rows:
        r['MW'] = float(r['MW'])
        r['mean'] = float(r['Mean_Energy'])
        r['sd'] = float(r['SD'])
        r['conv'] = r['sd'] <= SD_CUT

    conv = [r for r in rows if r['conv']]
    bad = [r for r in rows if not r['conv']]
    conv_span = max(r['mean'] for r in conv) - min(r['mean'] for r in conv)
    bpa_e = next(r['mean'] for r in rows if r['Compound'] == 'BPA')
    print('n=%d converged, %d non-converged: %s'
          % (len(conv), len(bad), ', '.join(r['Compound'] for r in bad)))
    print('converged span = %.2f kcal/mol; BPA = %.2f' % (conv_span, bpa_e))

    fig = plt.figure(figsize=(15, 5.6))
    gs = fig.add_gridspec(1, 3, width_ratios=[1.55, 0.85, 1.0], wspace=0.32)

    # ---------------- Panel A ----------------
    ax = fig.add_subplot(gs[0, 0])
    order = sorted(rows, key=lambda r: r['mean'])          # worst at bottom
    y = np.arange(len(order))
    for i, r in enumerate(order):
        colour = COL.get(r['Category'], '#6B7280') if r['conv'] else '#B9BEC6'
        ax.barh(i, r['mean'], height=0.72, color=colour,
                hatch='' if r['conv'] else '///', edgecolor='#5A6270', linewidth=0.4,
                zorder=3)
        ax.errorbar(r['mean'], i, xerr=r['sd'], fmt='none', ecolor='#444444',
                    elinewidth=0.8, capsize=2, zorder=4)
    ax.set_yticks(y)
    ax.set_yticklabels([r['Compound'] for r in order], fontsize=6.5)
    ax.set_xlabel('Vina binding energy (kcal/mol)', fontsize=9)
    ax.set_title('A. Binding energy of 28 BPA analogs (multi-seed mean $\\pm$ SD, 5 seeds)\n'
                 'converged set (n = 24) spans %.2f kcal/mol; four non-converged compounds '
                 'hatched' % conv_span,
                 fontsize=9.5, fontweight='bold', loc='left')
    ax.axvline(bpa_e, color='black', ls='--', lw=0.9, alpha=0.6, zorder=2)
    ax.text(bpa_e - 0.12, len(order) - 0.6, 'BPA', fontsize=7, fontweight='bold',
            ha='right')
    lo, hi = min(r['mean'] for r in conv), max(r['mean'] for r in conv)
    ax.axvspan(lo, hi, color='#2980B9', alpha=0.12, zorder=1)
    ax.set_xlim(min(r['mean'] - min(r['sd'], 1.6) for r in rows) - 0.5, 1.6)
    ax.text(0.985, 0.30,
            'whiskers clipped at axis:\nTMBPA SD 7.9, BPB SD 5.4 kcal/mol\n'
            '(both produced positive energies in some seeds)',
            transform=ax.transAxes, ha='right', va='top', fontsize=6.0,
            color='#555555', style='italic',
            bbox=dict(boxstyle='round,pad=0.3', facecolor='white', alpha=0.85,
                      edgecolor='#CCCCCC'))
    ax.grid(axis='x', alpha=0.22, zorder=0)
    handles = [mpatches.Patch(facecolor=COL[c], label=c) for c in CAT_ORDER]
    handles.append(mpatches.Patch(facecolor='#B9BEC6', hatch='///',
                                  edgecolor='#5A6270', label='non-converged (SD > 1)'))
    ax.legend(handles=handles, loc='lower right', fontsize=6, framealpha=0.95)

    # ---------------- Panel B ----------------
    ax = fig.add_subplot(gs[0, 1])
    means, stds, ns, n_excl = [], [], [], []
    for c in CAT_ORDER:
        sub = [r['mean'] for r in conv if r['Category'] == c]
        means.append(np.mean(sub)); stds.append(np.std(sub, ddof=1) if len(sub) > 1 else 0.0)
        ns.append(len(sub))
        n_excl.append(sum(1 for r in bad if r['Category'] == c))
    x = np.arange(len(CAT_ORDER))
    ax.axhspan(bpa_e - VINA_ERR, bpa_e + VINA_ERR, color='#7F8C8D', alpha=0.16, zorder=1)
    ax.bar(x, means, color=[COL[c] for c in CAT_ORDER], width=0.62,
           edgecolor='white', linewidth=0.6, zorder=3)
    ax.errorbar(x, means, yerr=stds, fmt='none', ecolor='#333333',
                elinewidth=0.9, capsize=3, zorder=4)
    for i, (m, n, ne) in enumerate(zip(means, ns, n_excl)):
        ax.text(i, m - 0.16, 'n=%d' % n, ha='center', fontsize=7,
                color='white', fontweight='bold', zorder=5)
        if ne:
            ax.text(i, -6.55, '−%d' % ne, ha='center', fontsize=6,
                    color='#666666', style='italic', zorder=5)
    ax.axhline(bpa_e, color='black', ls='--', lw=0.9, alpha=0.6, zorder=2)
    ax.text(len(CAT_ORDER) - 0.55, bpa_e + 0.05, 'BPA', fontsize=7, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(['Parent', 'Alkyl.', 'Halo.', 'Funct.', 'Single\n-ring'],
                       fontsize=7.5)
    ax.set_ylabel('Mean Vina binding energy (kcal/mol)', fontsize=9)
    ax.set_title('B. Category means\n(converged compounds only)', fontsize=10,
                 fontweight='bold', loc='left')
    ax.set_ylim(-7.0, 0.6)
    ax.grid(axis='y', alpha=0.22, zorder=0)
    ax.text(0.02, 0.03, 'grey band = Vina scoring error ($\\pm$2 kcal/mol);\n'
                        'every category lies inside it.  Italic numbers = '
                        'compounds\nexcluded as non-converged.',
            transform=ax.transAxes, fontsize=6.0, color='#555555', style='italic')

    # ---------------- Panel C ----------------
    ax = fig.add_subplot(gs[0, 2])
    for c in CAT_ORDER:
        pts = [r for r in conv if r['Category'] == c]
        if pts:
            ax.scatter([r['MW'] for r in pts], [r['mean'] for r in pts],
                       s=34, color=COL[c], edgecolors='white', linewidths=0.6,
                       label=c, zorder=4)
    if bad:
        ax.scatter([r['MW'] for r in bad], [r['mean'] for r in bad], s=34,
                   facecolors='none', edgecolors='#9AA0AA', linewidths=1.0,
                   label='non-converged', zorder=3)
    mw = np.array([r['MW'] for r in conv])
    en = np.array([r['mean'] for r in conv])
    r_pear = float(np.corrcoef(mw, en)[0, 1])
    slope, intercept = np.polyfit(mw, en, 1)
    xs = np.linspace(mw.min(), mw.max(), 50)
    ax.plot(xs, slope * xs + intercept, color='#7F8C8D', ls='--', lw=1.0, zorder=2)
    ax.set_xlabel('Molecular weight (Da)', fontsize=9)
    ax.set_ylabel('Mean Vina binding energy (kcal/mol)', fontsize=9)
    ax.set_title('C. Descriptor analysis: MW vs binding energy\n'
                 '(converged compounds, Pearson r = %+.2f)' % r_pear,
                 fontsize=10, fontweight='bold', loc='left')
    ax.grid(alpha=0.22, zorder=0)
    ax.legend(fontsize=6, loc='lower left', framealpha=0.95)

    plt.tight_layout()
    tmp = os.path.join(BASE, '_tmp_Figure_S3.png')
    fig.savefig(tmp, dpi=600, bbox_inches='tight', facecolor='white')
    for _d in TARGET_DIRS:
        os.makedirs(_d, exist_ok=True)
        fig.savefig(os.path.join(_d, 'Figure_S2_Virtual_Screening.pdf'),
                    bbox_inches='tight', facecolor='white')
    plt.close(fig)

    img = Image.open(tmp).convert('RGB')
    for d in TARGET_DIRS:
        os.makedirs(d, exist_ok=True)
        img.save(os.path.join(d, 'Figure_S2_Virtual_Screening.png'))
        img.save(os.path.join(d, 'Figure_S2_Virtual_Screening.tiff'), compression='tiff_lzw')
        print('  wrote %s' % os.path.join(d, 'Figure_S2_Virtual_Screening.png/.tiff'))
    os.remove(tmp)
    print('Supplementary Figure S3 rebuilt from vina_results_full.csv (3 panels).')


if __name__ == '__main__':
    main()
