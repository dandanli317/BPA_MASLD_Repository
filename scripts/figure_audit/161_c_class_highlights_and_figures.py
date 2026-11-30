#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""161_c_class_highlights_and_figures.py -- highlights, Figure 1 and the graphical abstract.

All three still carried the H11 claim.  Elsevier limits a highlight to 85 characters, so each
line below is measured before it is written.
"""

import io
import os
import re
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = r"D:\DSH Desktop\BPA与MASLD"

# ------------------------------------------------------------------ highlights
HIGHLIGHTS = [
    "Validated docking, a co-crystal and 50 ns MD converge on the PPARG Cys285/\u03a9 pocket",
    "The H11 sub-pocket pose is an artefact of a search box between two crystal ligands",
    "Re-docking separates a valid protocol (1.56 \u00c5) from an invalid one",
    "81 CTD genes curated to 19 MASLD targets: 8 intersection + 11 literature",
    "Two human cohorts support the lipogenic module; the inflammatory module is mixed",
]
print("highlights (limit 85 characters)")
bad = False
for h in HIGHLIGHTS:
    n = len(h)
    print("  %3d  %s%s" % (n, h, "" if n <= 85 else "   <-- TOO LONG"))
    bad = bad or n > 85
if bad:
    raise SystemExit("a highlight exceeds 85 characters")

HL = os.path.join(BASE, "CBI_submission", "CBI_Highlights.md")
open(HL, "w", encoding="utf-8", newline="\n").write(
    "# Highlights\n\n" + "\n".join("- " + h for h in HIGHLIGHTS) + "\n")
print("  wrote CBI_Highlights.md")

# ------------------------------------------------------------------ Figure 1 labels
FIG1 = os.path.join(BASE, "CBI_submission", "scripts", "figure_audit",
                    "01_fix_figures_1_2.py")
s = open(FIG1, encoding="utf-8").read()
pairs = [
    ("subtitle='Docked pose: H11 sub-pocket', subtitle_fontsize=7.0)",
     "subtitle='Validated pose: Cys285/\u03a9 region', subtitle_fontsize=7.0)"),
    ("'Docking: dG = -6.04 kcal/mol'", "'Docking: dG = -6.79 kcal/mol'"),
]
for old, new in pairs:
    if new in s:
        continue
    if s.count(old) == 1:
        s = s.replace(old, new)
        print("  Figure 1 label: %s" % new[:52])
open(FIG1, "w", encoding="utf-8", newline="").write(s)

# ------------------------------------------------------------------ graphical abstract
GA = os.path.join(BASE, "CBI_submission", "scripts", "pbc_correction",
                  "13_gen_graphical_abstract.py")
s = open(GA, encoding="utf-8").read()
if '"H11 sub-pocket, THR447/GLU448"' in s:
    s = s.replace('"H11 sub-pocket, THR447/GLU448"', '"Cys285/\u03a9 pocket, 0.6 \u00c5 to crystal"')
    print("  Graphical abstract label: Cys285/\u03a9 pocket")
open(GA, "w", encoding="utf-8", newline="").write(s)

# ------------------------------------------------------------------ Figure 1 caption
MSS = [os.path.join(BASE, "CBI_submission", "manuscript", "CBI_manuscript.html"),
       os.path.join(BASE, "TAP_submission", "manuscript", "TAP_manuscript_trimmed.html")]
OLD = ("Pathway 1 (left): BPA occupies the PPARG H11 sub-pocket (docking-verified, solid arrow)")
NEW = ("Pathway 1 (left): BPA occupies the PPARG Cys285/\u03a9 pocket, the region recovered by "
       "validated docking and by the bisphenol co-crystal structure (solid arrow), while the "
       "H11 pose obtained with the original grid is an artefact of the search box")
for p in MSS:
    s = open(p, encoding="utf-8").read()
    if NEW in s:
        print("  caption already updated in %s" % os.path.basename(p))
        continue
    if s.count(OLD) == 1:
        s = s.replace(OLD, NEW)
        open(p, "w", encoding="utf-8", newline="").write(s)
        print("  Figure 1 caption updated in %s" % os.path.basename(p))
    else:
        print("  !! caption anchor count %d in %s" % (s.count(OLD), os.path.basename(p)))
