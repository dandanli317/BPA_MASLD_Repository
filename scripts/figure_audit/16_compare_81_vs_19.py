#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Compare the 81-gene control enrichment against the 19-gene curated set."""
import os

import pandas as pd

BASE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                    "..", "..", ".."))
C81 = os.path.join(BASE, "results", "enrichment", "control_81",
                   "kegg_81gene_full.csv")
C19 = os.path.join(BASE, "results", "enrichment", "control_81",
                   "kegg_19gene_recheck.csv")

d81 = pd.read_csv(C81).sort_values("Adjusted P-value").reset_index(drop=True)
d19 = pd.read_csv(C19).sort_values("Adjusted P-value").reset_index(drop=True)

s81 = d81[d81["Adjusted P-value"] < 0.05]
s19 = d19[d19["Adjusted P-value"] < 0.05]
print("significant pathways:  19-gene = %d / %d   |   81-gene = %d / %d"
      % (len(s19), len(d19), len(s81), len(d81)))

d81["rank"] = d81.index + 1
d19["rank"] = d19.index + 1

print("\n=== where do the pathways the manuscript highlights land in the 81-gene set? ===")
focus = ["AMPK signaling pathway", "PPAR signaling pathway", "TNF signaling pathway",
         "Non-alcoholic fatty liver disease", "Lipid and atherosclerosis",
         "Metabolism of xenobiotics by cytochrome P450", "Glutathione metabolism",
         "Chemical carcinogenesis", "Pathways in cancer", "IL-17 signaling pathway"]
print("%-46s %-28s %-28s" % ("pathway", "19-gene (rank / p.adj)", "81-gene (rank / p.adj)"))
for f in focus:
    r19 = d19[d19["Term"] == f]
    r81 = d81[d81["Term"] == f]
    a = ("#%d  %.2g  %s" % (r19.iloc[0]["rank"], r19.iloc[0]["Adjusted P-value"],
                           r19.iloc[0]["Overlap"])) if len(r19) else "absent"
    b = ("#%d  %.2g  %s" % (r81.iloc[0]["rank"], r81.iloc[0]["Adjusted P-value"],
                           r81.iloc[0]["Overlap"])) if len(r81) else "absent"
    print("%-46s %-28s %-28s" % (f[:46], a, b))

print("\n=== top 10 of each set ===")
print("%-52s %-22s | %-52s %-22s"
      % ("19-gene", "p.adj / overlap", "81-gene", "p.adj / overlap"))
for i in range(10):
    a = d19.iloc[i]
    b = d81.iloc[i]
    print("%-52s %-22s | %-52s %-22s"
          % (str(a["Term"])[:52], "%.2g  %s" % (a["Adjusted P-value"], a["Overlap"]),
             str(b["Term"])[:52], "%.2g  %s" % (b["Adjusted P-value"], b["Overlap"])))

print("\n=== how many of the 19-gene top-10 pathways are also in the 81-gene top-10? ===")
t19 = set(d19.head(10)["Term"])
t81 = set(d81.head(10)["Term"])
print("shared: %d -> %s" % (len(t19 & t81), sorted(t19 & t81)))

print("\n=== 'Metabolism of xenobiotics by cytochrome P450' detail ===")
for tag, d in (("19-gene", d19), ("81-gene", d81)):
    r = d[d["Term"] == "Metabolism of xenobiotics by cytochrome P450"]
    if len(r):
        r = r.iloc[0]
        print("  %-8s rank #%-3d p.adj=%.3g  overlap=%s  genes=%s"
              % (tag, r["rank"], r["Adjusted P-value"], r["Overlap"],
                 str(r["Genes"])[:150]))
print("\n=== 'Glutathione metabolism' detail ===")
for tag, d in (("19-gene", d19), ("81-gene", d81)):
    r = d[d["Term"] == "Glutathione metabolism"]
    if len(r):
        r = r.iloc[0]
        print("  %-8s rank #%-3d p.adj=%.3g  overlap=%s"
              % (tag, r["rank"], r["Adjusted P-value"], r["Overlap"]))
    else:
        print("  %-8s absent" % tag)
