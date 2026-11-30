# -*- coding: utf-8 -*-
"""129_rebuild_gse135251_counts.py

Rebuild a symbol-indexed count matrix for the 19 curated genes directly from the GEO raw
count archive (GSE135251_RAW.tar, one Ensembl-indexed file per sample), because the deposited
60,010-row matrix carries all-zero rows for ACACA and TNF and no row at all for SOD2.

Outputs
    data/geo_cache/GSE135251_19genes_counts.csv     counts, 216 samples
    data/geo_cache/GSE135251_19genes_cpm.csv        CPM, same layout
    data/geo_cache/GSE135251_library_sizes.csv      total counts per sample
"""

import glob
import gzip
import io
import json
import os
import sys

import pandas as pd

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = r"D:\DSH Desktop\BPA与MASLD"
RAW = os.path.join(BASE, "data", "geo_cache", "GSE135251_raw")
OUT = os.path.join(BASE, "data", "geo_cache")
GENES = ["ACACA", "ADIPOQ", "AKT1", "BCL2", "CASP3", "CRP", "FASN", "GCK", "IL1B",
         "IL6", "LDLR", "NFE2L2", "PPARA", "PPARG", "SCD", "SOD2", "SREBF1", "TNF",
         "TP53"]

# ---- Ensembl identifiers for the 19 genes (mygene, with a local fallback)
MAP_FILE = os.path.join(OUT, "GSE135251_ensembl_for_19genes.json")
if os.path.exists(MAP_FILE):
    mapping = json.load(open(MAP_FILE, encoding="utf-8"))
    print("mapping loaded from cache: %d genes" % len(mapping))
else:
    import time
    import urllib.request
    mapping = {}
    for g in GENES:
        url = ("https://rest.ensembl.org/lookup/symbol/homo_sapiens/%s"
               "?content-type=application/json" % g)
        try:
            with urllib.request.urlopen(url, timeout=30) as r:
                d = json.load(r)
            mapping[g] = [d["id"]]
        except Exception as e:
            print("  %s: lookup failed (%r)" % (g, e))
        time.sleep(0.12)
    json.dump(mapping, open(MAP_FILE, "w", encoding="utf-8"), indent=1)
    print("mapping built: %d/%d genes" % (len(mapping), len(GENES)))

want = {}
for g, ids in mapping.items():
    for i in ids:
        want[i] = g
print("Ensembl ids to extract: %d" % len(want))
missing = [g for g in GENES if g not in mapping]
if missing:
    print("no Ensembl id for: %s" % missing)

files = sorted(glob.glob(os.path.join(RAW, "*.counts.txt.gz")))
print("sample files: %d" % len(files))

counts = {}
lib = {}
for k, f in enumerate(files):
    sample = os.path.basename(f).split("_")[0]          # GSM accession
    tot = 0
    hit = {}
    with gzip.open(f, "rt", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            parts = line.rstrip("\n").split("\t")
            if len(parts) != 2:
                continue
            gid, c = parts[0], parts[1]
            try:
                ci = int(float(c))
            except ValueError:
                continue
            tot += ci
            g = want.get(gid.split(".")[0])
            if g:
                hit[g] = hit.get(g, 0) + ci
    lib[sample] = tot
    for g in GENES:
        counts.setdefault(g, {})[sample] = hit.get(g, 0)
    if (k + 1) % 40 == 0:
        print("  %d/%d files" % (k + 1, len(files)), flush=True)

mat = pd.DataFrame(counts).T                      # genes x samples
mat = mat.reindex(GENES)
mat.to_csv(os.path.join(OUT, "GSE135251_19genes_counts.csv"), encoding="utf-8")
print("\ncount matrix: %s" % str(mat.shape))
print("genes with any non-zero count: %d/%d"
      % (int((mat.sum(axis=1) > 0).sum()), len(mat)))

libs = pd.Series(lib, name="total_counts")
libs.to_csv(os.path.join(OUT, "GSE135251_library_sizes.csv"), header=True,
            encoding="utf-8")
print("library sizes: %.1f .. %.1f million"
      % (libs.min() / 1e6, libs.max() / 1e6))

cpm = mat.divide(libs.reindex(mat.columns), axis=1) * 1e6
cpm.to_csv(os.path.join(OUT, "GSE135251_19genes_cpm.csv"), encoding="utf-8")

# cross-check against the deposited matrix for a gene that was fine there
try:
    dep = pd.read_csv(os.path.join(BASE, "BPA_MASLD_Repository", "raw", "transcriptomic",
                                   "GSE135251_expression_matrix.csv"), index_col=0)
    for g in ("FASN", "SCD", "GCK"):
        if g in dep.index:
            a = mat.loc[g].reindex(sorted(mat.columns)).to_numpy(float)
            b = dep.loc[g].reindex(sorted(mat.columns)).to_numpy(float)
            print("  %-5s identical to the deposited matrix: %s (max |diff| %.0f)"
                  % (g, bool(abs(a - b).max() == 0), abs(a - b).max()))
except Exception as e:
    print("cross-check skipped: %r" % (e,))
