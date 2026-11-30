# -*- coding: utf-8 -*-
"""128_fix_tap_citation_and_figures.py

Two leftovers from the B-class edits:

1. The section 2.6 paragraphs copied from the CBI edition carry the numeric citation [27]
   into the TAP edition, which cites in author-year form.
2. The regenerated figures drifted out of byte equality between the two editions.
"""

import io
import os
import re
import shutil
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = r"D:\DSH Desktop\BPA与MASLD"
TAP = os.path.join(BASE, "TAP_submission", "manuscript", "TAP_manuscript_trimmed.html")

s = open(TAP, encoding="utf-8").read()
for old, new in (
    ("(GEO) [27] were analyzed", "(GEO) (Barrett et al., 2013) were analyzed"),
    ("Gene Expression Omnibus (GEO) [27]", "Gene Expression Omnibus (GEO) (Barrett et al., 2013)"),
):
    if new in s:
        continue
    if s.count(old) == 1:
        s = s.replace(old, new)
        print("TAP: citation converted -> %s" % new[:45])
open(TAP, "w", encoding="utf-8", newline="").write(s)
print("remaining bracketed citations in TAP: %s" % re.findall(r"\[\d+\]", s))

# figures: make TAP identical to CBI for every delivered file
src = os.path.join(BASE, "CBI_submission", "figures")
dst = os.path.join(BASE, "TAP_submission", "figures")
n = 0
for f in sorted(os.listdir(src)):
    if not f.lower().endswith((".png", ".tif", ".tiff", ".pdf")):
        continue
    sp, dp = os.path.join(src, f), os.path.join(dst, f)
    if not os.path.exists(dp) or open(sp, "rb").read() != open(dp, "rb").read():
        shutil.copy2(sp, dp)
        n += 1
print("figure files synchronised: %d" % n)
