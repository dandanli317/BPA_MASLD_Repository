# -*- coding: utf-8 -*-
"""Probe: sample labels from GEO series matrices, and the scale of the expression matrices."""

import gzip
import io
import os
import re
import sys

import numpy as np
import pandas as pd

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

BASE = r"D:\DSH Desktop\BPA与MASLD"
GEO = os.path.join(BASE, "data", "geo_cache")
RAW = os.path.join(BASE, "BPA_MASLD_Repository", "raw", "transcriptomic")


def series_lines(path):
    with gzip.open(path, "rt", encoding="utf-8", errors="replace") as f:
        return f.read().splitlines()


for acc in ("GSE130970", "GSE135251"):
    lines = series_lines(os.path.join(GEO, "%s_series_matrix.txt.gz" % acc))
    print("=" * 80)
    print(acc, "lines:", len(lines))
    for tag in ("!Sample_title", "!Sample_geo_accession", "!Sample_characteristics_ch1"):
        hits = [l for l in lines if l.startswith(tag)]
        print("  %s : %d line(s)" % (tag, len(hits)))
        for h in hits[:6]:
            print("     " + h[:150])
    print()

mat = pd.read_csv(os.path.join(RAW, "GSE130970_expression_matrix.csv"), index_col=0)
print("GSE130970 matrix", mat.shape, "dtype", mat.dtypes.iloc[0])
print("  value range %.2f .. %.2f ; integer-valued: %s"
      % (np.nanmin(mat.values), np.nanmax(mat.values),
         bool(np.allclose(mat.values, np.round(mat.values), equal_nan=True))))
print("  genes of interest:", [g for g in ("ACACA", "SOD2", "TNF", "FASN", "GCK")
                                 if g in mat.index])
print("  duplicate index entries:", int(mat.index.duplicated().sum()))

mat2 = pd.read_csv(os.path.join(RAW, "GSE135251_expression_matrix.csv"), index_col=0)
print("\nGSE135251 matrix", mat2.shape, "dtype", mat2.dtypes.iloc[0])
print("  value range %.2f .. %.2f ; integer-valued: %s"
      % (np.nanmin(mat2.values), np.nanmax(mat2.values),
         bool(np.allclose(mat2.values, np.round(mat2.values), equal_nan=True))))
print("  index head:", list(mat2.index[:5]))
for g in ("ACACA", "SOD2", "TNF", "FASN", "GCK", "IL6", "PPARA"):
    if g in mat2.index:
        row = mat2.loc[g].to_numpy(float)
        print("   %-6s nonzero %3d/%3d  max %.3f  mean %.4f"
              % (g, int((row > 0).sum()), row.size, row.max(), row.mean()))
    else:
        print("   %-6s absent from index" % g)
