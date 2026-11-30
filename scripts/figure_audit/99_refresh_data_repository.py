#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""99_refresh_data_repository.py -- make the deposited repository match the paper.

The deposit was last built before the 50 ns revision, so it was missing most of
what the manuscript now depends on.  This script:

  1. mirrors every numbered audit/figure script (scripts 01-98) into
     `scripts/figure_audit/`, replacing the stale pre-revision copies;
  2. adds `data/supplementary_tables/` -- the 15 CSV tables behind Supplementary
     Tables S1A-S10 plus their supporting data;
  3. moves the MM-PBSA material out of the deposit
     (`data/md_simulation/mmpbsa/`, `data/md50/mmpbsa/`, `inputs/md/mmpbsa.in`)
     to `_archive/deposit_excluded_mmpbsa/`: the manuscript states that no
     free-energy calculation is attempted, so shipping unusable MM-PBSA output
     in the deposit would contradict the paper;
  4. writes `provenance/SOFTWARE_VERSIONS.md`;
  5. updates README (counts, Tables S1-S10, environment versions, exclusions);
  6. rebuilds MANIFEST.csv and BPA_MASLD_Repository.zip.
"""

import csv
import hashlib
import io
import os
import re
import shutil
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))))


def R(*p):
    return os.path.join(BASE, *p)


REPO = R("BPA_MASLD_Repository")
ARCHIVE = R("_archive", "deposit_excluded_mmpbsa")
LIVE_AUDIT = R("CBI_submission", "scripts", "figure_audit")
REPO_AUDIT = os.path.join(REPO, "scripts", "figure_audit")
SUPP_SRC = R("manuscript", "supplemental")
SUPP_DST = os.path.join(REPO, "data", "supplementary_tables")

print("1. mirror the current figure/audit scripts")
shutil.os.makedirs(REPO_AUDIT, exist_ok=True)
copied = updated = 0
for f in sorted(os.listdir(LIVE_AUDIT)):
    if not f.endswith(".py") or f.startswith("_probe"):
        continue
    src, dst = os.path.join(LIVE_AUDIT, f), os.path.join(REPO_AUDIT, f)
    new = open(src, "rb").read()
    old = open(dst, "rb").read() if os.path.isfile(dst) else None
    if old == new:
        continue
    open(dst, "wb").write(new)
    if old is None:
        copied += 1
    else:
        updated += 1
print("   %d new, %d updated in scripts/figure_audit (%d total .py)"
      % (copied, updated, len([x for x in os.listdir(REPO_AUDIT) if x.endswith('.py')])))

print("2. add the supplementary tables")
os.makedirs(SUPP_DST, exist_ok=True)
n_supp = 0
for f in sorted(os.listdir(SUPP_SRC)):
    src = os.path.join(SUPP_SRC, f)
    if os.path.isfile(src):
        shutil.copy2(src, os.path.join(SUPP_DST, f))
        n_supp += 1
print("   %d files in data/supplementary_tables/" % n_supp)

print("3. move the MM-PBSA material out of the deposit")
os.makedirs(ARCHIVE, exist_ok=True)
MOVES = [
    os.path.join(REPO, "data", "md_simulation", "mmpbsa"),
    os.path.join(REPO, "data", "md50", "mmpbsa"),
    os.path.join(REPO, "inputs", "md", "mmpbsa.in"),
    os.path.join(REPO, "scripts", "md50", "53_write_mmpbsa_package_and_conclusion.py"),
]
for p in MOVES:
    if not os.path.exists(p):
        print("   absent: %s" % os.path.relpath(p, BASE))
        continue
    dst = os.path.join(ARCHIVE, os.path.relpath(p, REPO).replace(os.sep, "__"))
    if os.path.isdir(p):
        if os.path.isdir(dst):
            shutil.rmtree(dst)
        shutil.move(p, dst)
    else:
        shutil.move(p, dst)
    print("   moved %s -> _archive/deposit_excluded_mmpbsa/%s"
          % (os.path.relpath(p, REPO), os.path.basename(dst)))

print("4. write provenance/SOFTWARE_VERSIONS.md")
SW = """# Software and versions used for the analyses in this deposit

## Simulation and docking engines

| Tool | Version | Where used |
|---|---|---|
| GROMACS | 2026.3 | 50 ns NPT production of the BPA-PPARG complex (`inputs/md/md.mdp`) |
| GROMACS | 2021.4 | earlier 3.077 ns apo PPARG control (`inputs/md/md_50ns_apo_legacy.mdp`); engine version and integration settings differ, so the two runs are not quantitatively comparable |
| AutoDock Vina | 1.2.7 | BPA-PPARG docking, 28-analogue virtual screening (5 seeds: 42, 123, 456, 789, 1011) |
| AutoDockTools | 1.5.7 | receptor preparation, Gasteiger charges |
| ACPYPE | 2023.10.27 | BPA parameterisation (GAFF2, AM1-BCC charges; `inputs/md/bpa.itp`) |
| AmberTools | tleap / antechamber / sqm | ligand parameterisation and complex assembly |

## Force fields and models

