#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""135_b4_multiplicity_and_reporting.py -- close the remaining reporting gaps.

Two reviewer points are still open and both are B-class (analysis, not wording):

  R2-m13  the NAS-stratified Kruskal-Wallis tests are quoted without any correction, and only
          the three inflammatory genes are mentioned even though the omnibus test is run for all
          19 genes.  Correcting across the 19 genes leaves IL1B (q = 0.0038), SREBF1 (q = 0.0469)
          and TNF (q = 0.0469) significant, and SREBF1 matters because it is a lipogenic gene.

  R2-M3   the text quotes unadjusted p values for the six pathways while the figures plot
          adjusted ones.  The adjusted value is added next to each unadjusted value so the two
          never have to be reconciled by the reader.
"""

import io
import os
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = r"D:\DSH Desktop\BPA与MASLD"
MSS = [os.path.join(BASE, "CBI_submission", "manuscript", "CBI_manuscript.html"),
       os.path.join(BASE, "TAP_submission", "manuscript", "TAP_manuscript_trimmed.html")]

# ------------------------------------------------------------------ 1. §3.3 adjusted values
ADJ = [
    ("Lipid and Atherosclerosis (p = 1.42 \u00d7 10\u207b\u00b9\u2075, 10 genes)",
     "Lipid and Atherosclerosis (p = 1.42 \u00d7 10\u207b\u00b9\u2075, p.adjust = 2.41 \u00d7 "
     "10\u207b\u00b9\u00b3, 10 genes)"),
    ("Non-alcoholic Fatty Liver Disease (p = 6.89 \u00d7 10\u207b\u00b9\u2075, 9 genes)",
     "Non-alcoholic Fatty Liver Disease (p = 6.89 \u00d7 10\u207b\u00b9\u2075, p.adjust = 5.86 "
     "\u00d7 10\u207b\u00b9\u00b3, 9 genes)"),
    ("AMPK signaling pathway (p = 1.11 \u00d7 10\u207b\u00b9\u00b9, 7 genes",
     "AMPK signaling pathway (p = 1.11 \u00d7 10\u207b\u00b9\u00b9, p.adjust = 6.31 \u00d7 "
     "10\u207b\u00b9\u2070, 7 genes"),
]

# ------------------------------------------------------------------ 2. §3.10 NAS paragraph
OLD_NAS = ("NAS-stratified analysis revealed a severity-dependent increase in mean expression for "
           "TNF and IL1B across histological categories (Kruskal-Wallis p = 0.0074 and "
           "p = 0.0002, respectively), consistent with the known role of inflammatory mediators "
           "in driving steatohepatitis progression. The corresponding omnibus trend for CRP did "
           "not reach significance (p = 0.431), even though each NAS stratum had a higher mean "
           "than the control group (Supplementary Figure S3).")
NEW_NAS = ("NAS-stratified analysis across histological categories was performed for all 19 genes "
           "with a Kruskal-Wallis test and Benjamini-Hochberg control across the 19 genes. Three "
           "genes showed a severity-dependent increase in mean expression: IL1B (p = 0.0002, "
           "q = 0.0038), TNF (p = 0.0074, q = 0.0469) and, notably, the lipogenic transcription "
           "factor SREBF1 (p = 0.0067, q = 0.0469). The inflammatory severity trend therefore "
           "survives correction, and it is accompanied by a severity trend in the lipogenic arm "
           "that is consistent with Pathway 1. The corresponding omnibus trend for CRP did not "
           "reach significance (p = 0.431), even though each NAS stratum had a higher mean than "
           "the control group (Supplementary Figure S3).")


def patch(path, label):
    s = open(path, encoding="utf-8").read()
    done = []
    for old, new in ADJ:
        if new in s:
            continue
        if s.count(old) == 1:
            s = s.replace(old, new)
            done.append("3.3")
    if NEW_NAS not in s and s.count(OLD_NAS) == 1:
        s = s.replace(OLD_NAS, NEW_NAS)
        done.append("3.10 NAS")
    open(path, "w", encoding="utf-8", newline="").write(s)
    print("   %-28s %s" % (label, ", ".join(sorted(set(done))) or "nothing to do"))


print("manuscripts")
for p in MSS:
    patch(p, os.path.basename(p))

# ------------------------------------------------------------------ 3. Table S1E note
SUPPS = [os.path.join(BASE, "CBI_submission", "supplementary", "supplementary_materials.html"),
         os.path.join(BASE, "TAP_submission", "supplementary", "supplementary_materials.html")]
OLD_F3NOTE = "Kruskal-Wallis"
for p in SUPPS:
    s = open(p, encoding="utf-8").read()
    print("   %-28s contains Kruskal-Wallis: %d" % (os.path.basename(p),
                                                    s.count(OLD_F3NOTE)))
