#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Refresh TAP_submission/supplementary/TAP_Supplementary_Materials.docx.

Three stale strings survived in this file after the main-text corrections:

  1. the Figure S2 heading still said "NAS-Stratified Expression of Inflammatory
     Mediators" (the figure now also carries the lipogenic module and a 19-gene
     heatmap);
  2. the Figure S2 caption still claimed "Kruskal-Wallis test p < 0.02 for
     severity-dependent induction", which is false for CRP (p = 0.4313) and was
     corrected everywhere else;
  3. one "NRF2" instance was missed by the NFE2L2 naming unification.

The document has no generator script in the repository, so it is patched in
place rather than regenerated; only <w:t> text nodes are touched, so all
formatting is preserved.  If a target string is split across several runs the
script reports it instead of silently doing nothing.
"""
import os
import re
import shutil
import zipfile

BASE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                    "..", "..", ".."))
DOCX = os.path.join(BASE, "TAP_submission", "supplementary",
                    "TAP_Supplementary_Materials.docx")

OLD_HEADING = "Figure S2. GSE130970 — NAS-Stratified Expression of Inflammatory Mediators"
NEW_HEADING = "Figure S2. GSE130970 — NAS-Stratified Expression"

OLD_CAPTION = ("Figure S2. NAFLD Activity Score (NAS)-stratified expression of inflammatory "
               "mediators (TNF, IL1B, CRP, CASP3) in GSE130970 (n = 78). Kruskal-Wallis test "
               "p &lt; 0.02 for severity-dependent induction, consistent with Pathway 2 of the "
               "dual-pathway model.")
NEW_CAPTION = ("Figure S2. NAFLD Activity Score (NAS)-stratified expression in GSE130970 "
               "(n = 78; 4 controls, 74 NAFLD), plotted as log2 fold change relative to the "
               "control group for each histological stratum (NAS 1-2, 3-4, 5-6). (A) Inflammatory "
               "mediators TNF, IL1B and CRP. (B) Lipogenic module FASN, SCD, ACACA and SREBF1. "
               "(C) Heatmap of log2 fold change for all 19 curated genes across the three NAS "
               "strata. Kruskal-Wallis p-values are given in the panel legends: TNF p = 0.0074 "
               "and IL1B p = 0.0002 indicate a severity-dependent increase, whereas CRP did not "
               "reach significance in the omnibus test (p = 0.431) despite higher mean expression "
               "in every NAS stratum than in controls. Source data: GSE130970_NAS_stratified.csv. "
               "All p-values derive from a cohort with extreme group imbalance (4 controls vs. 74 "
               "cases; minimum achievable two-sided exact p = 0.0286) and should be considered "
               "suggestive rather than confirmatory.")

OLD_NRF2 = "NRF2; oxidative stress defense in NAFLD"
NEW_NRF2 = "NFE2L2; oxidative stress defense in NAFLD"

REPLACEMENTS = [
    (OLD_HEADING, NEW_HEADING),
    (OLD_CAPTION, NEW_CAPTION),
    (OLD_NRF2, NEW_NRF2),
]


def main():
    with zipfile.ZipFile(DOCX) as z:
        names = z.namelist()
        parts = {n: z.read(n) for n in names}

    xml = parts["word/document.xml"].decode("utf-8")

    for old, new in REPLACEMENTS:
        count = xml.count(old)
        print("  %-60s occurrences: %d" % (old[:58], count))
        if count == 0:
            # Diagnose whether the string is split across runs.
            head = old[:40]
            if head in xml:
                print("    WARNING: found the start of this string but not the whole "
                      "string -- it is probably split across <w:t> runs and was NOT replaced.")
            else:
                print("    WARNING: target string not present at all.")
            continue
        xml = xml.replace(old, new)

    parts["word/document.xml"] = xml.encode("utf-8")

    tmp = DOCX + ".tmp"
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as z:
        for n in names:
            z.writestr(n, parts[n])
    shutil.move(tmp, DOCX)
    print("Patched: %s" % os.path.relpath(DOCX, BASE))


if __name__ == "__main__":
    main()
