#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""124_b2_discussion_fix.py -- the Discussion still repeats the old counts-based IL6 value."""

import io
import os
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

BASE = r"D:\DSH Desktop\BPA与MASLD"
MSS = [os.path.join(BASE, "CBI_submission", "manuscript", "CBI_manuscript.html"),
       os.path.join(BASE, "TAP_submission", "manuscript", "TAP_manuscript_trimmed.html")]

OLD = ("TNF showed zero counts in both groups, IL1B and CRP were not significantly altered, "
       "and IL6 was significantly downregulated (Log\u2082FC = \u22124.16, p = 0.0005).")
NEW = ("TNF could not be quantified, IL6 was significantly downregulated "
       "(Log\u2082FC = \u22120.33, p = 4.0 \u00d7 10\u207b\u2074), and IL1B was also down "
       "(Log\u2082FC = \u22120.37, p = 0.040) while CRP showed no significant change.")

for p in MSS:
    s = open(p, encoding="utf-8").read()
    if NEW in s:
        print("   %-28s already applied" % os.path.basename(p))
        continue
    if s.count(OLD) != 1:
        print("   %-28s anchor count %d" % (os.path.basename(p), s.count(OLD)))
        continue
    open(p, "w", encoding="utf-8", newline="").write(s.replace(OLD, NEW))
    print("   %-28s discussion corrected" % os.path.basename(p))

chk = open(MSS[0], encoding="utf-8").read()
print("\nremaining '\u22124.16': %d" % chk.count("\u22124.16"))
print("remaining 'zero counts in both groups': %d" % chk.count("zero counts in both groups"))
