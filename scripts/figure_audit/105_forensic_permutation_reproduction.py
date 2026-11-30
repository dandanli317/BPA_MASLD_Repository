# -*- coding: utf-8 -*-
"""105_forensic_permutation_reproduction.py -- can Table S3's Perm p be reproduced?

Table S3 reports, for each of the 19 genes, an asymptotic Mann-Whitney p and a
"Perm p" from 10,000 label permutations.  Two genes show permutation p values far
SMALLER than the asymptotic values (GCK 0.0922 vs 0.0016, BCL2 0.2178 vs 0.0490),
which a label permutation of the same statistic cannot readily produce.  This
script recomputes both values for two genes from the deposited expression matrix.
"""

import io
import os
import re
import sys

import numpy as np
import pandas as pd
from scipy import stats

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

BASE = r"D:\DSH Desktop\BPA与MASLD"
MAT = os.path.join(BASE, "BPA_MASLD_Repository", "raw", "transcriptomic",
                   "GSE130970_expression_matrix.csv")

df = pd.read_csv(MAT, index_col=0)
print("matrix: %d genes x %d samples" % df.shape)
print("first columns:", list(df.columns[:8]))
print("sample-name pattern examples:", list(df.columns[:4]) + list(df.columns[-4:]))

# identify the control/case labels from the sample names
labels = []
for c in df.columns:
    c = str(c)
    if re.search(r"ctrl|control|normal|healthy|_C\b|\bC\d", c, re.I):
        labels.append("ctrl")
    else:
        labels.append("masld")
labels = np.array(labels)
print("label counts:", {k: int((labels == k).sum()) for k in set(labels)})

for gene in ("GCK", "BCL2", "CASP3", "CRP"):
    if gene not in df.index:
        print("%s: not in matrix index" % gene)
        continue
    v = df.loc[gene].to_numpy(float)
    a, b = v[labels == "ctrl"], v[labels == "masld"]
    asym = stats.mannwhitneyu(a, b, alternative="two-sided").pvalue
    rng = np.random.default_rng(42)
    obs = stats.mannwhitneyu(a, b, alternative="two-sided").statistic
    perm = 0
    N = 10000
    for _ in range(N):
        idx = rng.permutation(len(v))
        u = stats.mannwhitneyu(v[idx][labels == "ctrl"], v[idx][labels == "masld"],
                               alternative="two-sided").statistic
        if u <= obs:
            perm += 1
    print("  %-6s ctrl mean %8.2f  case mean %8.2f  asymptotic p %.4f  "
          "10k-permutation p %.4f" % (gene, a.mean(), b.mean(), asym, perm / N))
