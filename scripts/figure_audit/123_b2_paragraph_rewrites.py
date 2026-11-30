#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""123_b2_paragraph_rewrites.py -- the three paragraph-level rewrites script 122 could not
locate because the anchors sit inside inline markup.

  * 2.6 first paragraph: the analysis as actually run (labels from the series matrices,
    log2(TPM+1) and log2(CPM+1), BH across the 19 genes, label permutation, effect size);
  * 3.10 GSE135251 paragraph;
  * 3.10 GSE130970 paragraph (the NAS-stratified sentence that follows is preserved).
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

P26 = ("Two independent publicly available RNA-Seq datasets from the Gene Expression Omnibus "
       "(GEO) [27] were analyzed. <strong>GSE135251</strong> (Govaere et al. 2020) contains "
       "liver biopsy RNA-Seq data from 216 individuals (10 controls, 206 MASLD patients). "
       "<strong>GSE130970</strong> (Hoang et al. 2019) contains liver biopsy RNA-Seq data from "
       "78 individuals (4 controls, 74 MASLD patients). For both datasets the control and case "
       "labels were recovered from the GEO series matrices using the rules recorded in the "
       "deposited pipeline metadata (GSE130970, NAFLD Activity Score = 0; GSE135251, "
       "disease = Control), and the resulting label vectors are deposited with the analysis. "
       "GSE130970 values were analysed as log2(TPM + 1); the GSE135251 matrix is a raw count "
       "matrix (library sizes 21.6-61.9 million reads, a 2.9-fold range) and was converted to "
       "counts per million and then log2(CPM + 1) before testing. The deposited GSE135251 "
       "matrix could not be used for three of the 19 genes: ACACA and TNF are all zero across "
       "the 216 libraries and SOD2 is absent from its gene annotation, so those three are "
       "reported as not determined for this cohort and are excluded from its concordance "
       "analysis. For each gene, differential expression between MASLD and control liver was "
       "assessed with a two-sided Mann-Whitney <em>U</em> test (asymptotic, continuity "
       "corrected, ties pooled), the effect size is reported as a rank-biserial correlation, "
       "and multiplicity was controlled with Benjamini-Hochberg across the 19 genes within each "
       "cohort; nominal p &lt; 0.05 and FDR &lt; 0.05 are reported separately. The permutation p "
       "values come from 2,000 random relabellings of the same statistic, with "
       "p = (b + 1)/(m + 1).")

P135 = ("<strong>GSE135251 (n = 216).</strong> Nine of the 19 curated genes showed significant "
        "differential expression at nominal p &lt; 0.05, and eight retained significance after "
        "Benjamini-Hochberg control across the 19 genes. Pathway 1 lipogenic genes were "
        "consistently and strongly upregulated: FASN (Log\u2082FC = +2.58, p = 3.6 \u00d7 "
        "10\u207b\u2077), SCD (Log\u2082FC = +2.59, p = 6.8 \u00d7 10\u207b\u2077), GCK "
        "(Log\u2082FC = +1.79, p = 6.0 \u00d7 10\u207b\u2075), SREBF1 (Log\u2082FC = +1.16, "
        "p = 1.6 \u00d7 10\u207b\u2074) and AKT1 (Log\u2082FC = +0.59, p = 2.7 \u00d7 "
        "10\u207b\u2075). TP53 (Log\u2082FC = +0.32, p = 0.019) and CASP3 (Log\u2082FC = "
        "+0.40, p = 0.0021) were also upregulated, whereas PPARA was not significantly changed "
        "(Log\u2082FC = +0.10, p = 0.16). These results support the predicted activation of the "
        "PPARG\u2013AMPK\u2013SREBF1 lipogenic axis (Pathway 1) in human MASLD tissue. The "
        "inflammatory module moved in the direction opposite to that predicted by Pathway 2: "
        "IL6 was significantly downregulated (Log\u2082FC = \u22120.33, p = 4.0 \u00d7 "
        "10\u207b\u2074) and IL1B was also down (Log\u2082FC = \u22120.37, p = 0.040, not "
        "significant after correction), while CRP showed no significant change (Log\u2082FC = "
        "\u22120.82, p = 0.18) and TNF could not be quantified. ")

P130 = ("<strong>GSE130970 (n = 78).</strong> Seven of the 19 curated genes showed significant "
        "differential expression at nominal p &lt; 0.05, and four retained significance after "
        "correction (TNF, IL1B, CRP and CASP3). Pathway 1 genes FASN (Log\u2082FC = +1.10, "
        "p = 0.017), SCD (Log\u2082FC = +1.02, p = 0.024) and ACACA (Log\u2082FC = +0.51, "
        "p = 0.047) were upregulated but did not survive correction (FDR 0.064, 0.077 and "
        "0.13), whereas the inflammatory mediators TNF (Log\u2082FC = +0.51, p = 0.0013), IL1B "
        "(Log\u2082FC = +0.64, p = 0.0036), CRP (Log\u2082FC = +2.39, p = 0.0034) and CASP3 "
        "(Log\u2082FC = +0.35, p = 0.0078) were significantly elevated and did. ")


def patch(path, label):
    s = open(path, encoding="utf-8").read()
    done = []

    m = re.search(r"(?s)(<h3>2\.6[^<]*</h3>\s*<p class=\"no-indent\">\s*)(.*?)(\s*</p>)", s)
    if m and "the resulting label vectors are deposited" not in s:
        s = s[:m.start(2)] + P26 + s[m.end(2):]
        done.append("2.6")

    m = re.search(r"(?s)<strong>GSE135251 \(n = 216\)\.</strong>.*?(?=PPARG itself was not "
                  r"significantly altered)", s)
    if m and "eight retained significance" not in s:
        s = s[:m.start()] + P135 + s[m.end():]
        done.append("3.10/GSE135251")

    m = re.search(r"(?s)<strong>GSE130970 \(n = 78\)\.</strong>.*?(?=NAS-stratified analysis)", s)
    if m and "did not survive correction (FDR 0.064" not in s:
        s = s[:m.start()] + P130 + s[m.end():]
        done.append("3.10/GSE130970")

    s = s.replace("PPARG itself was not significantly altered (Log\u2082FC = \u22120.05, "
                  "p = 0.5105), consistent with its role as a ligand-activated nuclear receptor "
                  "whose transcriptional activity is regulated primarily by ligand binding rather "
                  "than expression level.",
                  "PPARG itself was not significantly altered (Log\u2082FC = \u22120.16, "
                  "p = 0.16), consistent with its role as a ligand-activated nuclear receptor "
                  "whose activity is regulated primarily by ligand binding rather than by "
                  "expression level.")

    open(path, "w", encoding="utf-8", newline="").write(s)
    print("   %-28s %s" % (label, ", ".join(done) if done else "nothing matched"))


print("paragraph rewrites")
for p in MSS:
    patch(p, os.path.basename(p))

CHK = open(MSS[0], encoding="utf-8").read()
for stale in ("+2.80", "+2.76", "+2.73", "\u22124.16", "\u22120.76", "\u22121.26", "+0.5105",
              "p &lt; 0.0001, p = 0.0001"):
    if stale in CHK:
        print("   still present: %s" % stale)
