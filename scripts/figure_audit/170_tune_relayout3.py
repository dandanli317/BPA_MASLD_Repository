#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""170_tune_relayout3.py -- third pass: the labels that are simply too big for 180 mm.

  Figure 6   the significance asterisks were 13 pt; on shorter rows they touch their neighbours
  Figure S2  five category names on a narrower axis overlap each other; rotate them and shrink
             the two axis labels that run past the canvas
  Figure 3   one long term label ran past the canvas; shrink the tick labels a little
"""

import io
import os
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = r"D:\DSH Desktop\BPA与MASLD"
FA = os.path.join(BASE, "CBI_submission", "scripts", "figure_audit")


def patch(path, pairs, label):
    s = open(path, encoding="utf-8").read()
    total = 0
    for old, new in pairs:
        n = s.count(old)
        if n:
            s = s.replace(old, new)
            total += n
    open(path, "w", encoding="utf-8", newline="").write(s)
    print("  %-16s %d replacement(s)" % (label, total))


# Figure 6 / S3 -- asterisk 13 pt -> 7 pt
patch(os.path.join(FA, "07_move_fig6_panelD_to_supplementary.py"), [
    ("ha='left' if vals[i] >= 0 else 'right', fontsize=13,",
     "ha='left' if vals[i] >= 0 else 'right', fontsize=7.5,"),
], "Figure 6 / S3")

# Figure S2 -- rotate category labels, shrink axis labels
patch(os.path.join(FA, "13_fix_figureS3_virtual_screening.py"), [
    ("    ax.set_xticklabels(['Parent', 'Alkyl.', 'Halo.', 'Funct.', 'Single'],\n"
     "                      fontsize=7.5)",
     "    ax.set_xticklabels(['Parent', 'Alkyl.', 'Halo.', 'Funct.', 'Single'],\n"
     "                      fontsize=7, rotation=30, ha='right', rotation_mode='anchor')"),
    ("ax.set_ylabel('Mean Vina binding energy (kcal/mol)', fontsize=9)",
     "ax.set_ylabel('Mean Vina binding energy (kcal/mol)', fontsize=7.5)"),
    ("ax.set_xlabel('Molecular weight (Da)', fontsize=9)",
     "ax.set_xlabel('Molecular weight (Da)', fontsize=7.5)"),
], "Figure S2")

# Figure 3 -- tick labels slightly smaller so the long term names fit inside the canvas
patch(os.path.join(FA, "02_fix_figure3_enrichment.py"), [
    ("ax.set_yticklabels(ax.get_yticklabels(), fontsize=8)",
     "ax.set_yticklabels(ax.get_yticklabels(), fontsize=7)"),
    ("ax.set_xlabel(xlabel, fontsize=9)", "ax.set_xlabel(xlabel, fontsize=8)"),
], "Figure 3")

print("\ndone")
