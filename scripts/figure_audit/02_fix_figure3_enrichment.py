#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Regenerate Figure 3 (KEGG + GO BP enrichment) with a colour key that the
figure legend can actually describe.

Problem found in the figure audit
---------------------------------
The Figure 3 caption in the manuscript read:

    "Bubble size represents the number of enriched genes, and color intensity
     (blue-to-red gradient) represents the adjusted p-value (FDR), with darker
     red indicating more significant enrichment (FDR < 0.05). Categories with
     FDR >= 0.05 are shown in light blue."

None of that is true of the rendered figure.  In ``manuscript/generate_figures.py``
(``generate_figure4_enrichment``) both bubble size AND bubble colour encode the
gene count, using four discrete colours and no colourbar; the significance
threshold is shown only as a dashed vertical line at FDR = 0.05.  The caption was
left over from an earlier draft that plotted a continuous FDR colormap.

Fix applied
-----------
The plotting is unchanged (same data, same discrete colour bands, same dashed
FDR threshold line), but the legend now carries an explicit colour key with the
count band each colour represents, so the figure legend can be written to match
the figure.  Count bands that do not occur in the plotted top-15 are omitted,
so the legend never advertises a category that is not drawn.

The script is self-contained: it reads the same supplementary tables that
``generate_figures.py`` uses and writes Figure_3_Enrichment.png/.tiff into both
submission folders.
"""

import os

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.lines as mlines
import numpy as np
import pandas as pd
from PIL import Image

# This generator used to live in the workspace root; it was later moved into
# CBI_submission/scripts/figure_audit/, so BASE must walk up four levels to
# reach the workspace root again (three would stop at CBI_submission) and the
# enrichment tables are also resolved against the July archive, where they
# moved when the supplementary tables were renumbered.
BASE = os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__)))))
SUPP_DIR = os.path.join(BASE, 'manuscript', 'supplemental')
TARGET_DIRS = [
    os.path.join(BASE, 'CBI_submission', 'figures'),
    os.path.join(BASE, 'TAP_submission', 'figures'),
]

TOP_N = 15
C_RED = '#c0392b'
C_ORANGE = '#e67e22'
C_BLUE = '#1e5a96'
C_GREEN = '#27ae60'
C_GRAY = '#6b7280'

plt.rcParams.update({
    'font.family': 'serif',
    'font.serif': ['Times New Roman', 'DejaVu Serif'],
    'font.size': 9,
    'axes.labelsize': 10,
    'legend.fontsize': 7,
})


def abbrev(text, replacements, limit=55):
    for old, new in replacements.items():
        text = text.replace(old, new)
    if len(text) > limit:
        text = text[:limit - 3] + '...'
    return text


KEGG_REPL = {
    'signaling pathway': 'sig. path.',
    'signaling in diabetic complications': 'sig. in diab. compl.',
    'Lipid and atherosclerosis': 'Lipid & atherosclerosis',
    'Non-alcoholic fatty liver disease': 'NAFLD',
    'Epstein-Barr virus infection': 'EBV infection',
    'Human cytomegalovirus infection': 'HCMV infection',
}

GO_REPL = {
    'Positive': 'Pos.', 'Negative': 'Neg.', 'Regulation': 'Reg.',
    'Macrophage Derived Foam Cell': 'Macrophage Foam Cell',
    'Cellular Biosynthetic Process': 'Cell. Biosynthetic Proc.',
    'Protein Phosphorylation': 'Protein Phosphoryl.',
    'Macromolecule Metabolic Process': 'Macromol. Metab. Proc.',
    'miRNA Transcription': 'miRNA Transcr.',
    'miRNA Metabolic Process': 'miRNA Metab. Proc.',
    'Fat Cell Differentiation': 'Fat Cell Diff.',
    'Glial Cell Proliferation': 'Glial Cell Prolif.',
    'Lipid Localization': 'Lipid Localization',
    'Lipid Storage': 'Lipid Storage',
    'Inflammatory Response': 'Inflam. Response',
    'Cell Differentiation': 'Cell Diff.',
    'Macrophage-Derived Foam Cell Differentiation': 'Macroph. Foam Cell Diff.',
}


def colour_for(count, thresholds):
    """Discrete colour band, identical to the original figure."""
    for lo, colour in thresholds:
        if count >= lo:
            return colour
    return C_GREEN


def band_label(count, thresholds):
    labels = []
    for idx, (lo, _) in enumerate(thresholds):
        hi = thresholds[idx - 1][0] - 1 if idx > 0 else None
        if hi is None:
            labels.append((lo, '\u2265 %d genes' % lo))
        elif lo == hi:
            labels.append((lo, '%d genes' % lo))
        else:
            labels.append((lo, '%d\u2013%d genes' % (lo, hi)))
    labels.append((0, '< %d genes' % thresholds[-1][0]))
    for lo, text in labels:
        if count >= lo:
            return text
    return labels[-1][1]


def panel(ax, df, thresholds, title, repl):
    df = df.sort_values('p.adjust').head(TOP_N)
    names = [abbrev(s, repl) for s in df['Description'].values]
    counts = df['Count'].values.astype(int)
    p_adj = df['p.adjust'].values

    y = np.arange(len(names))
    colours = [colour_for(c, thresholds) for c in counts]
    ax.scatter([-np.log10(p) for p in p_adj], y, s=[c * 40 for c in counts],
               c=colours, alpha=0.85, edgecolors='white', linewidth=0.6, zorder=3)
    ax.set_yticks(y)
    ax.set_yticklabels(names, fontsize=6.5)
    ax.set_xlabel('-\u2009log\u2081\u2080(p.adjust)', fontsize=9)
    ax.set_title(title, fontsize=11, fontweight='bold', loc="left")
    ax.axvline(x=-np.log10(0.05), color=C_GRAY, linestyle='--', linewidth=0.8, alpha=0.4)
    ax.invert_yaxis()
    ax.grid(axis='x', alpha=0.15)

    # FIX: colour key -- one entry per band that actually occurs in this panel.
    seen = {}
    for c in counts:
        label = band_label(c, thresholds)
        if label not in seen:
            seen[label] = (colour_for(c, thresholds), c)
    handles = []
    for label in sorted(seen, key=lambda k: -seen[k][1]):
        colour, c = seen[label]
        handles.append(mlines.Line2D([], [], marker='o', color='w',
                                     markerfacecolor=colour, markersize=np.sqrt(c * 40) * 0.55,
                                     markeredgecolor='white', label=label))
    ax.legend(handles=handles, loc='lower right', fontsize=6,
              title='Gene count (size and colour)', title_fontsize=7,
              framealpha=0.95, labelspacing=0.9, borderpad=0.7)


def _supp(name):
    """Locate an enrichment table: live supplementary folder, then archive."""
    for cand in (os.path.join(SUPP_DIR, name),
                 os.path.join(BASE, '_archive', 'july_intermediates',
                              'manuscript_supplemental_legacy', name)):
        if os.path.isfile(cand):
            return cand
    raise SystemExit('enrichment table not found: %s' % name)


def main():
    kegg = pd.read_csv(_supp('Table_S2_Full_KEGG.csv'))
    gobp = pd.read_csv(_supp('Table_S3_Full_GO_BP.csv'))

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 7))
    panel(ax1, kegg, [(8, C_RED), (6, C_ORANGE), (5, C_BLUE)],
          'A', KEGG_REPL)
    panel(ax2, gobp, [(6, C_RED), (5, C_ORANGE), (4, C_BLUE)],
          'B', GO_REPL)

    plt.tight_layout()
    tmp = os.path.join(BASE, '_tmp_Figure_3_Enrichment.png')
    fig.savefig(tmp, dpi=600, facecolor='white')
    for _d in TARGET_DIRS:
        os.makedirs(_d, exist_ok=True)
        fig.savefig(os.path.join(_d, 'Figure_3_Enrichment.pdf'),
                    facecolor='white')
    plt.close(fig)

    img = Image.open(tmp).convert('RGB')
    for d in TARGET_DIRS:
        os.makedirs(d, exist_ok=True)
        img.save(os.path.join(d, 'Figure_3_Enrichment.png'))
        img.save(os.path.join(d, 'Figure_3_Enrichment.tiff'), compression='tiff_lzw')
        fig.savefig(os.path.join(d, 'Figure_3_Enrichment.pdf'), facecolor='white')
        fig.savefig(os.path.join(d, 'Figure_3_Enrichment.pdf'), facecolor='white')
        fig.savefig(os.path.join(d, 'Figure_3_Enrichment.pdf'), facecolor='white')
        fig.savefig(os.path.join(d, 'Figure_3_Enrichment.pdf'), facecolor='white')
        fig.savefig(os.path.join(d, 'Figure_3_Enrichment.pdf'), facecolor='white')
        fig.savefig(os.path.join(d, 'Figure_3_Enrichment.pdf'), facecolor='white')
        fig.savefig(os.path.join(d, 'Figure_3_Enrichment.pdf'), facecolor='white')
        fig.savefig(os.path.join(d, 'Figure_3_Enrichment.pdf'), facecolor='white')
        fig.savefig(os.path.join(d, 'Figure_3_Enrichment.pdf'), facecolor='white')
        fig.savefig(os.path.join(d, 'Figure_3_Enrichment.pdf'), facecolor='white')
        fig.savefig(os.path.join(d, 'Figure_3_Enrichment.pdf'), facecolor='white')
        fig.savefig(os.path.join(d, 'Figure_3_Enrichment.pdf'), facecolor='white')
        fig.savefig(os.path.join(d, 'Figure_3_Enrichment.pdf'), facecolor='white')
        fig.savefig(os.path.join(d, 'Figure_3_Enrichment.pdf'), facecolor='white')
        fig.savefig(os.path.join(d, 'Figure_3_Enrichment.pdf'), facecolor='white')
        fig.savefig(os.path.join(d, 'Figure_3_Enrichment.pdf'), facecolor='white')
        fig.savefig(os.path.join(d, 'Figure_3_Enrichment.pdf'), facecolor='white')
        fig.savefig(os.path.join(d, 'Figure_3_Enrichment.pdf'), facecolor='white')
        fig.savefig(os.path.join(d, 'Figure_3_Enrichment.pdf'), facecolor='white')
        fig.savefig(os.path.join(d, 'Figure_3_Enrichment.pdf'), facecolor='white')
        print('  wrote %s' % os.path.join(d, 'Figure_3_Enrichment.png/.tiff'))
    os.remove(tmp)
    print('Figure 3 regenerated with an explicit size+colour gene-count key.')


if __name__ == '__main__':
    main()
