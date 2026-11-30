#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""131_restore_three_genes.py -- rebuild the GSE135251 matrix with ACACA, TNF and SOD2.

Why this is needed
------------------
The deposited matrix carries an all-zero ACACA row, an all-zero TNF row and no SOD2 row, so
the transcriptomic analysis had to report those three genes as not determined.  The counts
themselves exist in the authors' own raw files (GSE135251_RAW.tar, one Ensembl-indexed file
per sample).  Probing the candidate identifiers (script 130) shows which one carries the gene:

    ACACA  ENSG00000278540    (the sibling ENSG00000278541 is all zero)
    TNF    ENSG00000232810
    SOD2   ENSG00000112096    (the patch identifier ENSG00000291237 is absent)

so the zero rows are an identifier-selection artefact, not absent expression.

This script writes a corrected count matrix: the deposited values for every other gene, and
the raw counts for these three.  It also reports the group means so the effect of the repair
is visible before the statistics are rerun.
"""

import glob
import gzip
import io
import os
import sys

import numpy as np
import pandas as pd

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = r"D:\DSH Desktop\BPA与MASLD"
RAW = os.path.join(BASE, "data", "geo_cache", "GSE135251_raw")
DEP = os.path.join(BASE, "BPA_MASLD_Repository", "raw", "transcriptomic",
                   "GSE135251_expression_matrix.csv")
OUT = os.path.join(BASE, "results", "transcriptomic_reanalysis")
os.makedirs(OUT, exist_ok=True)

RESTORE = {"ACACA": "ENSG00000278540", "TNF": "ENSG00000232810", "SOD2": "ENSG00000112096"}

dep = pd.read_csv(DEP, index_col=0)
dep.columns = [str(c) for c in dep.columns]
print("deposited matrix: %s" % str(dep.shape))

files = sorted(glob.glob(os.path.join(RAW, "*.counts.txt.gz")))
assert len(files) == 216, len(files)
samples = [os.path.basename(f).split("_")[0] for f in files]

collected = {g: {} for g in RESTORE}
for f, s in zip(files, samples):
    with gzip.open(f, "rt", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            gid, _, c = line.rstrip("\n").partition("\t")
            gid = gid.split(".")[0]
            for g, want in RESTORE.items():
                if gid == want:
                    collected[g][s] = int(float(c))
print("samples with a value restored: %s"
      % ", ".join("%s %d/216" % (g, len(v)) for g, v in collected.items()))

fix = pd.DataFrame(collected).T.reindex(columns=samples).fillna(0).astype(float)
fix.to_csv(os.path.join(OUT, "GSE135251_restored_counts_3genes.csv"), encoding="utf-8")

mat = dep.copy()
mat = mat.drop(index=[g for g in RESTORE if g in mat.index], errors="ignore")
mat = pd.concat([mat, fix])
print("corrected matrix: %s (three genes restored)" % str(mat.shape))
mat.to_csv(os.path.join(OUT, "GSE135251_counts_corrected.csv"), encoding="utf-8")

# ------------------------------------------------------------------ effect preview
lab = pd.read_csv(os.path.join(OUT, "GSE135251_sample_labels.csv"), encoding="utf-8-sig")
groups = lab.set_index("sample")["group"].reindex(mat.columns)
print("labels matched to columns: %d/%d" % (int(groups.notna().sum()), mat.shape[1]))
libs = mat.sum(axis=0)
cpm = mat.divide(libs, axis=1) * 1e6
logcpm = np.log2(cpm + 1)

print("\n%-7s %10s %10s %10s %10s" % ("gene", "ctrl CPM", "case CPM", "log2FC", "n zero"))
for g in RESTORE:
    a = cpm.loc[g][(groups == "Control").to_numpy()].mean()
    b = cpm.loc[g][(groups == "NAFLD").to_numpy()].mean()
    fc = np.log2((b + 1) / (a + 1))
    print("%-7s %10.2f %10.2f %10.3f %10d"
          % (g, a, b, fc, int((mat.loc[g] == 0).sum())))
print("\nwrote:\n  %s\n  %s"
      % (os.path.join(OUT, "GSE135251_counts_corrected.csv"),
         os.path.join(OUT, "GSE135251_restored_counts_3genes.csv")))
