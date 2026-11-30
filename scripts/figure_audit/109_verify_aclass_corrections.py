#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""109_verify_aclass_corrections.py -- confirm every A-class correction landed.

Checks both manuscript editions and the supplement for
  (a) the absence of each superseded statement, and
  (b) the presence of its corrected replacement, plus
  (c) the arithmetic of the numbers that were changed.
"""

import io
import os
import re
import sys
from math import comb

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

BASE = r"D:\DSH Desktop\BPA与MASLD"
FILES = {
    "CBI": os.path.join(BASE, "CBI_submission", "manuscript", "CBI_manuscript.html"),
    "TAP": os.path.join(BASE, "TAP_submission", "manuscript", "TAP_manuscript_trimmed.html"),
    "SUPP": os.path.join(BASE, "CBI_submission", "supplementary",
                         "supplementary_materials.html"),
}
TXT = {}
for k, p in FILES.items():
    TXT[k] = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", open(p, encoding="utf-8").read()))

MUST_BE_ABSENT = [
    "0.0286", "p \u2248 1.0", "100 ps NVT trajectory was available",
    "well-balanced", "(helices H11: residues 438\u2013458)",
    "9 polar (50%) and 7 hydrophobic",
    "four of the ten top-ranked terms", "rank 24 vs. 19", "rank 14 vs. 16",
    "exchanges between the H11 site",
    "any heavy-atom pair &lt; 3.5 \u00c5",
    "8.6 % of the run",
    "being at the N-terminus",
    "meta-analyses reporting pooled odds ratios",
    "is not used to support any conclusion",
    "exceeds the 92-gene MASLD set",
    "less than expected by random chance",
]
MUST_BE_PRESENT = [
    "4.3 \u00d7 10\u207b\u00b9\u2070",
    "1.4 \u00d7 10\u207b\u2076",
    "three of the ten top-ranked terms",
    "rank 23 vs. 19", "rank 13 vs. 16",
    "leaves it within about 4 ns",
    "used only as an apo reference for local structural rigidity",
    "on the H11 face (residues 434\u2013448)",
    "of which 9 are polar (50 %), 7 are hydrophobic, and 2 fall into neither class",
    "minimum BPA\u2013protein heavy-atom distance \u2264 4 \u00c5",
    "8.6 % of all frames",
    "occurring at residue 243",
    "TP53 (Log\u2082FC = +0.32",
    "control-to-case ratio (1:20.6)",
    "third most significantly enriched pathway in the curated set",
    "with a mixed inflammatory picture (TNF up, IL6 down)",
    "the larger and histologically better-characterized cohort",
    "Because that test is uninformative in this setting",
]
fail = 0
for name, text in TXT.items():
    print("== %s" % name)
    for s in MUST_BE_ABSENT:
        if s in text:
            print("   STILL PRESENT: %s" % s)
            fail += 1
    for s in MUST_BE_PRESENT:
        if name == "SUPP" and s != "1.4 \u00d7 10\u207b\u2076":
            continue
        if s not in text:
            print("   MISSING: %s" % s)
            fail += 1
    print("   checked")

print()
print("arithmetic re-check")
print("  expected overlap 92 * 11663 / 20000 = %.1f genes" % (92 * 11663 / 20000))
print("  exact two-sided floor 2/C(78,4) = 2/%d = %.2e" % (comb(78, 4), 2 / comb(78, 4)))
print("  control:case ratios 10/206 = 1:%.1f ; 4/74 = 1:%.1f" % (206 / 10, 74 / 4))
print("  H11 identical in both editions: %s"
      % ("434\u2013448" in TXT["CBI"] and "434\u2013448" in TXT["TAP"]))
print("\n%s" % ("ALL A-CLASS CORRECTIONS VERIFIED" if fail == 0 else "%d PROBLEM(S)" % fail))
