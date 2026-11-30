# -*- coding: utf-8 -*-
"""130_probe_candidate_ensembl_ids.py

Which Ensembl identifier carries each of the three problem genes in the authors' own count
files?  Several identifiers exist per symbol (canonical, patch, retired), so the counts in a
few samples are compared across candidates before any value is used.
"""

import glob
import gzip
import io
import os
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = r"D:\DSH Desktop\BPA与MASLD"
RAW = os.path.join(BASE, "data", "geo_cache", "GSE135251_raw")

CANDS = {
    "ACACA": ["ENSG00000278540", "ENSG00000132142", "ENSG00000278541"],
    "TNF": ["ENSG00000232810", "ENSG00000206241", "ENSG00000180200"],
    "SOD2": ["ENSG00000112096", "ENSG00000291237"],
}
ALL = {i: g for g, ids in CANDS.items() for i in ids}

files = sorted(glob.glob(os.path.join(RAW, "*.counts.txt.gz")))[:3]
print("samples inspected: %s\n" % ", ".join(os.path.basename(f).split("_")[0] for f in files))

found = {i: [] for i in ALL}
for f in files:
    with gzip.open(f, "rt", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            gid, _, c = line.rstrip("\n").partition("\t")
            gid = gid.split(".")[0]
            if gid in ALL:
                found[gid].append(int(float(c)))

for g, ids in CANDS.items():
    print("%s" % g)
    for i in ids:
        v = found[i]
        print("   %-18s %s" % (i, v if v else "not present in these files"))
    print()

# how many distinct Ensembl ids carry any count in one sample (sanity of the file layout)
f = files[0]
n_lines = 0
n_nonzero = 0
with gzip.open(f, "rt", encoding="utf-8", errors="replace") as fh:
    for line in fh:
        n_lines += 1
        parts = line.split("\t")
        if len(parts) == 2 and int(float(parts[1])) > 0:
            n_nonzero += 1
print("one sample: %d ids, %d with non-zero counts" % (n_lines, n_nonzero))
