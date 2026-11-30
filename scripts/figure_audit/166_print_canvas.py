#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""166_print_canvas.py -- re-lay the five wide-canvas figures onto a print-width canvas.

Why: the panel letters are 11 pt everywhere, but five figures were drawn on 343-381 mm canvases
while Figure 5, S4 and S5 use 180 mm.  The .docx places every figure at the same width, so the
wide figures were scaled down and their letters (and body text) printed 2x smaller than in the
narrow ones -- measured 4.0 pt against 8.7 pt.

Fix: set each canvas to 180 mm wide, keeping the aspect ratio and the font sizes.  Text then
prints at its designed size in every figure, so the letters are equal by construction and the
body text comes back above the 5 pt floor of the journal.
"""

import io
import os
import re
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = r"D:\DSH Desktop\BPA与MASLD"
FA = os.path.join(BASE, "CBI_submission", "scripts", "figure_audit")

TARGET_MM = 180.0

# (file, old figsize, label)   -- new width always TARGET_MM, height keeps the aspect ratio
JOBS = [
    (os.path.join(FA, "02_fix_figure3_enrichment.py"), "(15, 7)", 15.0, 7.0, "Figure 3"),
    (os.path.join(FA, "162_figure4_ribbon.py"), "(15.0, 9.6)", 15.0, 9.6, "Figure 4"),
    (os.path.join(FA, "07_move_fig6_panelD_to_supplementary.py"), "(13.5, 10.5)", 13.5, 10.5,
     "Figure 6 / S3"),
    (os.path.join(FA, "13_fix_figureS3_virtual_screening.py"), "(15, 5.6)", 15.0, 5.6,
     "Figure S2"),
]

for path, old, w_in, h_in, label in JOBS:
    s = open(path, encoding="utf-8").read()
    new_w = TARGET_MM / 25.4
    new_h = h_in * new_w / w_in
    new = "(%.2f, %.2f)" % (new_w, new_h)
    n = s.count("figsize=" + old)
    if n == 0:
        print("  %-16s figsize %s not found (already re-laid?)" % (label, old))
        continue
    s = s.replace("figsize=" + old, "figsize=" + new)
    open(path, "w", encoding="utf-8", newline="").write(s)
    print("  %-16s figsize %s -> %s   (%d occurrence(s), %.0f x %.0f mm)"
          % (label, old, new, n, TARGET_MM, new_h * 25.4))

print("\ncanvas widths now used by the generators")
CHECK = [os.path.join(FA, f) for f in
         ("02_fix_figure3_enrichment.py", "162_figure4_ribbon.py",
          "07_move_fig6_panelD_to_supplementary.py",
          "13_fix_figureS3_virtual_screening.py", "165_regen_figureS5.py")]
CHECK.append(os.path.join(BASE, "CBI_submission", "scripts", "md50", "50_md50_figures.py"))
for path in CHECK:
    s = open(path, encoding="utf-8").read()
    for m in re.finditer(r"figsize=\(([^)]*)\)", s):
        print("  %-46s %s" % (os.path.basename(path), m.group(1)))
