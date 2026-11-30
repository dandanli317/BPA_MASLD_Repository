#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""122_b2_text_edits.py -- put the re-analysed statistics into the text.

Section 2.6 now describes the analysis that was actually run (labels from the GEO series
matrices, log2(TPM+1) and log2(CPM+1), Benjamini-Hochberg across the 19 genes, label
permutation of the same statistic). Section 3.10 quotes the re-analysed values, and the two
inconsistencies the reviewers found are gone: the IL6 fold change that came from analysing
raw counts (-4.16) and the statement that IL1B was unchanged.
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
MSS = [os.path.join(BASE, "CBI_submission", "manuscript", "CBI_manuscript.html"),
       os.path.join(BASE, "TAP_submission", "manuscript", "TAP_manuscript_trimmed.html")]

NEW_135 = ("GSE135251 (n = 216). Nine of the 19 curated genes showed significant differential "
           "expression at nominal p &lt; 0.05, and eight retained significance after "
           "Benjamini-Hochberg control across the 19 genes. Pathway 1 lipogenic genes were "
           "consistently and strongly upregulated: FASN (Log\u2082FC = +2.58, p = 3.6 \u00d7 "
           "10\u207b\u2077), SCD (Log\u2082FC = +2.59, p = 6.8 \u00d7 10\u207b\u2077), GCK "
           "(Log\u2082FC = +1.79, p = 6.0 \u00d7 10\u207b\u2075), SREBF1 (Log\u2082FC = +1.16, "
           "p = 1.6 \u00d7 10\u207b\u2074) and AKT1 (Log\u2082FC = +0.59, p = 2.7 \u00d7 "
           "10\u207b\u2075). TP53 (Log\u2082FC = +0.32, p = 0.019) and CASP3 (Log\u2082FC = "
           "+0.40, p = 0.0021) were also upregulated, whereas PPARA was not significantly "
           "changed (Log\u2082FC = +0.10, p = 0.16). These results support the predicted "
           "activation of the PPARG\u2013AMPK\u2013SREBF1 lipogenic axis (Pathway 1) in human "
           "MASLD tissue. The inflammatory module moved in the direction opposite to that "
           "predicted by Pathway 2: IL6 was significantly downregulated (Log\u2082FC = "
           "\u22120.33, p = 4.0 \u00d7 10\u207b\u2074) and so was IL1B (Log\u2082FC = "
           "\u22120.37, p = 0.040, not significant after correction), while CRP (Log\u2082FC = "
           "\u22120.82, p = 0.18) and TNF were uninformative. PPARG itself was not "
           "significantly altered (Log\u2082FC = \u22120.16, p = 0.16), consistent with its role "
           "as a ligand-activated nuclear receptor whose transcriptional activity is regulated "
           "primarily by ligand binding rather than expression level. ")

NEW_130 = ("GSE130970 (n = 78). Seven of the 19 curated genes showed significant differential "
           "expression at nominal p &lt; 0.05, and four retained significance after correction "
           "(TNF, IL1B, CRP and CASP3). Pathway 1 genes FASN (Log\u2082FC = +1.10, p = 0.017), "
           "SCD (Log\u2082FC = +1.02, p = 0.024) and ACACA (Log\u2082FC = +0.51, p = 0.047) were "
           "upregulated but did not survive correction (FDR 0.064, 0.077 and 0.13), while the "
           "inflammatory mediators TNF (Log\u2082FC = +0.51, p = 0.0013), IL1B (Log\u2082FC = "
           "+0.64, p = 0.0036), CRP (Log\u2082FC = +2.39, p = 0.0034) and CASP3 (Log\u2082FC = "
           "+0.35, p = 0.0078) were significantly elevated and did. ")