AMBER99SB-ILDN (protein), GAFF2 (BPA), TIP3P (water), AM1-BCC charges, PME
electrostatics (r_coulomb = r_vdw = 1.0 nm), V-rescale thermostat, C-rescale
barostat (50 ns run); Reaction-Field electrostatics for the earlier apo control.

## Analysis environment (Python 3.14.3)

| Package | Version |
|---|---|
| numpy | 2.4.2 |
| pandas | 3.0.1 |
| scipy | 1.17.1 |
| matplotlib | 3.10.8 |
| MDTraj | 1.11.1 (trajectory analysis; `image_molecules()` before C-alpha superposition) |
| MDAnalysis | 2.9.0 |
| panedr | 0.8.0 (reads `md.edr`) |
| RDKit | 2026.3.3 (ligand library, MMFF94 optimisation, descriptors) |
| networkx | 3.6.1 (PPI network, spring layout seed 42) |
| Pillow | 12.1.1 (PNG/TIFF assembly) |
| openpyxl | 3.1.5 (supplementary workbook) |
| gseapy | 1.3.1 (independent validation of the enrichment calls) |

R: enrichR 3.4 and clusterProfiler were used for the KEGG/GO enrichment calls
(`scripts/pipeline/enrichment_analysis.R`,
`scripts/pipeline/enrichment_analysis_clusterProfiler.R`).

Document build: pandoc 3.12.1 (manuscript, supplementary materials, DOCX).

## Web services

CTD batchQuery REST API (BPA C006780 / MASLD MESH:D065626), STRING v12.0 REST API,
Enrichr (maayanlab.cloud), NCBI GEO (GSE135251, GSE130970), RCSB PDB (2PRG).

## Deliberately not deposited

* MM-PBSA / gmx_MMPBSA output: the manuscript reports no free-energy calculation;
  the earlier dry-trajectory run was unusable (BPA 62-68 A from the protein in all
  101 frames) and has been removed from the deposit rather than shipped as a
  misleading result.  It is retained in the working workspace under
  `_archive/deposit_excluded_mmpbsa/`.
* The OpenMM attempt under `scripts/md_openmm/` is kept only for traceability and
  is not the source of any reported number.
"""
open(os.path.join(REPO, "provenance", "SOFTWARE_VERSIONS.md"), "w",
     encoding="utf-8", newline="\n").write(SW)
print("   written (%d chars)" % len(SW))

print("5. update README")
readme_path = os.path.join(REPO, "README.md")
readme = open(readme_path, encoding="utf-8").read()

reps = [
    ("It contains every computational script, the data processing pipelines, the cached\n"
     "source data and the analysis results behind Figures 1-6, Figures S1-S3 and\n"
     "Supplementary Tables S1-S8.\n",
     "It contains every computational script, the data processing pipelines, the cached\n"
     "source data and the analysis results behind Figures 1-6, Figures S1-S5 and\n"
     "Supplementary Tables S1-S10.\n"),
    ("11. gmx_MMPBSA 1.6.5 -> `data/md_simulation/mmpbsa/md_run/FINAL_RESULTS_MMPBSA.dat`\n"
     "12. `scripts/pipeline/transcriptomic_analysis.py` -> `data/transcriptomic/`",
     "11. `scripts/pipeline/transcriptomic_analysis.py` -> `data/transcriptomic/`"),
    ("13. `scripts/figures/generate_figures.py` -> Figures 1-6 and S1-S3\n"
     "14. `scripts/figure_audit/35_verify_final_state.py` -> verifies the whole manuscript",
     "12. `scripts/figures/generate_figures.py` -> Figures 1-6 and S1-S3 (600 dpi raster\n"
     "    plus vector PDF; panel headings in the form \"A. Title\")\n"
     "13. `scripts/figure_audit/69_panel_letter_with_title.py`,\n"
     "    `scripts/figure_audit/81_upgrade_figures_600dpi_and_pdf.py` -> Figures 5, S4, S5\n"
     "    and the submitted artwork set\n"
     "14. `scripts/figure_audit/92_package_supplementary_tables.py` -> the supplementary\n"
     "    table upload package (`data/supplementary_tables/` holds the same CSVs)\n"
     "15. `scripts/figure_audit/35_verify_final_state.py` -> verifies the whole manuscript"),
    ("* Python 3.10 (numpy, pandas, scipy, matplotlib, seaborn, RDKit)\n"
     "* MDTraj 1.11, MDAnalysis 2.9.0",
     "* Python 3.14.3 (numpy 2.4.2, pandas 3.0.1, scipy 1.17.1, matplotlib 3.10.8, RDKit 2026.3.3)\n"
     "* MDTraj 1.11.1, MDAnalysis 2.9.0, panedr 0.8.0"),
    ("* gmx_MMPBSA 1.6.5\n"
     "* ACPYPE 2023.10.27, AmberTools (tleap, antechamber, sqm) with ff19SB + GAFF2",
     "* ACPYPE 2023.10.27, AmberTools (tleap, antechamber, sqm) with AMBER99SB-ILDN + GAFF2\n"
     "* pandoc 3.12.1 (DOCX build); see `provenance/SOFTWARE_VERSIONS.md`"),
    ("* `MANIFEST.csv` lists every file with its original workspace path and SHA-256.",
     "* `MANIFEST.csv` lists every file with its original workspace path and SHA-256.\n"
     "* **MM-PBSA output is deliberately not deposited.** The manuscript reports no\n"
     "  free-energy calculation, and the earlier run (a dry trajectory in which BPA sat\n"
     "  62-68 A from the protein in all 101 frames) produced meaningless numbers. Those\n"
     "  files are kept in the working workspace under `_archive/deposit_excluded_mmpbsa/`."),
]
for old, new in reps:
    if new in readme:
        continue
    n = readme.count(old)
    if n != 1:
        print("   WARN %d match(es) for %r" % (n, old[:60]))
        continue
    readme = readme.replace(old, new)

# section 7: supplementary tables and artwork
SECTION7 = """

