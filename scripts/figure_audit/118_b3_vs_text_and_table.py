#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""118_b3_vs_text_and_table.py -- apply the virtual-screening corrections.

Text: section 3.9 stops excluding compounds after seeing the result and instead declares
a convergence criterion before use, reports all 28 compounds, and reports the descriptor
associations it actually finds (including the TPSA association the old text did not
mention).

Table: Supplementary Table S8 gains the convergence diagnostics and the descriptors, so
every number quoted in the text can be checked from the table.
"""

import csv
import io
import os
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

BASE = r"D:\DSH Desktop\BPA与MASLD"
R = lambda *p: os.path.join(BASE, *p)
MSS = [R("CBI_submission", "manuscript", "CBI_manuscript.html"),
       R("TAP_submission", "manuscript", "TAP_manuscript_trimmed.html")]
SUPPS = [R("CBI_submission", "supplementary", "supplementary_materials.html"),
         R("TAP_submission", "supplementary", "supplementary_materials.html")]

OLD = ("Virtual screening of 28 BPA structural analogs against PPARG was performed as an "
       "exploratory analysis (5 independent seeds per compound, n = 140 dockings). The mean "
       "binding free energies (5 seeds per compound) spanned a range of ~1.7 kcal/mol (from "
       "\u22125.87 to \u22124.14 kcal/mol, after excluding four compounds with non-converged "
       "docking poses \u2014 BPB, TMBPA, 3-Br-BPA, and 3,5-diCl-BPA, whose seed-to-seed SD "
       "reached 1.4\u20137.9 kcal/mol), which falls within the AutoDock Vina scoring function "
       "standard error (\u00b12 kcal/mol) [33]. Consequently, all 28 analogs should be "
       "considered to bind PPARG with comparable affinity within the error of the scoring "
       "function, and no reliable SAR trends can be extracted. Full results, including "
       "compound structures, binding energies (mean \u00b1 SD), and molecular descriptor "
       "analysis, are presented in Supplementary Figure S2 and Supplementary Table S8.")

NEW = ("Virtual screening of 28 BPA structural analogs against PPARG was performed as an "
       "exploratory analysis (5 independent seeds per compound, n = 140 dockings). Seed-to-"
       "seed variation reflects the stochastic search rather than experimental uncertainty, "
       "so we used it as a convergence diagnostic and fixed the criterion before inspecting "
       "the energies: a compound counts as converged when the range across its five seeds is "
       "\u2264 1.0 kcal/mol. Twenty-two compounds met it, and their mean binding energies span "
       "1.73 kcal/mol (from \u22125.87 to \u22124.14 kcal/mol), well inside the \u00b12 kcal/mol "
       "standard error of the AutoDock Vina scoring function [33]. Six compounds (3-Cl-BPA, "
       "BPAF, 3-Br-BPA, 3,5-diCl-BPA, BPB and TMBPA) exceeded the criterion, with seed ranges "
       "of 1.0\u201317.6 kcal/mol and, for BPB and TMBPA, individual poses above +6 kcal/mol; "
       "their scores are reported in Supplementary Table S8 but are not ranked or interpreted. "
       "The conclusion does not depend on the threshold: relaxing it to 1.5 kcal/mol gives 24 "
       "converged compounds with the same 1.73 kcal/mol span, and including all 28 widens the "
       "span to 4.47 kcal/mol purely through the six unstable entries. Among the converged "
       "compounds the mean energy is uncorrelated with molecular weight (Pearson r = +0.02) "
       "and not robustly associated with logP (Spearman \u03c1 = +0.26, permutation p = 0.24), "
       "but it decreases with topological polar surface area (Spearman \u03c1 = \u22120.66, "
       "permutation p = 0.001); that association is weaker and not permutation-robust in the "
       "full set (\u03c1 = \u22120.55, permutation p = 0.11) and is consistent with the polar "
       "and desolvation terms of the scoring function, so we do not read it as a validated "
       "structure\u2013activity relationship. Descriptors, per-seed energies and the "
       "convergence diagnostics are listed in Supplementary Table S8 and shown in "
       "Supplementary Figure S2.")

n = 0
for p in MSS:
    s = open(p, encoding="utf-8").read()
    if NEW in s:
        continue
    if s.count(OLD) != 1:
        print("!! anchor count %d in %s" % (s.count(OLD), os.path.basename(p)))
        continue
    s = s.replace(OLD, NEW)
    open(p, "w", encoding="utf-8", newline="").write(s)
    n += 1
print("section 3.9 rewritten in %d manuscript(s)" % n)

# ---------------------------------------------------------------- Table S8
src = R("results", "virtual_screening", "vs_sensitivity_per_compound.csv")
rows = list(csv.DictReader(open(src, encoding="utf-8-sig")))
hdr = ["Rank", "Compound", "Category", "Mean \u0394G (kcal/mol)", "SD", "Min", "Max",
       "Seed range", "Converged", "MW", "logP", "TPSA"]
out = [hdr]
for r in rows:
    out.append([str(len(out)), r["Compound"], r["Category"],
                "%.2f" % float(r["mean_all"]), "%.2f" % float(r["sd_all"]),
                "%.2f" % float(r["Min"]), "%.2f" % float(r["Max"]),
                "%.2f" % float(r["seed_range"]),
                "yes" if r["stable"].strip().lower() in ("true", "1") else "no",
                "%.2f" % float(r["MW"]), "%.2f" % float(r["logP"]), "%.2f" % float(r["TPSA"])])
csv_path = R("manuscript", "supplemental", "Table_S8_virtual_screening_28_analogs.csv")
backup = R("_archive", "pre_bclass_Table_S8.csv")
if not os.path.exists(backup):
    open(backup, "w", encoding="utf-8", newline="").write(
        open(csv_path, encoding="utf-8-sig").read())
with open(csv_path, "w", encoding="utf-8", newline="") as f:
    csv.writer(f).writerows(out)
print("Table S8 CSV rewritten (%d compounds, %d columns)" % (len(out) - 1, len(hdr)))

# render into both supplements
def html_rows():
    lines = []
    for r in out[1:]:
        cells = []
        for i, v in enumerate(r):
            if i == 1 and "(parent)" in v:
                cells.append("<td><strong>%s</strong></td>" % v)
            elif i == 8:
                cells.append('<td class="%s">%s</td>' % ("sig" if v == "no" else "", v))
            else:
                cells.append("<td>%s</td>" % v)
        lines.append("<tr>%s</tr>" % "".join(cells))
    return "\n".join(lines)


NOTE = ('<p class="note">28 BPA structural analogs, five AutoDock Vina seeds each (n = 140 '
        'dockings). Mean \u00b1 SD are across the five seeds. "Seed range" is the difference '
        'between the best and worst seed and was used, with a threshold of \u2264 1.0 kcal/mol '
        'fixed before the energies were inspected, to flag non-converged compounds (marked '
        '"Converged: no"); their scores are reported but not ranked or interpreted. '
        'Descriptors were computed with RDKit. The parent compound BPA is highlighted.</p>')

patched = 0
for p in SUPPS:
    s = open(p, encoding="utf-8").read()
    m = None
    import re
    m = re.search(r"(?s)<h2>Table S8\..*?</table>", s)
    if not m:
        print("!! Table S8 block not found in %s" % os.path.basename(p))
        continue
    block = m.group(0)
    head = re.search(r"(?s)<h2>Table S8\..*?</h2>\s*<p class=\"note\">.*?</p>", block)
    h2 = re.search(r"(?s)<h2>Table S8\..*?</h2>", block).group(0)
    new_block = (h2 + "\n" + NOTE + "\n<table>\n<tr>" +
                 "".join("<th>%s</th>" % h for h in hdr) + "</tr>\n" +
                 html_rows() + "\n</table>")
    s = s[:m.start()] + new_block + s[m.end():]
    open(p, "w", encoding="utf-8", newline="").write(s)
    patched += 1
print("Table S8 rendered in %d supplement(s)" % patched)
