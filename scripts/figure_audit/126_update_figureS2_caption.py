#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""126_update_figureS2_caption.py -- caption for the regenerated Figure S2.

The figure now uses the declared seed-range criterion (22 converged, 6 not) and panel C
reports both descriptor associations quoted in section 3.9.
"""

import io
import os
import re
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

BASE = r"D:\DSH Desktop\BPA与MASLD"
SUPPS = [os.path.join(BASE, "CBI_submission", "supplementary", "supplementary_materials.html"),
         os.path.join(BASE, "TAP_submission", "supplementary", "supplementary_materials.html")]

NEW = ('<p class="fig-cap"><strong>Figure S2.</strong> Virtual screening of 28 BPA structural '
       'analogs against PPARG (AutoDock Vina, 5 independent seeds per compound, 140 dockings). '
       '(A) Multi-seed mean binding energies ranked by mean, with SD whiskers. Convergence was '
       'judged by the range across the five seeds, with a threshold of '
       '&lt;= 1.0 kcal/mol fixed before the energies were inspected; the six compounds that '
       'exceeded it (3-Cl-BPA, BPAF, 3-Br-BPA, 3,5-diCl-BPA, BPB, TMBPA; seed ranges '
       '1.0-17.6 kcal/mol, with positive energies in some seeds for BPB and TMBPA) are drawn '
       'hatched and grey, and their whiskers are clipped at the axis. The 22 converged analogs '
       'span 1.73 kcal/mol, shown as the shaded band. (B) Category-level means computed from '
       'the converged compounds only; the italic numbers give how many compounds each category '
       'contributes and how many were excluded as non-converged. The grey band marks the '
       '&plusmn;2 kcal/mol standard error of the AutoDock Vina scoring function, within which '
       'every category mean lies. (C) Mean binding energy against molecular weight for the '
       'converged compounds (Pearson r = +0.02) with the fitted line; the same panel reports '
       'the association with topological polar surface area (Spearman rho = &minus;0.66, '
       'p = 0.001), which is discussed in Section 3.9. <strong>Important caveat:</strong> the '
       'rank order should not be read as a prediction of relative binding potency. All converged '
       'analogs lie within the scoring-function error of one another, the five seeds probe '
       'search variability rather than experimental uncertainty, and no structure-activity '
       'relationship can be extracted from this set.</p>')

for p in SUPPS:
    s = open(p, encoding="utf-8").read()
    m = re.search(r"(?s)<p class=\"fig-cap\"><strong>Figure S2\.</strong>.*?</p>", s)
    if not m:
        print("   !! caption not found in %s" % os.path.basename(p))
        continue
    if "seed ranges 1.0-17.6" in m.group(0):
        print("   %-28s already updated" % os.path.basename(p))
        continue
    s = s[:m.start()] + NEW + s[m.end():]
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("   %-28s caption updated" % os.path.basename(p))