## 7. Supplementary tables (S1-S10) and submitted artwork

`data/supplementary_tables/` holds the machine-readable version of every numbered
supplementary table in the supplement, plus the supporting data behind the
summary tables:

| Manuscript label | File | Rows |
|---|---|---|
| Table S1A-S1D | `Table_S1A_curated_genes_19.csv` ... `Table_S1D_excluded_step3_36.csv` | 19 / 36 / 1 / 36 |
| Table S2 | `Table_S2_literature_support_11_genes.csv` | 11 |
| Table S3 | `Table_S3_GSE130970_differential_expression_19_genes.csv` | 19 |
| Table S4 | `Table_S4_KEGG_19gene_full_170.csv` | 170 (111 significant) |
| Table S5 | `Table_S5_KEGG_81gene_control_top15.csv` | 15 (+ full 235-term file) |
| Table S6 | `Table_S6_GO_BP_19gene_significant_675.csv` | 675 |
| Table S7A-S7C | `Table_S7A_MD_structural_stability.csv`, `Table_S7B_...`, `Table_S7C_...` | 14 / 6 / 18 |
| Table S8 | `Table_S8_virtual_screening_28_analogs.csv` | 28 |
| Table S9 | `Table_S9_GSE135251_differential_expression_19_genes.csv` | 19 |
| Table S10 | `Table_S10_cross_dataset_concordance_19_genes.csv` | 19 |

The submitted figures themselves (PNG/TIFF at 600 dpi plus vector PDF) are part of
the journal submission package, not of this deposit; the data they are drawn from,
and the scripts that draw them, are here (`data/`, `scripts/figure_audit/`,
`scripts/figures/`, `scripts/md50/`).
"""
if "## 7. Supplementary tables" not in readme:
    readme = readme.rstrip("\n") + SECTION7

open(readme_path, "w", encoding="utf-8", newline="\n").write(readme)
print("   README now %d chars" % len(readme))

print("6. rebuild MANIFEST.csv and the archive")


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


rows, total = [], 0
for r, dirs, files in os.walk(REPO):
    dirs[:] = sorted(d for d in dirs if d not in {"__pycache__", ".piptmp", ".git"})
    for f in sorted(files):
        p = os.path.join(r, f)
        rel = os.path.relpath(p, REPO).replace(os.sep, "/")
        if rel == "MANIFEST.csv":
            continue
        rows.append({"repository_path": rel, "original_workspace_path": "",
                     "bytes": os.path.getsize(p), "sha256": sha(p)})
        total += os.path.getsize(p)
with open(os.path.join(REPO, "MANIFEST.csv"), "w", encoding="utf-8-sig",
          newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=["repository_path", "original_workspace_path",
                                       "bytes", "sha256"])
    w.writeheader()
    w.writerows(rows)
print("   MANIFEST.csv: %d entries, %.1f MB of content" % (len(rows), total / 1e6))

ZIP = R("BPA_MASLD_Repository.zip")
tmp = ZIP + ".tmp"
n = 0
import zipfile
with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
    for r, dirs, files in os.walk(REPO):
        dirs[:] = sorted(d for d in dirs if d not in {"__pycache__", ".piptmp", ".git"})
        for f in sorted(files):
            full = os.path.join(r, f)
            arc = os.path.relpath(full, os.path.dirname(REPO)).replace(os.sep, "/")
            zf.write(full, arc)
            n += 1
os.replace(tmp, ZIP)
print("   %s: %d entries, %.1f MB" % (os.path.basename(ZIP), n, os.path.getsize(ZIP) / 1e6))

# header count in the README
files_now = n
mb_now = total / 1e6
readme = open(readme_path, encoding="utf-8").read()
readme = re.sub(r"Built [0-9-]+ from the live workspace\. \d+ files, [\d.]+ MB\.",
                "Built 2026-11-11 from the live workspace. %d files, %.1f MB."
                % (files_now, mb_now), readme)
readme = re.sub(r"Built [0-9-]+ from the live workspace\.", "Built 2026-11-11 from the live workspace.", readme)
open(readme_path, "w", encoding="utf-8", newline="\n").write(readme)
print("   README header: %d files, %.1f MB" % (files_now, mb_now))
print("\ndone")
