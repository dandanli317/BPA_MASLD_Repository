#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""42_fix_curation_arithmetic.py

Table S1 does not add up.  Evidence:

  * Table S1B has 36 rows (heading: "Step 1 (n = 36)")            -> ok
  * Table S1C has  1 row  (heading: "Step 2 (n = 1)")             -> ok
  * Table S1D has 36 rows (heading: "Step 3, Criteria a-d (n = 25)")  <- 36 != 25
  * S1D's own criterion counts are 7 + 8 + 16 + 5 = 36            <- 36, not 25
  * the summary sentence quotes those same four counts but says "25 excluded"
  * 19 + 36 + 1 + 36 = 92 genes, but the intersection has 81
  * exactly 11 of the 19 curated genes (S1A) are absent from the 81-gene
    intersection - and Table S2 is titled "Literature Support for 11 Curated
    Genes Not in CTD NAFLD API"
  * the manuscript already states "Eight of the 19 curated genes are directly
    present in the CTD mathematical intersection; the remaining 11 are ..."

So the correct partition is 81 = 36 (step 1) + 1 (step 2) + 36 (step 3) + 8 kept,
and 19 curated = 8 from the intersection + 11 added from the literature.
"25" and "62 excluded" are arithmetically impossible; "36" and "73 excluded" are.

Run from the workspace root.
"""
import os
import re
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                    "..", "..", ".."))
SUPP = [os.path.join(BASE, "CBI_submission", "supplementary", "supplementary_materials.html"),
        os.path.join(BASE, "TAP_submission", "supplementary", "supplementary_materials.html")]
MSS = [os.path.join(BASE, "CBI_submission", "manuscript", "CBI_manuscript.html"),
       os.path.join(BASE, "TAP_submission", "manuscript", "TAP_manuscript_trimmed.html")]

LIT11 = ["ACACA", "AKT1", "BCL2", "CASP3", "CRP", "FASN", "GCK", "IL6",
         "SCD", "SOD2", "TP53"]

SUPP_EDITS = [
    ("19 genes retained, 62 excluded.",
     "8 genes of the intersection were retained and 73 were excluded; because only "
     "8 of the 81 intersection genes survived curation, 11 further BPA-associated "
     "genes that are absent from the CTD NAFLD set were added from the literature "
     "(Table S2), giving the 19 curated genes analysed here.",
     "S1 intro sentence"),

    ("<h3>Table S1A. Retained Genes (n = 19)</h3>",
     "<h3>Table S1A. Curated Genes (n = 19: 8 retained from the intersection + 11 "
     "added from the literature)</h3>",
     "S1A heading"),

    ("<h3>Table S1D. Excluded Genes \u2014 Step 3, Criteria a-d (n = 25)</h3>",
     "<h3>Table S1D. Excluded Genes \u2014 Step 3, Criteria a-d (n = 36)</h3>",
     "S1D heading 25 -> 36"),

    ("Step 3: 25 excluded by criteria a-d (7 non-hepatic specificity, 8 functional "
     "redundancy, 16 insufficient MASLD evidence, 5 primary disease outside MASLD). "
     "19 genes retained for network toxicology analysis.",
     "Step 3: 36 excluded by criteria a-d (7 non-hepatic specificity, 8 functional "
     "redundancy, 16 insufficient MASLD evidence, 5 primary disease outside MASLD). "
     "This leaves 8 of the 81 intersection genes; 11 further BPA-associated genes "
     "absent from the CTD NAFLD set were added from the literature (Table S2), "
     "giving the 19 curated genes analysed here. In total 73 of the 81 intersection "
     "genes were excluded.",
     "S1 summary paragraph"),
]

MSS_EDITS = [
    ("From the 44 qualifying genes, the final set of 19 genes was selected to ensure "
     "balanced representation across all four pathogenic processes.",
     "From the 44 qualifying genes, 36 were removed by the exclusion criteria below, "
     "leaving 8; to ensure balanced representation across all four pathogenic "
     "processes, 11 further BPA-associated genes that are absent from the CTD NAFLD "
     "set were then added from the literature (Supplementary Table S2), giving the "
     "19 curated genes analysed here.",
     "final-selection sentence"),

    ("The stepwise attrition: 81 (candidate pool) \u2192 45 (\u22651 peer-reviewed "
     "mechanistic study) \u2192 44 (STRING representation) \u2192 19 (after exclusion "
     "criteria).",
     "The stepwise attrition: 81 (candidate pool) \u2192 45 (\u22651 peer-reviewed "
     "mechanistic study) \u2192 44 (STRING representation) \u2192 8 (after exclusion "
     "criteria) \u2192 19 curated genes (8 from the intersection + 11 literature-added).",
     "attrition chain"),

    ("The supporting literature for each of the 19 final curated genes is documented "
     "in Supplementary Table S2.",
     "The literature support for the 11 curated genes that are absent from the CTD "
     "NAFLD set is documented in Supplementary Table S2.",
     "Table S2 pointer"),
]


def patch(path, edits, extra=None):
    h = open(path, encoding="utf-8").read()
    print("--", os.path.relpath(path, BASE))
    for old, new, label in edits:
        n = h.count(old)
        print("   %-28s occurrences: %d" % (label, n))
        assert n == 1, (path, label, n)
        h = h.replace(old, new)
    if extra:
        h, k = extra(h)
        print("   %-28s applied: %d" % ("literature-row statuses", k))
    open(path, "w", encoding="utf-8", newline="").write(h)


def mark_lit11(h):
    pat = (r"(<tr><td>(?:%s)</td><td>[^<]*</td><td>[^<]*</td>)<td>Retained</td>"
           % "|".join(LIT11))
    return re.subn(pat, r"\1<td>Retained (literature)</td>", h)


for p in SUPP:
    patch(p, SUPP_EDITS, extra=mark_lit11)
for p in MSS:
    patch(p, MSS_EDITS)

print()
print("--- verification ---")
h = open(SUPP[0], encoding="utf-8").read()
print("  'n = 25' remaining           :", h.count("n = 25"))
print("  '62 excluded' remaining      :", h.count("62 excluded"))
print("  'n = 36' in S1D              :", "Criteria a-d (n = 36)" in h)
print("  'Retained (literature)' rows :", h.count("Retained (literature)"))
m = open(MSS[0], encoding="utf-8").read()
print("  '19 (after exclusion' gone   :", m.count("19 (after exclusion") == 0)
print("  '8 (after exclusion criteria)':", m.count("8 (after exclusion criteria)"))
