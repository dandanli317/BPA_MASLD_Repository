# -*- coding: utf-8 -*-
"""136_update_figureS3_caption.py -- the NAS figure caption needs the corrected statistics."""

import io
import os
import re
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = r"D:\DSH Desktop\BPA与MASLD"
SUPPS = [os.path.join(BASE, "CBI_submission", "supplementary", "supplementary_materials.html"),
         os.path.join(BASE, "TAP_submission", "supplementary", "supplementary_materials.html")]

OLD = ("Kruskal-Wallis p-values are given in the panel legends: for the inflammatory mediators, "
       "TNF p = 0.0074 and IL1B p = 0.0002 indicate a severity-dependent increase, whereas CRP "
       "did not reach significance in the omnibus test (p = 0.431) despite higher mean expression "
       "in every NAS stratum than in controls.")
NEW = ("Kruskal-Wallis p-values are given in the panel legends and were corrected across the 19 "
       "genes with Benjamini-Hochberg: IL1B (p = 0.0002, q = 0.0038), TNF (p = 0.0074, "
       "q = 0.0469) and SREBF1 (p = 0.0067, q = 0.0469) show a severity-dependent increase, "
       "whereas CRP did not reach significance in the omnibus test (p = 0.431) despite higher "
       "mean expression in every NAS stratum than in controls.")

for p in SUPPS:
    s = open(p, encoding="utf-8").read()
    if NEW in s:
        print("   %-28s already updated" % os.path.basename(p))
        continue
    if s.count(OLD) == 1:
        s = s.replace(OLD, NEW)
        open(p, "w", encoding="utf-8", newline="").write(s)
        print("   %-28s Figure S3 caption updated" % os.path.basename(p))
    else:
        print("   %-28s anchor count %d" % (os.path.basename(p), s.count(OLD)))
