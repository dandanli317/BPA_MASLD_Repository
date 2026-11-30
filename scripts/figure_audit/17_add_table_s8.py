#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Add Table S8 (81-gene control KEGG enrichment) to the supplementary HTML,
copy the supporting CSVs into the submission data folders, and repoint the
manuscript reference from "Tables S2 and S6" to "Tables S2 and S8".
"""
import csv
import os
import re
import shutil

BASE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                    "..", "..", ".."))
CTRL = os.path.join(BASE, "results", "enrichment", "control_81")
SUPPL = os.path.join(BASE, "CBI_submission", "supplementary",
                     "supplementary_materials.html")
MARKER = "<!-- ===== Figure S1 ===== -->"


def esc(x):
    return (str(x).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def main():
    with open(os.path.join(CTRL, "kegg_81gene_full.csv"), encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    rows.sort(key=lambda r: float(r["Adjusted P-value"]))
    sig = [r for r in rows if float(r["Adjusted P-value"]) < 0.05]

    body = []
    for i, r in enumerate(rows[:15], 1):
        body.append(
            "<tr><td>%d</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>"
            % (i, esc(r["Term"]), esc(r["Overlap"]),
               "%.2e" % float(r["P-value"]), "%.2e" % float(r["Adjusted P-value"]),
               esc(r["Genes"]).replace(";", "; ")))

    block = """
<!-- ===== Table S8 ===== -->
<h2>Table S8. KEGG Enrichment of the Full 81-Gene CTD Intersection (Control Analysis)</h2>
<p class="note">Same library and settings as the 19-gene analysis (KEGG_2021_Human, Enrichr;
Benjamini–Hochberg correction). Input: the complete 81-gene CTD BPA∩MASLD intersection
(<em>shared_genes_full_81.txt</em>). %d of %d returned terms reach p.adjust &lt; 0.05.
The top 15 terms are listed; the complete result set is provided as
<em>kegg_81gene_full.csv</em> and <em>kegg_81gene_significant.csv</em> in the supplementary data.</p>
<table>
<tr><th>Rank</th><th>KEGG pathway</th><th>Overlap</th><th>p value</th><th>p.adjust</th><th>Genes</th></tr>
%s
</table>
<p class="note">For comparison, the same run applied to the curated 19-gene set returns 112
significant terms from 170 (the archived analysis reports 111 from 170; the single-term
difference arises from an updated Enrichr gene-symbol mapping for LDLR, which now
additionally qualifies for "Lipid and atherosclerosis"). Four of the ten top-ranked terms are
shared between the two gene sets. NAFLD and Lipid and atherosclerosis remain among the top
three in both, whereas Metabolism of xenobiotics by Cytochrome P450 (rank 8 here) and
Glutathione metabolism (rank 49) appear only with the 81-gene input.</p>

""" % (len(sig), len(rows), "\n".join(body))

    html = open(SUPPL, encoding="utf-8").read()
    if "Table S8." in html:
        print("Table S8 already present -- not inserting again.")
    else:
        if MARKER not in html:
            raise SystemExit("insertion marker not found: %s" % MARKER)
        html = html.replace(MARKER, block + MARKER)
        open(SUPPL, "w", encoding="utf-8", newline="").write(html)
        print("Inserted Table S8 (%d significant of %d terms)." % (len(sig), len(rows)))

    # ship the CSVs with the supplementary data
    for dest in (os.path.join(BASE, "CBI_submission", "data", "enrichment", "control_81"),
                 os.path.join(BASE, "TAP_submission", "supplementary", "control_81")):
        os.makedirs(dest, exist_ok=True)
        for fn in ("kegg_81gene_full.csv", "kegg_81gene_significant.csv",
                   "kegg_19gene_recheck.csv", "RUN_LOG.md"):
            shutil.copy2(os.path.join(CTRL, fn), os.path.join(dest, fn))
        print("  copied control data -> %s" % os.path.relpath(dest, BASE))

    # repoint the manuscript reference
    for man in (os.path.join(BASE, "CBI_submission", "manuscript", "CBI_manuscript.html"),
                os.path.join(BASE, "TAP_submission", "manuscript",
                             "TAP_manuscript_trimmed.html")):
        s = open(man, encoding="utf-8").read()
        n = s.count("Supplementary Tables S2 and S6")
        s = s.replace("Supplementary Tables S2 and S6", "Supplementary Tables S2 and S8")
        open(man, "w", encoding="utf-8", newline="").write(s)
        print("  %-52s reference updated (%d site)"
              % (os.path.basename(man), n))


if __name__ == "__main__":
    main()
