#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""137_deposit_bclass_artefacts.py -- put the B-class re-analyses into the repository.

The repository has to carry what the revised manuscript now reports, otherwise the Data
Availability statement is wrong.  This adds

    scripts/figure_audit/          the new analysis scripts (113-136)
    data/transcriptomic_reanalysis/  label vectors, corrected GSE135251 matrix, per-gene
                                     statistics, concordance, metadata
    data/enrichment/curation_sensitivity_*   the nested-set enrichment behind Table S1E
    data/virtual_screening/vs_sensitivity_*  the convergence analysis behind Table S8
    data/transcriptomic/GSE130970_NAS_kruskal_BH.csv  the corrected NAS tests

then rebuilds MANIFEST.csv and the zip.
"""

import csv
import hashlib
import io
import os
import re
import shutil
import sys
import zipfile

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = r"D:\DSH Desktop\BPA与MASLD"
REPO = os.path.join(BASE, "BPA_MASLD_Repository")

TO_COPY = [
    # source directory, destination directory, filename filter
    (os.path.join(BASE, "CBI_submission", "scripts", "figure_audit"),
     os.path.join(REPO, "scripts", "figure_audit"),
     lambda f: re.match(r"^(1[0-4][0-9])_.*\.py$", f) is not None),
    (os.path.join(BASE, "results", "transcriptomic_reanalysis"),
     os.path.join(REPO, "data", "transcriptomic_reanalysis"), None),
    (os.path.join(BASE, "results", "enrichment"),
     os.path.join(REPO, "data", "enrichment"),
     lambda f: f.startswith("curation_sensitivity_")),
    (os.path.join(BASE, "results", "virtual_screening"),
     os.path.join(REPO, "data", "virtual_screening"),
     lambda f: f.startswith("vs_sensitivity_")),
    (os.path.join(BASE, "results", "transcriptomic"),
     os.path.join(REPO, "data", "transcriptomic"),
     lambda f: f == "GSE130970_NAS_kruskal_BH.csv"),
    (os.path.join(BASE, "data", "geo_cache"),
     os.path.join(REPO, "data", "geo_cache"),
     lambda f: f in ("GSE130970_sample_labels.csv", "GSE135251_series_matrix.txt.gz",
                     "GSE130970_series_matrix.txt.gz",
                     "GSE135251_ENSEMBL_for_19genes.json",
                     "GSE135251_ensembl_for_19genes.json")),
    (os.path.join(BASE, "results", "docking"),
     os.path.join(REPO, "data", "docking_analysis"),
     lambda f: f.startswith("md_vs_crystal")),
    (os.path.join(BASE, "results", "md50"),
     os.path.join(REPO, "data", "md50"),
     lambda f: f in ("contacts_recomputed.csv", "topology_from_top.pdb")),
]

copied = 0
for src, dst, filt in TO_COPY:
    if not os.path.isdir(src):
        print("  skip (no such directory): %s" % src)
        continue
    os.makedirs(dst, exist_ok=True)
    for f in sorted(os.listdir(src)):
        p = os.path.join(src, f)
        if not os.path.isfile(p) or f.startswith("_"):
            continue
        if filt and not filt(f):
            continue
        shutil.copy2(p, os.path.join(dst, f))
        copied += 1
print("files copied into the deposit: %d" % copied)

# ------------------------------------------------------------------ README note
README = os.path.join(REPO, "README.md")
s = open(README, encoding="utf-8").read()
BLOCK = """
## Re-analysis added in revision (B-class fixes)

The transcriptomic and virtual-screening analyses were redone in revision. What changed and
where the supporting files live:

- `data/transcriptomic_reanalysis/` holds the Control/NAFLD label vectors recovered from the GEO
  series matrices (`GSE130970_sample_labels.csv`, `GSE135251_sample_labels.csv`), the corrected
  GSE135251 count matrix (`GSE135251_counts_corrected.csv`, 60,011 x 216) in which the ACACA,
  TNF and SOD2 rows were rebuilt from the raw per-sample counts because the deposited matrix had
  taken a sibling or patch Ensembl entry, the per-gene statistics
  (`differential_expression_reanalysis.csv`), the concordance table and the analysis metadata.
- `data/enrichment/curation_sensitivity_kegg.{csv,json}` is the nested-set enrichment (81, 45,
  44, 19 genes) behind Supplementary Table S1E, showing that the lipid and inflammatory themes
  are already present before functional curation.
- `data/virtual_screening/vs_sensitivity.{csv,json}` is the seed-convergence analysis behind
  Supplementary Table S8: 22 of 28 compounds have a seed range <= 1.0 kcal/mol, the converged
  set spans 1.73 kcal/mol, and the TPSA association quoted in Section 3.9 is computed there.
- `data/transcriptomic/GSE130970_NAS_kruskal_BH.csv` adds Benjamini-Hochberg control across the
  19 genes to the NAS-stratified Kruskal-Wallis tests.
- `data/geo_cache/` keeps the two GEO series matrices and the Ensembl mapping used to rebuild the
  three genes, so the label recovery can be reproduced offline.
- `scripts/figure_audit/113-136` are the scripts that produce all of the above.

"""
if "Re-analysis added in revision" not in s:
    s = s.rstrip() + "\n" + BLOCK
    open(README, "w", encoding="utf-8", newline="").write(s)
    print("README extended")

# ------------------------------------------------------------------ MANIFEST + zip
rows = []
for root, _dirs, files in os.walk(REPO):
    for f in files:
        p = os.path.join(root, f)
        rel = os.path.relpath(p, REPO).replace(os.sep, "/")
        if rel in ("MANIFEST.csv",) or rel.endswith(".zip"):
            continue
        h = hashlib.sha256()
        with open(p, "rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b""):
                h.update(chunk)
        rows.append({"repository_path": rel, "bytes": os.path.getsize(p),
                     "sha256": h.hexdigest()})
rows.sort(key=lambda r: r["repository_path"])
with open(os.path.join(REPO, "MANIFEST.csv"), "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["repository_path", "bytes", "sha256"])
    w.writeheader()
    w.writerows(rows)
total = sum(r["bytes"] for r in rows)
print("MANIFEST rebuilt: %d files, %.1f MB" % (len(rows), total / 1e6))

ZIP = os.path.join(BASE, "BPA_MASLD_Repository.zip")
if os.path.exists(ZIP):
    os.remove(ZIP)
with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
    for r in rows:
        z.write(os.path.join(REPO, r["repository_path"].replace("/", os.sep)),
                r["repository_path"])
    z.write(os.path.join(REPO, "MANIFEST.csv"), "MANIFEST.csv")
print("zip rebuilt: %.1f MB" % (os.path.getsize(ZIP) / 1e6))
