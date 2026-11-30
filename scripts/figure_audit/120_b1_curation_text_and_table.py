#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""120_b1_curation_text_and_table.py -- answer the circularity objection with data.

Adds
  * 2.1.1: the exclusion criteria are described as explicit and reproducible rather than
    "pre-specified", and the nested-set sensitivity analysis is pointed to;
  * 2.1.5: a snapshot caveat (Enrichr libraries are periodic snapshots, so ranks can shift
    between runs) plus an accurate statement of which package produced the deposited run;
  * 3.3: a paragraph reporting the nested-set enrichment (81 / 45 / 44 / 19 genes) that shows
    the lipid and inflammatory themes exist before curation;
  * Supplementary Table S1E: the numbers that paragraph cites.
"""

import csv
import io
import json
import os
import re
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

# ------------------------------------------------------------------ 1. text edits
PRE_SPEC = "with the following pre-specified criteria and procedures"
NOT_PRE = ("with the following explicit and reproducible criteria and procedures "
           "(they were applied after the CTD annotation had been inspected and are therefore "
           "not preregistered; the nested-set analysis in Section 3.3 and Supplementary "
           "Table S1E quantifies what they change)")

OLD_215 = ("The complete enrichment analysis was independently validated using the gseapy "
           "Python package (version 1.1).")
NEW_215 = ("The deposited enrichment runs were computed with the gseapy Python package "
           "(version 1.3.1) against the Enrichr API. Enrichr libraries are periodic snapshots "
           "of curated pathway databases, so ranks and adjusted p values can shift by a "
           "position or a term between snapshots; every number reported here refers to the "
           "deposited run of record (Supplementary Tables S4-S6 and S1E), and Supplementary "
           "Table S1E reports a single-session run of all four gene sets so that the "
           "comparison between them is internally consistent.")

ANCHOR_33 = ("Importantly, NAFLD and Lipid and Atherosclerosis remain among the top three terms "
             "in both analyses")
PARA_33 = ("A nested-set control addresses directly the circularity this design invites. Because "
           "the exclusion criteria were applied after the CTD annotation had been inspected, the "
           "convergence of the curated set on lipid and immune themes could in principle be "
           "manufactured by the curation itself. Re-running the same enrichment on the four "
           "nested sets, namely the 81 intersection genes, the 45 with at least one "
           "peer-reviewed mechanistic study, the 44 represented in STRING and the 19 curated "
           "genes (Supplementary Table S1E), shows that it is not: NAFLD "
           "(p.adjust = 6.1 \u00d7 10\u207b\u00b9\u00b2) and Lipid and Atherosclerosis "
           "(1.4 \u00d7 10\u207b\u00b9\u00b9) already rank second and third in the unfiltered "
           "81-gene set and remain first and second at every step, while PPAR, TNF, IL-17, "
           "AGE-RAGE, adipocytokine and insulin-resistance signalling are significantly enriched "
           "in all four sets. What curation changes is the prominence of the modules that carry "
           "the hypothesis, not their presence: AMPK moves from rank 20 in the 81-gene set to "
           "rank 3 in the curated set, and the xenobiotic-metabolism terms, which rank eighth "
           "before curation, leave the significant list altogether (rank 183-185). The two "
           "themes are therefore a property of the CTD intersection, and the curation sharpens "
           "rather than creates them, at the cost of amplifying whatever the selection criteria "
           "favour. ")


def patch(path, label):
    s = open(path, encoding="utf-8").read()
    done = []
    if NOT_PRE not in s and s.count(PRE_SPEC) == 1:
        s = s.replace(PRE_SPEC, NOT_PRE)
        done.append("2.1.1")
    if NEW_215 not in s and s.count(OLD_215) == 1:
        s = s.replace(OLD_215, NEW_215)
        done.append("2.1.5")
    if PARA_33.strip() not in s and s.count(ANCHOR_33) == 1:
        s = s.replace(ANCHOR_33, PARA_33 + ANCHOR_33)
        done.append("3.3")
    open(path, "w", encoding="utf-8", newline="").write(s)
    print("   %-26s %s" % (label, ", ".join(done) or "nothing to do (already applied)"))


print("text edits")
for p in MSS:
    patch(p, os.path.basename(p))

# ------------------------------------------------------------------ 2. Table S1E
data = json.load(open(R("results", "enrichment", "curation_sensitivity_kegg.json"),
                      encoding="utf-8"))
long = list(csv.DictReader(open(R("results", "enrichment", "curation_sensitivity_kegg.csv"),
                                encoding="utf-8-sig")))
WATCH = ["Lipid and atherosclerosis", "Non-alcoholic fatty liver disease",
         "PPAR signaling pathway", "AMPK signaling pathway", "TNF signaling pathway",
         "IL-17 signaling pathway", "AGE-RAGE signaling pathway in diabetic complications",
         "Adipocytokine signaling pathway", "Insulin resistance",
         "Metabolism of xenobiotics by cytochrome P450",
         "Pathways in cancer", "Chemical carcinogenesis"]
SET_LABEL = {"S81": "81 (CTD intersection)", "S45": "45 (>= 1 mechanistic study)",
             "S44": "44 (represented in STRING)", "S19": "19 (curated)"}

rows = []
for setname in ("S81", "S45", "S44", "S19"):
    sub = [r for r in long if r["set"] == setname]
    sub.sort(key=lambda r: float(r["Adjusted P-value"]))
    seen = set()
    picked = []
    for i, r in enumerate(sub[:15], 1):          # top 15 by adjusted p
        picked.append((r["Term"].strip(), i, r))
        seen.add(r["Term"].strip())
    for w in WATCH:                               # plus the hypothesis pathways
        hit = [r for r in sub if r["Term"].strip().lower().startswith(w.lower())]
        if hit and hit[0]["Term"].strip() not in seen:
            picked.append((hit[0]["Term"].strip(), int(hit[0]["rank"]), hit[0]))
            seen.add(hit[0]["Term"].strip())
    for term, rank, r in picked:
        rows.append([SET_LABEL[setname], term, str(rank),
                     "%.2e" % float(r["Adjusted P-value"]), r["Overlap"],
                     "yes" if float(r["Adjusted P-value"]) < 0.05 else "no"])

csv_path = R("manuscript", "supplemental", "Table_S1E_curation_sensitivity_KEGG.csv")
with open(csv_path, "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f)
    w.writerow(["Gene set", "Pathway", "Rank", "Adjusted P-value", "Overlap",
                "Significant"])
    w.writerows(rows)
print("Table S1E CSV: %d rows, %d columns" % (len(rows), 6))

HEAD = ["Gene set", "Pathway", "Rank", "Adj. P", "Overlap", "Sig."]
body = []
for r in rows:
    cells = []
    for i, v in enumerate(r):
        if i == 5:
            cells.append('<td class="%s">%s</td>' % ("sig" if v == "yes" else "", v))
        elif i == 0:
            cells.append("<td><strong>%s</strong></td>" % v)
        else:
            cells.append("<td>%s</td>" % v)
    body.append("<tr>%s</tr>" % "".join(cells))

NOTE = ('<p class="note">The same enrichment (gseapy 1.3.1, Enrichr KEGG_2021_Human, human '
        'background) was run in one session on the four nested gene sets, so the comparison '
        'between rows is internally consistent; it was run on 2026-11-20 against the Enrichr '
        'snapshot of that date and is reported separately from the deposited runs in Tables '
        'S4-S6. For each set the fifteen most significant terms are listed together with every '
        'pathway the manuscript discusses. Ranks are within that set.</p>')
BLOCK = ('<h2>Table S1E. Curation Sensitivity of the KEGG Enrichment (Nested Gene Sets)</h2>\n'
         + NOTE + "\n<table>\n<tr>" + "".join("<th>%s</th>" % h for h in HEAD) + "</tr>\n"
         + "\n".join(body) + "\n</table>\n")

for p in SUPPS:
    s = open(p, encoding="utf-8").read()
    if "Table S1E." in s:
        print("   %-26s S1E already present" % os.path.basename(p))
        continue
    m = re.search(r"(?s)<h2>Table S2\..*?</table>\s*", s)
    if not m:
        print("   !! anchor for S2 not found in %s" % os.path.basename(p))
        continue
    s = s[:m.start()] + BLOCK + s[m.start():]
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("   %-26s S1E inserted before Table S2" % os.path.basename(p))
