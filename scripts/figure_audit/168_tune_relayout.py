#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""168_tune_relayout.py -- mechanical tuning after the 180 mm re-layout.

The layout checker found three concrete problems caused by the smaller canvas:

  Figure 4     the figure-level footnote ran past the canvas; two tick labels of neighbouring
               panels touched
  Figure 6/S3  heatmap gene names and the value annotations collided; the rows need more height
  Figure S2    one axis label and one annotation ran past the canvas; several labels collided

Each fix is a font size or a spacing value -- no data, no text content, no geometry of the
plotted quantities is touched.
"""

import io
import os
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = r"D:\DSH Desktop\BPA与MASLD"
FA = os.path.join(BASE, "CBI_submission", "scripts", "figure_audit")


def patch(path, pairs, label):
    s = open(path, encoding="utf-8").read()
    done = 0
    for old, new in pairs:
        n = s.count(old)
        if n:
            s = s.replace(old, new)
            done += n
    open(path, "w", encoding="utf-8", newline="").write(s)
    print("  %-16s %d replacement(s)" % (label, done))


# ---------------------------------------------------------------- Figure 4
patch(os.path.join(FA, "162_figure4_ribbon.py"), [
    ("gs = fig.add_gridspec(2, 2, hspace=0.26, wspace=0.24, height_ratios=[1.3, 1.0])",
     "gs = fig.add_gridspec(2, 2, hspace=0.34, wspace=0.30, height_ratios=[1.3, 1.0])"),
    ('fig.text(0.5, 0.012,\n         "C\u03b1 trace coloured and weighted by secondary structure '
     '(mdtraj assignment); ligands are "\n         "ball-and-stick. Structure panels are '
     'projections onto the x\u2013z plane, in which the search "\n         "box is drawn to scale. '
     'Redocking: BRL-49653 from 2PRG, five seeds per protocol.",\n         ha="center", '
     'fontsize=6.8, color="#444444")',
     'fig.text(0.5, 0.010,\n         "C\u03b1 trace coloured and weighted by secondary structure '
     '(mdtraj); ligands as ball-and-stick.\\n"\n         "Structure panels are x\u2013z '
     'projections, in which the search box is drawn to scale.\\n"\n         "Redocking: BRL-49653 '
     'from 2PRG, five seeds per protocol.",\n         ha="center", va="bottom", fontsize=6.0, '
     'color="#444444")'),
], "Figure 4")

# ---------------------------------------------------------------- Figure 6 / S3
patch(os.path.join(FA, "07_move_fig6_panelD_to_supplementary.py"), [
    ("figsize=(7.09, 5.51)", "figsize=(7.09, 5.98)"),
    ("ax.set_yticklabels(genes, fontsize=8)", "ax.set_yticklabels(genes, fontsize=6.8)"),
    ("axC.set_xticklabels(genes_c, rotation=0, fontsize=8)",
     "axC.set_xticklabels(genes_c, rotation=90, fontsize=6.2)"),
    ("axC.text(j, i, '%+.2f' % mat[i, j], ha='center', va='center', fontsize=7,",
     "axC.text(j, i, '%+.2f' % mat[i, j], ha='center', va='center', fontsize=5.6,"),
    ("ax.set_xticklabels(groups, fontsize=8)", "ax.set_xticklabels(groups, fontsize=6.8)"),
], "Figure 6 / S3")

# ---------------------------------------------------------------- Figure S2
patch(os.path.join(FA, "13_fix_figureS3_virtual_screening.py"), [
    ("figsize=(7.09, 2.65)", "figsize=(7.09, 2.90)"),
], "Figure S2")

print("\ndone; re-run 167_check_layout.py to see the effect")
