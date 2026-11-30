#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""164_letters_top_left.py -- every panel letter at the top-left, as in Figure 4.

Figure 4 already draws its letters with

    ax.set_title("A", fontsize=11, fontweight="bold", loc="left")

which puts a bold letter at the left edge above the axes.  Figures 3, 6 and S3 were still
centred, so their letters sat in the middle of the panel top.  This script normalises them to
the Figure 4 convention; the other figures (5, S4, S5, S2) already use loc="left".
"""

import io
import os
import re
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = r"D:\DSH Desktop\BPA与MASLD"
FA = os.path.join(BASE, "CBI_submission", "scripts", "figure_audit")


def patch(path, label):
    s = open(path, encoding="utf-8").read()
    before = s

    # 1. every set_title that does not already say loc= gets loc="left"
    def fix(m):
        call = m.group(0)
        if "loc=" in call:
            return call
        return call[:-1] + ', loc="left")'

    s = re.sub(r"ax\.set_title\([^()]*\)", fix, s)
    s = re.sub(r"axC\.set_title\([^()]*\)", fix, s)

    if s != before:
        open(path, "w", encoding="utf-8", newline="").write(s)
        print("  %-46s patched" % label)
    else:
        print("  %-46s already left-aligned" % label)


print("panel letter alignment")
patch(os.path.join(FA, "02_fix_figure3_enrichment.py"), "Figure 3 (02_...)")
patch(os.path.join(FA, "07_move_fig6_panelD_to_supplementary.py"), "Figure 6 / S3 (07_...)")

# report the resulting calls
for name in ("02_fix_figure3_enrichment.py", "07_move_fig6_panelD_to_supplementary.py",
             "162_figure4_ribbon.py", "13_fix_figureS3_virtual_screening.py"):
    p = os.path.join(FA, name)
    print("\n%s" % name)
    for i, line in enumerate(open(p, encoding="utf-8").read().splitlines(), 1):
        if "set_title(" in line:
            print("  %4d  %s" % (i, line.strip()[:118]))
