#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""127_verify_bclass.py -- checks for the three B-class re-analyses.

  B1  curation sensitivity: the nested-set paragraph exists, Table S1E is present and its
      numbers match the deposited CSV;
  B2  transcriptomic re-analysis: the text no longer quotes the raw-count statistics, the
      tables carry FDR and permutation columns, and the label vectors are deposited;
  B3  virtual screening: the text states the declared criterion and both spans, and Table S8
      carries the convergence diagnostics.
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

BASE = r"D:\DSH Desktop\BPA与MASLD"
R = lambda *p: os.path.join(BASE, *p)
man = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ",
                                 open(R("CBI_submission", "manuscript", "CBI_manuscript.html"),
                                      encoding="utf-8").read()))
tap = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ",
                                 open(R("TAP_submission", "manuscript",
                                        "TAP_manuscript_trimmed.html"),
                                      encoding="utf-8").read()))
supp = open(R("CBI_submission", "supplementary", "supplementary_materials.html"),
            encoding="utf-8").read()

fails = []


def need(cond, label):
    print("   %-62s %s" % (label, "OK" if cond else "FAIL"))
    if not cond:
        fails.append(label)


print("B1 curation sensitivity")
need("nested-set control addresses directly the circularity" in man, "3.3 paragraph present")
need("Table S1E" in man, "text cites Table S1E")
need("Table S1E." in supp, "Table S1E rendered in the supplement")
rows = list(csv.DictReader(open(R("results", "enrichment",
                                 "curation_sensitivity_kegg.csv"), encoding="utf-8-sig")))
sets = {r["set"] for r in rows}
need(sets == {"S81", "S45", "S44", "S19"}, "four nested sets in the CSV")
need("not preregistered" in man, "criteria no longer called pre-specified")

print("B2 transcriptomic re-analysis")
for stale in ("\u22124.16", "\u22120.76", "\u22121.26", "+2.80", "+2.76", "+2.73",
              "zero counts in both groups"):
    need(stale not in man, "stale value absent: %s" % stale)
need("eleven retained significance" in man, "3.10 quotes the new GSE135251 statistics")
need("FDR 0.064" in man, "3.10 quotes the new GSE130970 statistics")
need("Benjamini-Hochberg across the 19 genes" in man, "multiplicity control described")
need("label vectors are deposited" in man, "labels described as deposited")
for f in ("GSE130970_sample_labels.csv", "GSE135251_sample_labels.csv"):
    need(os.path.exists(R("results", "transcriptomic_reanalysis", f)), "deposited %s" % f)
t3 = list(csv.DictReader(open(R("manuscript", "supplemental",
                                "Table_S3_GSE130970_differential_expression_19_genes.csv"),
                              encoding="utf-8-sig")))
need(len(t3) == 19, "Table S3 has 19 rows")
need("FDR (BH)" in t3[0], "Table S3 has an FDR column")
t9 = list(csv.DictReader(open(R("manuscript", "supplemental",
                                "Table_S9_GSE135251_differential_expression_19_genes.csv"),
                              encoding="utf-8-sig")))
need(len(t9) == 19, "Table S9 has 19 rows (with n.d. placeholders)")
need(sum(1 for r in t9 if r["Log2FC"] == "n.d.") == 0,
     "Table S9 quantifies all 19 genes (rows rebuilt from raw counts)")

print("B3 virtual screening")
need("range across its five seeds is" in man, "declared criterion in 3.9")
need("1.73 kcal/mol" in man and "4.46 kcal/mol" in man, "both spans reported")
need("topological polar surface area" in man, "TPSA association reported")
need("not ranked or interpreted" in man, "unstable compounds handled explicitly")
t8 = list(csv.DictReader(open(R("manuscript", "supplemental",
                                "Table_S8_virtual_screening_28_analogs.csv"),
                              encoding="utf-8-sig")))
need(len(t8) == 28, "Table S8 has 28 compounds")
need("Seed range" in t8[0] and "Converged" in t8[0] and "TPSA" in t8[0],
     "Table S8 carries convergence and descriptor columns")
need(sum(1 for r in t8 if r["Converged"] == "no") == 6, "six compounds flagged non-converged")

print("editions in step")
for label, text in (("CBI", man), ("TAP", tap)):
    need("range across its five seeds is" in text, "%s has the 3.9 criterion" % label)
    need("eleven retained significance" in text, "%s has the new 3.10 numbers" % label)

print("\n%s" % ("ALL B-CLASS CHECKS PASSED" if not fails else
                "%d PROBLEM(S): %s" % (len(fails), fails)))
