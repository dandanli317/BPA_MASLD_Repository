#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""132_text_after_restoration.py -- rewrite the passages that the restored genes change.

With ACACA, TNF and SOD2 back in the GSE135251 analysis the numbers move again:

    ACACA   +1.03   p = 2.3e-6   (FDR 1.4e-5)      newly significant
    TNF     +0.29   p = 0.0018   (FDR 0.0043)      newly significant, and up
    SOD2    -0.53   p = 0.025    (FDR 0.043)       newly significant, down
    GSE135251: 12 nominal, 11 survive FDR
    concordance: 11 concordant (58 %), 8 discordant, none unquantifiable
    concordantly significant in both cohorts: ACACA, CASP3, FASN, SCD, TNF

The inflammatory axis therefore reads as mixed rather than unsupported, and every place that
said "TNF could not be quantified" or "Pathway 2 is not supported" has to change with it.
"""

import io
import os
import re
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = r"D:\DSH Desktop\BPA与MASLD"
MSS = [os.path.join(BASE, "CBI_submission", "manuscript", "CBI_manuscript.html"),
       os.path.join(BASE, "TAP_submission", "manuscript", "TAP_manuscript_trimmed.html")]
SUPPS = [os.path.join(BASE, "CBI_submission", "supplementary", "supplementary_materials.html"),
         os.path.join(BASE, "TAP_submission", "supplementary", "supplementary_materials.html")]

# ---------------------------------------------------------------- 2.6 methods
OLD26 = (" The deposited GSE135251 matrix could not be used for three of the 19 genes: ACACA and "
         "TNF are all zero across the 216 libraries and SOD2 is absent from its gene annotation, "
         "so those three are reported as not determined for this cohort and are excluded from "
         "its concordance analysis.")
NEW26 = (" The deposited GSE135251 matrix carries an all-zero row for ACACA and for TNF and no "
         "row for SOD2, because its identifier selection took a sibling or patch Ensembl entry "
         "for those genes; the counts themselves are present in the authors' raw per-sample files "
         "(GSE135251_RAW.tar), and the three rows were rebuilt from them (ACACA ENSG00000278540, "
         "TNF ENSG00000232810, SOD2 ENSG00000112096). The corrected matrix and the three restored "
         "rows are deposited, and all 19 genes are therefore analysed in both cohorts.")

# ---------------------------------------------------------------- 3.10 GSE135251
OLD135 = ("<strong>GSE135251 (n = 216).</strong> Nine of the 19 curated genes showed significant "
          "differential expression at nominal p &lt; 0.05, and eight retained significance after "
          "Benjamini-Hochberg control across the 19 genes.")
NEW135 = ("<strong>GSE135251 (n = 216).</strong> Twelve of the 19 curated genes showed significant "
          "differential expression at nominal p &lt; 0.05, and eleven retained significance after "
          "Benjamini-Hochberg control across the 19 genes.")
OLD135B = ("TP53 (Log\u2082FC = +0.32, p = 0.019) and CASP3 (Log\u2082FC = +0.40, p = 0.0021) "
           "were also upregulated, whereas PPARA was not significantly changed (Log\u2082FC = "
           "+0.10, p = 0.16). These results support the predicted activation of the "
           "PPARG\u2013AMPK\u2013SREBF1 lipogenic axis (Pathway 1) in human MASLD tissue. The "
           "inflammatory module moved in the direction opposite to that predicted by Pathway 2: "
           "IL6 was significantly downregulated (Log\u2082FC = \u22120.33, p = 4.0 \u00d7 "
           "10\u207b\u2074) and IL1B was also down (Log\u2082FC = \u22120.37, p = 0.040, not "
           "significant after correction), while CRP showed no significant change (Log\u2082FC = "
           "\u22120.82, p = 0.18) and TNF could not be quantified. ")
NEW135B = ("ACACA (Log\u2082FC = +1.03, p = 2.3 \u00d7 10\u207b\u2076), TP53 (Log\u2082FC = "
           "+0.32, p = 0.019) and CASP3 (Log\u2082FC = +0.40, p = 0.0021) were also upregulated, "
           "whereas PPARA was not significantly changed (Log\u2082FC = +0.10, p = 0.16). These "
           "results support the predicted activation of the PPARG\u2013AMPK\u2013SREBF1 lipogenic "
           "axis (Pathway 1) in human MASLD tissue. The inflammatory module is mixed rather than "
           "uniformly induced: TNF was significantly upregulated (Log\u2082FC = +0.29, "
           "p = 0.0018) but with a small effect, IL6 was significantly downregulated "
           "(Log\u2082FC = \u22120.33, p = 4.0 \u00d7 10\u207b\u2074), IL1B was down "
           "(Log\u2082FC = \u22120.37, p = 0.040, not significant after correction), SOD2 was "
           "down (Log\u2082FC = \u22120.53, p = 0.025) and CRP showed no significant change "
           "(Log\u2082FC = \u22120.81, p = 0.18). ")

# ---------------------------------------------------------------- 3.10 concordance
OLD_CONC = ("Across both datasets, 9 of 19 genes (47%) showed concordant directionality, while 7 "
            "genes were discordant and 3 genes (ACACA, SOD2, TNF) had zero counts in GSE135251. "
            "Only three genes \u2014 FASN, SCD, and CASP3 \u2014 were concordantly significant in "
            "both datasets.")
NEW_CONC = ("Across both datasets, 11 of 19 genes (58%) showed concordant directionality and 8 were "
            "discordant, with every gene quantified in both cohorts. Five genes \u2014 ACACA, "
            "CASP3, FASN, SCD and TNF \u2014 were concordantly significant in both datasets.")
OLD_TAIL = ("Importantly, the inflammatory mediators that were significantly elevated in GSE130970 "
            "(TNF, IL1B, CRP) were not quantifiable (TNF) or directionally opposite in the larger "
            "cohort (IL1B: Log\u2082FC = \u22120.37, p = 0.040; CRP: Log\u2082FC = \u22120.82, "
            "p = 0.18; IL6: Log\u2082FC = \u22120.33, p = 4.0 \u00d7 10\u207b\u2074).")
NEW_TAIL = ("Among the inflammatory mediators elevated in GSE130970, only TNF was reproduced in the "
            "larger cohort (Log\u2082FC = +0.29, p = 0.0018) and even there with a much smaller "
            "effect (+0.29 versus +0.51), while IL1B (Log\u2082FC = \u22120.37, p = 0.040), CRP "
            "(\u22120.82, p = 0.18) and IL6 (\u22120.33, p = 4.0 \u00d7 10\u207b\u2074) did not "
            "reproduce it.")

# ---------------------------------------------------------------- discussion + abstract
OLD_DISC = ("TNF could not be quantified, IL6 was significantly downregulated (Log\u2082FC = "
            "\u22120.33, p = 4.0 \u00d7 10\u207b\u2074), and IL1B was also down (Log\u2082FC = "
            "\u22120.37, p = 0.040) while CRP showed no significant change.")
NEW_DISC = ("TNF was upregulated but with a small effect (Log\u2082FC = +0.29, p = 0.0018), IL6 was "
            "significantly downregulated (Log\u2082FC = \u22120.33, p = 4.0 \u00d7 10\u207b\u2074), "
            "IL1B was also down (Log\u2082FC = \u22120.37, p = 0.040) and CRP showed no "
            "significant change.")
OLD_ABS = ("but not the inflammatory module (IL6 was significantly downregulated)")
NEW_ABS = ("with a mixed inflammatory picture (TNF up, IL6 down)")

FRAGS = [(OLD26, NEW26), (OLD135, NEW135), (OLD135B, NEW135B), (OLD_CONC, NEW_CONC),
         (OLD_TAIL, NEW_TAIL), (OLD_DISC, NEW_DISC), (OLD_ABS, NEW_ABS)]


def patch(path, label):
    s = open(path, encoding="utf-8").read()
    done = 0
    for old, new in FRAGS:
        if new in s:
            continue
        if s.count(old) == 1:
            s = s.replace(old, new)
            done += 1
    open(path, "w", encoding="utf-8", newline="").write(s)
    print("   %-28s %d fragment(s)" % (label, done))


print("manuscripts")
for p in MSS:
    patch(p, os.path.basename(p))

# ---------------------------------------------------------------- Table S9 note
OLD_NOTE = ("ACACA, SOD2 and TNF are not quantifiable in this matrix (ACACA and TNF are all zero "
            "across the 216 libraries and SOD2 is absent from the gene annotation), so they are "
            "reported as n.d. and are excluded from the concordance analysis for this cohort.")
NEW_NOTE = ("The deposited matrix carried an all-zero row for ACACA and TNF and no row for SOD2 "
            "because of identifier selection; those three rows were rebuilt from the raw "
            "per-sample count files (script 131) and are included here.")
for p in SUPPS:
    s = open(p, encoding="utf-8").read()
    if NEW_NOTE in s:
        continue
    if OLD_NOTE in s:
        s = s.replace(OLD_NOTE, NEW_NOTE)
        open(p, "w", encoding="utf-8", newline="").write(s)
        print("   %-28s Table S9 note updated" % os.path.basename(p))

# ---------------------------------------------------------------- Figure 6 caption
OLD_CAP = ("Three genes (ACACA, SOD2, TNF) could not be quantified in this dataset (ACACA and TNF "
           "are all zero across the libraries and SOD2 is absent from the gene annotation); they "
           "are reported as not determined rather than as zero fold change.")
NEW_CAP = ("ACACA, TNF and SOD2 were rebuilt from the raw per-sample count files after the "
           "deposited matrix was found to carry zero or missing rows for them; all 19 genes are "
           "therefore shown.")
for p in MSS:
    s = open(p, encoding="utf-8").read()
    if NEW_CAP in s:
        continue
    if OLD_CAP in s:
        s = s.replace(OLD_CAP, NEW_CAP)
        open(p, "w", encoding="utf-8", newline="").write(s)
        print("   %-28s Figure 6 caption updated" % os.path.basename(p))
