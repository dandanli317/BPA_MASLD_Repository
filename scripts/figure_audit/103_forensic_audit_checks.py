# -*- coding: utf-8 -*-
"""103_forensic_audit_checks.py -- independent numerical audit of the manuscript.

Separate editorial pass (post-review).  Checks arithmetic, metric bounds, counts and
prose-versus-data consistency against the files that ship in the repository.  It does
not modify anything.
"""

import csv
import io
import os
import re
import sys

import numpy as np
from scipy import stats

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))))
R = lambda *p: os.path.join(BASE, *p)

print("=" * 78)
print("A. PPI network arithmetic")
print("=" * 78)
degrees = {"AKT1": 17, "PPARA": 17, "PPARG": 17, "ADIPOQ": 16, "SREBF1": 16,
           "TNF": 16, "IL1B": 15, "IL6": 15, "TP53": 15, "BCL2": 14, "CASP3": 13,
           "FASN": 12, "NFE2L2": 12, "SCD": 12, "CRP": 11, "SOD2": 11,
           "ACACA": 10, "GCK": 9}
print("  nodes %d, sum of degrees %d, edges implied %d (text says 124)"
      % (len(degrees), sum(degrees.values()), sum(degrees.values()) // 2))
print("  mean degree %.2f (text says 13.78)" % (sum(degrees.values()) / len(degrees)))
print("  density 124/153 = %.3f (text says 0.81)" % (124 / (18 * 17 / 2)))
print("  nodes with degree >= 10: %d (text says 17)"
      % sum(1 for d in degrees.values() if d >= 10))

print()
print("=" * 78)
print("B. Curation arithmetic")
print("=" * 78)
supp = R("manuscript", "supplemental")
rows = {}
for f, label in (("Table_S1B_excluded_step1_36.csv", "S1B step 1"),
                 ("Table_S1C_excluded_step2_1.csv", "S1C step 2"),
                 ("Table_S1D_excluded_step3_36.csv", "S1D step 3"),
                 ("Table_S1A_curated_genes_19.csv", "S1A curated")):
    n = len(list(csv.reader(open(os.path.join(supp, f), encoding="utf-8-sig")))) - 1
    rows[label] = n
    print("  %-16s %d rows" % (label, n))
excluded = rows["S1B step 1"] + rows["S1C step 2"] + rows["S1D step 3"]
print("  excluded total %d (supplement text says 73); 81 - 73 = %d, and 8 + 11 = 19"
      % (excluded, 81 - excluded))
print("  stepwise chain: 81 -> 45 (-%d) -> 44 (-%d) -> 8 -> +11 = %d"
      % (81 - 45, 45 - 44, 8 + 11))

print()
print("=" * 78)
print("C. Enrichment counts")
print("=" * 78)
kegg = list(csv.DictReader(open(R("results", "enrichment", "kegg_results.csv"),
                               encoding="utf-8-sig")))
go = list(csv.DictReader(open(R("results", "enrichment", "go_bp_results.csv"),
                             encoding="utf-8-sig")))
k83 = list(csv.DictReader(open(R("results", "enrichment", "control_81",
                                 "kegg_81gene_full.csv"), encoding="utf-8-sig")))
print("  KEGG 19-gene: %d terms, %d significant (text says 111)"
      % (len(kegg), sum(1 for r in kegg if float(r["p_adjusted"]) < 0.05)))
print("  GO BP: %d terms, %d significant (text says 675)"
      % (len(go), sum(1 for r in go if float(r["p_adjusted"]) < 0.05)))
print("  KEGG 81-gene: %d terms, %d significant (text says 139 of 235)"
      % (len(k83), sum(1 for r in k83 if float(r["Adjusted P-value"]) < 0.05)))

print()
print("=" * 78)
print("D. Transcriptomic counts (GSE135251)")
print("=" * 78)
de = list(csv.DictReader(open(R("results", "transcriptomic",
                                "GSE135251_differential_expression.csv"),
                            encoding="utf-8-sig")))
print("  columns: %s" % list(de[0].keys()))
sig = [r for r in de if float(r.get("P_value") or r.get("p_value") or 1) < 0.05]
print("  genes with p < 0.05: %d (text says nine)" % len(sig))
for r in sig:
    gene = r.get("Gene") or r.get("gene")
    pc = r.get("Log2FC") or r.get("log2FC") or r.get("Log2FC_")
    p = r.get("P_value") or r.get("p_value")
    print("     %-8s log2FC %-8s p %s" % (gene, pc, p))

print()
print("=" * 78)
print("E. Mann-Whitney floor for 4 controls versus 74 cases")
print("=" * 78)
# exact null: the smallest two-sided p is 2 / C(78,4) when the 4 controls occupy
# the four most extreme ranks (no ties)
from math import comb
c = comb(78, 4)
print("  C(78,4) = %d ; 2/C = %.3e" % (c, 2 / c))
rng = np.random.default_rng(42)
a = np.arange(4.0)
b = np.arange(4.0, 78.0)
u = stats.mannwhitneyu(a, b, alternative="two-sided", method="exact")
print("  scipy exact p for the most extreme configuration: %.3e" % u.pvalue)
print("  manuscript states the minimum achievable two-sided exact p = 0.0286")
print("  ratio to the computed floor: %.1f x" % (0.0286 / u.pvalue))

print()
print("=" * 78)
print("F. 50 ns MD quantities against the deposited derived data")
print("=" * 78)
d = np.load(R("BPA_MASLD_Repository", "data", "md50", "derived.npz"),
            allow_pickle=True)
print("  arrays: %s" % sorted(d.files))
res = d["ca_resid"] if "ca_resid" in d.files else None
rmsf = d["rmsf_ca"] if "rmsf_ca" in d.files else None
if res is not None and rmsf is not None:
    i = int(np.argmax(rmsf))
    print("  max C-alpha RMSF %.2f A at residue %d (text: 4.14 A, 'at the N-terminus')"
          % (rmsf[i], res[i]))
    print("  construct range %d-%d ; mean RMSF %.2f A (text says 1.08)"
          % (res.min(), res.max(), rmsf.mean()))
rg = d["rg"] if "rg" in d.files else None
if rg is not None:
    print("  Rg mean %.2f +/- %.2f A (text: 19.28 +/- 0.15)" % (rg.mean(), rg.std()))
if "rmsd_bb" in d.files:
    r = d["rmsd_bb"]
    print("  backbone RMSD mean %.2f +/- %.2f A (text: 2.26 +/- 0.31)"
          % (r.mean(), r.std()))

print()
print("=" * 78)
print("G. PLIP pocket composition")
print("=" * 78)
plip = open(R("BPA_MASLD_Repository", "data", "binding_analysis", "bpa_pparg_plip.txt"),
            encoding="utf-8", errors="replace").read()
print("  file mentions %d hydrophobic contacts and %d hydrogen bonds"
      % (plip.lower().count("hydrophobic interaction"), plip.lower().count("hydrogen bond")))
print("  text states 18 residues within 12 A, of which '9 polar (50%) and 7 hydrophobic'")
print("  9 + 7 = 16, so two residues are unclassified in the sentence as printed")

print()
print("=" * 78)
print("H. Abstract and body word counts")
print("=" * 78)
man = open(R("CBI_submission", "manuscript", "CBI_manuscript.html"),
           encoding="utf-8").read()
body = man.split("<body>")[1].split("</body>")[0]
body = body.partition("Figure Legends")[0].split('<div class="references"')[0]
txt = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", body)).strip()
ab = re.search(r"Abstract(.*?)1\. Introduction", txt, re.S)
ab_text = re.sub(r"Word count.*?Keywords:.*?Hypothesis", "", ab.group(1)).strip()
print("  abstract words (excluding the word-count line and keywords): %d"
      % len(ab_text.split()))
print("  abstract block prints 'Word count: 230'")
