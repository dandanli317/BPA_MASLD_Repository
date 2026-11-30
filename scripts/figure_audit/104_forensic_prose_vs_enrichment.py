# -*- coding: utf-8 -*-
"""104_forensic_prose_vs_enrichment.py -- verify the §3.3 control-analysis claims.

Every rank, count and adjusted p value quoted in the control-analysis paragraph is
recomputed from the two deposited enrichment tables.
"""

import csv
import io
import os
import re
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))))
R = lambda *p: os.path.join(BASE, *p)

k19 = list(csv.DictReader(open(R("results", "enrichment", "kegg_results.csv"),
                               encoding="utf-8-sig")))
k81 = list(csv.DictReader(open(R("results", "enrichment", "control_81",
                                 "kegg_81gene_full.csv"), encoding="utf-8-sig")))


def prep(rows, term_col, padj_col):
    out = []
    for r in rows:
        try:
            padj = float(r[padj_col])
        except (TypeError, ValueError):
            continue
        out.append({"term": r[term_col], "padj": padj,
                    "overlap": r.get("Overlap"), "genes": r.get("Genes", "")})
    out.sort(key=lambda x: x["padj"])
    return out


a = prep(k19, "Name", "p_adjusted")
b = prep(k81, "Term", "Adjusted P-value")
print("19-gene terms %d, 81-gene terms %d" % (len(a), len(b)))


def rank(rows, needle):
    for i, r in enumerate(rows, 1):
        if needle.lower() in r["term"].lower():
            return i, r
    return None, None


print()
print("%-34s %-22s %-22s" % ("term", "19-gene (rank, padj)", "81-gene (rank, padj)"))
for needle in ("AMPK signaling", "PPAR signaling", "TNF signaling",
               "Non-alcoholic fatty liver disease", "Lipid and atherosclerosis"):
    ra, sa = rank(a, needle)
    rb, sb = rank(b, needle)
    print("%-34s %-22s %-22s"
          % (needle,
             "%s, %.1e" % (ra, sa["padj"]) if sa else "absent",
             "%s, %.1e" % (rb, sb["padj"]) if sb else "absent"))

print()
print("manuscript claims:")
print("  AMPK: 3rd (6.3e-10) with 19 genes, 20th (6.6e-6) with 81 genes")
print("  PPAR: rank 24 vs 19 ; TNF: rank 14 vs 16")
print("  NAFLD 9/155 padj 5.9e-13 (19-gene) ; 13/155 padj 6.1e-12 (81-gene)")

print()
top10_a = {" ".join(r["term"].lower().split()) for r in a[:10]}
top10_b = {" ".join(r["term"].lower().split()) for r in b[:10]}
shared = top10_a & top10_b
print("top-10 overlap between the two inputs: %d terms" % len(shared))
print("  manuscript states four of the ten top-ranked terms are shared")
for t in sorted(shared):
    print("    - " + t)

print()
print("top 3 of the 81-gene analysis (text says Pathways in cancer first, Chemical")
print("carcinogenesis among the leaders):")
for i, r in enumerate(b[:4], 1):
    print("  %d. %-52s padj %.1e  overlap %s" % (i, r["term"][:52], r["padj"], r["overlap"]))
print()
print("xenobiotic terms in the 81-gene analysis:")
for i, r in enumerate(b, 1):
    if re.search(r"Cytochrome P450|Glutathione", r["term"], re.I):
        print("  rank %-3d %-52s padj %.1e  overlap %s"
              % (i, r["term"][:52], r["padj"], r["overlap"]))
