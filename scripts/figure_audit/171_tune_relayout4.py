#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""171_tune_relayout4.py -- last layout pass.

Figure S2 panel B: the five category names still touch each other at 180 mm; rotate them and
move the annotation that sits on top of the legend out of the way.
Figure 4: widen the gap between the two columns and move panel B's legend off the distance
label.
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


patch(os.path.join(FA, "13_fix_figureS3_virtual_screening.py"), [
    ("    ax.set_xticklabels(['Parent', 'Alkyl.', 'Halo.', 'Funct.', 'Single'],\n"
     "                      fontsize=7.5)",
     "    ax.set_xticklabels(['Parent', 'Alkyl.', 'Halo.', 'Funct.', 'Single'],\n"
     "                      fontsize=6.5, rotation=40, ha='right',\n"
     "                      rotation_mode='anchor')"),
    ("    ax.legend(handles=handles, loc='lower right', fontsize=6, framealpha=0.95)",
     "    ax.legend(handles=handles, loc='upper right', fontsize=5.6, framealpha=0.95,\n"
     "              borderpad=0.3, labelspacing=0.3)"),
    ("    ax.legend(fontsize=5.6, loc='lower left', framealpha=0.95, borderpad=0.3)",
     "    ax.legend(fontsize=5.6, loc='upper left', framealpha=0.95, borderpad=0.3)"),
], "Figure S2")

patch(os.path.join(FA, "162_figure4_ribbon.py"), [
    ("hspace=0.40, wspace=0.34", "hspace=0.40, wspace=0.42"),
    ("          fontsize=6.4, loc=\"lower left\", framealpha=0.95)",
     "          fontsize=6.0, loc=\"upper left\", framealpha=0.95, borderpad=0.3)"),
], "Figure 4")

print("\ndone")
