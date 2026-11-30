#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""114_b1_curation_sensitivity.py -- does the lipid + inflammatory convergence survive
without the functional-curation step?

Reviewer concern (R2-M1).  The manuscript retains 19 of 81 CTD intersection genes through
three sequential filters, then reports that KEGG/GO enrichment converges on lipid
metabolism and inflammation.  If the filters were chosen while looking at gene function,
the convergence is partly guaranteed by construction.  This script tests that directly by
running the same KEGG enrichment (gseapy + Enrichr KEGG_2021_Human, human background, the
parameters recorded in scripts/pipeline/enrichment_analysis.py) on four nested gene sets:

    S81  the full CTD intersection                      (81 genes)
    S45  genes with >= 1 peer-reviewed mechanistic study (45 genes)
    S44  genes represented in STRING                    (44 genes)
    S19  the curated set used in the manuscript         (19 genes)

For each set it records the number of significant terms, the rank of the six pathways the
manuscript relies on, and how many of the top ten terms are shared with the 19-gene set.
"""

import io
import json
import os
import sys
import time

import pandas as pd

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

BASE = r"D:\DSH Desktop\BPA与MASLD"
R = lambda *p: os.path.join(BASE, *p)

import gseapy as gp

# ---------------------------------------------------------------- gene sets
def read_gene_col(path, col):
    df = pd.read_csv(path, encoding="utf-8-sig")
    return [str(g).strip() for g in df[col].dropna().tolist()]


s81 = [l.split("\t")[0].strip() for l in
       open(R("results", "ctd", "shared_genes_full.txt"), encoding="utf-8")
       if l.strip() and not l.startswith("#")]
if len(s81) == 1 and ";" in s81[0]:
    s81 = [g.strip() for g in s81[0].split(";") if g.strip()]
s81 = [g for g in s81 if g and g.replace("_", "").isalnum()]
if len(s81) < 20:                     # fall back to the supplement list
    s81 = [l.strip() for l in open(R("manuscript", "supplemental",
                                     "Table_S1_81gene_intersection_list.txt"),
                                   encoding="utf-8") if l.strip() and not l.startswith("#")]

exc1 = read_gene_col(R("manuscript", "supplemental", "Table_S1B_excluded_step1_36.csv"),
                     "Gene Symbol")
exc2 = read_gene_col(R("manuscript", "supplemental", "Table_S1C_excluded_step2_1.csv"),
                     "Gene Symbol")
s45 = [g for g in s81 if g not in set(exc1)]
s44 = [g for g in s45 if g not in set(exc2)]
s19 = read_gene_col(R("manuscript", "supplemental", "Table_S1A_curated_genes_19.csv"),
                    "Gene Symbol")

SETS = [("S81", s81), ("S45", s45), ("S44", s44), ("S19", s19)]
print("gene-set sizes: " + ", ".join("%s=%d" % (k, len(v)) for k, v in SETS))
assert len(s81) == 81, "intersection list is %d genes, expected 81" % len(s81)
assert len(s45) == 45 and len(s44) == 44 and len(s19) == 19

WATCH = ["Lipid and atherosclerosis", "Non-alcoholic fatty liver disease",
         "PPAR signaling pathway", "AMPK signaling pathway", "TNF signaling pathway",
         "IL-17 signaling pathway", "AGE-RAGE signaling pathway in diabetic complications",
         "Adipocytokine signaling pathway", "Insulin resistance",
         "Metabolism of xenobiotics by cytochrome P450"]

out = {}
frames = []
for name, genes in SETS:
    res = gp.enrichr(gene_list=genes, gene_sets="KEGG_2021_Human", organism="human",
                     outdir=None, cutoff=1.0)
    df = res.results.copy()
    df = df.sort_values("Adjusted P-value").reset_index(drop=True)
    df["rank"] = df.index + 1
    df["set"] = name
    frames.append(df)
    sig = df[df["Adjusted P-value"] < 0.05]
    top10 = set(df.head(10)["Term"].str.strip())
    block = {"n_terms": int(len(df)), "n_sig": int(len(sig)),
             "top10": sorted(top10), "watch": {}}
    for w in WATCH:
        hit = df[df["Term"].str.startswith(w)]
        block["watch"][w] = (None if hit.empty else
                             {"rank": int(hit.iloc[0]["rank"]),
                              "padj": float(hit.iloc[0]["Adjusted P-value"]),
                              "overlap": hit.iloc[0]["Overlap"]})
    out[name] = block
    print("\n%-4s  %d terms, %d significant (p.adjust < 0.05)"
          % (name, len(df), len(sig)))
    for w, v in block["watch"].items():
        print("      %-52s %s" % (w[:52], "absent" if v is None else
                                  "rank %-3d padj %.1e overlap %s"
                                  % (v["rank"], v["padj"], v["overlap"])))
    time.sleep(1)

print("\ntop-10 overlap with S19")
s19_top = set(out["S19"]["top10"])
for name, _ in SETS:
    if name == "S19":
        continue
    shared = s19_top & set(out[name]["top10"])
    print("  %-4s shares %d/10 with S19: %s"
          % (name, len(shared), "; ".join(sorted(shared)) or "none"))

json.dump(out, open(R("results", "enrichment", "curation_sensitivity_kegg.json"),
                    "w", encoding="utf-8"), indent=1)
pd.concat(frames).to_csv(R("results", "enrichment", "curation_sensitivity_kegg.csv"),
                         index=False, encoding="utf-8-sig")
print("\nwrote results/enrichment/curation_sensitivity_kegg.{json,csv}")