OLD_26_START = "Statistical analysis. Group comparisons"
NEW_26 = ("Statistical analysis. Control and case labels were recovered from the GEO series "
          "matrices using the rules recorded in the deposited pipeline metadata (GSE130970, "
          "NAFLD Activity Score = 0; GSE135251, disease = Control), and the label vectors are "
          "deposited with the analysis. GSE130970 values are deposited as TPM and were analysed "
          "as log2(TPM + 1); the GSE135251 matrix is a raw count matrix (library sizes "
          "21.6-61.9 million reads, a 2.9-fold range) and was converted to counts per million "
          "and then log2(CPM + 1) before testing. Genes were compared with a two-sided "
          "Mann-Whitney U test (asymptotic, with continuity correction and ties pooled), the "
          "effect size is reported as a rank-biserial correlation, and multiplicity was "
          "controlled with Benjamini-Hochberg across the 19 genes within each cohort. The "
          "reported permutation p values come from 2,000 random relabellings of the same "
          "statistic on the same values, with p = (b + 1)/(m + 1) so that no p of zero is "
          "reported. Scripts, label vectors and the per-gene results are deposited.")


def patch(path, label):
    s = open(path, encoding="utf-8").read()
    orig = s
    done = []

    m = re.search(r"GSE135251 \(n = 216\)\..*?(?=GSE130970 \(n = 78\)\. Seven of the 19)", s, re.S)
    if m and "eight retained significance" not in s:
        s = s[:m.start()] + NEW_135 + s[m.end():]
        done.append("3.10 GSE135251")

    m = re.search(r"GSE130970 \(n = 78\)\. Seven of the 19.*?(?=NAS-stratified analysis)", s, re.S)
    if m and "did not survive correction (FDR 0.064" not in s:
        s = s[:m.start()] + NEW_130 + s[m.end():]
        done.append("3.10 GSE130970")

    pairs = [
        ("(IL1B: Log\u2082FC = \u22120.76; CRP: Log\u2082FC = \u22121.26; IL6: Log\u2082FC = "
         "\u22124.16, p = 0.0005)",
         "(IL1B: Log\u2082FC = \u22120.37, p = 0.040; CRP: Log\u2082FC = \u22120.82, "
         "p = 0.18; IL6: Log\u2082FC = \u22120.33, p = 4.0 \u00d7 10\u207b\u2074)"),
        ("(TNF: zero counts in both groups; IL1B: Log\u2082FC = \u22120.76, p = 0.0758; CRP: "
         "Log\u2082FC = \u22121.26, p = 0.2071)",
         "(TNF not quantifiable in this matrix; IL1B: Log\u2082FC = \u22120.37, p = 0.040; "
         "CRP: Log\u2082FC = \u22120.82, p = 0.18)"),
        ("were not detectable (TNF: zero counts) or directionally opposite",
         "were not quantifiable (TNF) or directionally opposite"),
        ("not supported by the larger, more balanced GSE135251 cohort",
         "not supported by the larger GSE135251 cohort"),
        ("but IL6 was significantly downregulated (Log\u2082FC = \u22124.16, p = 0.0005), and "
         "TNF, IL1B, and CRP showed no significant changes",
         "but IL6 was significantly downregulated (Log\u2082FC = \u22120.33, p = 4.0 \u00d7 "
         "10\u207b\u2074), IL1B was also down (Log\u2082FC = \u22120.37, p = 0.040), and CRP "
         "showed no significant change"),
    ]
    for old, new in pairs:
        if new in s:
            continue
        if s.count(old) == 1:
            s = s.replace(old, new)
            done.append("fragment")

    if NEW_26 not in s:
        m = re.search(r"(?s)<h3>2\.6[^<]*</h3>\s*<p[^>]*>\s*Statistical analysis\..*?</p>", s)
        if m:
            head = re.match(r"(?s)<h3>2\.6[^<]*</h3>\s*<p[^>]*>", m.group(0)).group(0)
            s = s[:m.start()] + head + NEW_26 + "</p>" + s[m.end():]
            done.append("2.6")

    open(path, "w", encoding="utf-8", newline="").write(s)
    print("   %-28s %s" % (label, ", ".join(done) if done else "nothing to do"))
    if s == orig:
        print("      (no change)")


print("text edits")
for p in MSS:
    patch(p, os.path.basename(p))
