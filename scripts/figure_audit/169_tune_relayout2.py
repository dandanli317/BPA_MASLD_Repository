#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""169_tune_relayout2.py -- second pass of mechanical layout tuning.

Remaining collisions reported by 167_check_layout.py:

  Figure 4    tick labels of neighbouring panels touched; the figure footnote sat on top of the
              bottom row's x tick labels
  Figure 6    the significance asterisks of adjacent rows touched (rows are shorter now)
  Figure S2   rotated category labels touched each other, two axis labels ran past the canvas,
              and the free-text annotation overlapped the legend
"""

import io
import os
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = r"D:\DSH Desktop\BPA与MASLD"
FA = os.path.join(BASE, "CBI_submission", "scripts", "figure_audit")


def patch(path, pairs, label):
    s = open(path, encoding="utf-8").read()
    done = []
    for old, new in pairs:
        n = s.count(old)
        if n:
            s = s.replace(old, new)
            done.append((old.strip()[:44], n))
    open(path, "w", encoding="utf-8", newline="").write(s)
    print("  %-16s %d replacement(s)" % (label, sum(n for _o, n in done)))
    for o, n in done:
        print("        %s  (%d)" % (o, n))


# ---------------------------------------------------------------- Figure 4
patch(os.path.join(FA, "162_figure4_ribbon.py"), [
    ("hspace=0.34, wspace=0.30", "hspace=0.40, wspace=0.34"),
    ('fig.text(0.5, 0.010,', 'fig.subplots_adjust(bottom=0.17)\nfig.text(0.5, 0.012,'),
    ('ax.set_xlabel("x (\u00c5)", fontsize=8)', 'ax.set_xlabel("x (\u00c5)", fontsize=7)'),
    ('ax.set_ylabel("z (\u00c5)", fontsize=8)', 'ax.set_ylabel("z (\u00c5)", fontsize=7)'),
], "Figure 4")

# ---------------------------------------------------------------- Figure 6 / S3
patch(os.path.join(FA, "07_move_fig6_panelD_to_supplementary.py"), [
    ("ax.text(vals[i] + (0.08 if vals[i] >= 0 else -0.08), i, '*', va='center',",
     "ax.text(vals[i] + (0.10 if vals[i] >= 0 else -0.10), i, '*', va='center',"),
], "Figure 6 / S3")

# ---------------------------------------------------------------- Figure S2
patch(os.path.join(FA, "13_fix_figureS3_virtual_screening.py"), [
    ("figsize=(7.09, 2.90)", "figsize=(7.09, 3.15)"),
    ("ax.set_xticklabels(['Parent', 'Alkyl.', 'Halo.', 'Funct.', 'Single\\n-ring'],",
     "ax.set_xticklabels(['Parent', 'Alkyl.', 'Halo.', 'Funct.', 'Single'],"),
    ("ax.legend(fontsize=6, loc='lower left', framealpha=0.95)",
     "ax.legend(fontsize=5.6, loc='lower left', framealpha=0.95, borderpad=0.3)"),
], "Figure S2")

print("\ndone")
