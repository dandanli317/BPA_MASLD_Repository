#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""45_build_data_repository.py

The Data Availability statement promises a "project repository" containing

  * all computational scripts,
  * data processing pipelines,
  * analysis results,
  * the cached CTD gene data,
  * the STRING PPI network data,

and states that the docking pose and the GROMACS input files are in the
supplementary materials.  This script gathers exactly that material into one
self-contained, indexed folder:

    BPA_MASLD_Repository/
        README.md          how every Data Availability sentence maps to a folder
        MANIFEST.csv       every file with size and SHA-256
        scripts/           analysis scripts and pipelines
        data/              processed results and cached source data
        inputs/            MD control files, docking poses and structures
        raw/               large binaries needed to re-derive the MD/RNA-seq results
        provenance/        query records and run logs

Excluded: the TAP_*.zip archives themselves, the superseded July intermediates
(_archive/), GROMACS/Emacs `#file#` backups, __pycache__, .lock files, the
abandoned manuscript/figures TIFFs, and CBI_submission/data (an exact duplicate
of results/ kept only for the journal package).
"""
import csv
import hashlib
import os
import shutil
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                    "..", "..", ".."))
OUT = os.path.join(BASE, "BPA_MASLD_Repository")

# ---------------------------------------------------------------- what to take
# (source path, destination subfolder, kind)
SOURCES = [
    ("results/ctd",                 "data/ctd",              "tree"),
    ("results/string",              "data/string",           "tree"),
    ("results/enrichment",          "data/enrichment",       "tree"),
    ("results/docking",             "data/docking",          "tree"),
    ("results/docking_ffar2",       "data/docking_ffar2",    "tree"),
    ("results/binding_analysis",    "data/binding_analysis", "tree"),
    ("results/virtual_screening",   "data/virtual_screening", "tree"),
    ("results/md_simulation",       "data/md_simulation",    "tree"),
    ("results/transcriptomic",      "data/transcriptomic",   "tree"),
    ("md_5ns_openmm",               "scripts/md_openmm",     "tree"),
    ("md_50ns_package",             "scripts/md_gromacs",    "tree"),
    ("CBI_submission/scripts/pipeline",        "scripts/pipeline",      "tree"),
    ("CBI_submission/scripts/pbc_correction",  "scripts/pbc_correction", "tree"),
    ("CBI_submission/scripts/figure_audit",    "scripts/figure_audit",   "tree"),
    ("manuscript/generate_figures.py", "scripts/figures/generate_figures.py", "file"),
]

SUPP_FILES = [  # promised as "included in the supplementary materials"
    ("CBI_submission/supplementary/md_50ns.mdp", "inputs/md/md_50ns.mdp"),
    ("CBI_submission/supplementary/nvt.mdp",     "inputs/md/nvt.mdp"),
    ("CBI_submission/supplementary/npt.mdp",     "inputs/md/npt.mdp"),
    ("CBI_submission/supplementary/em.mdp",      "inputs/md/em.mdp"),
    ("CBI_submission/supplementary/run_md.py",   None),   # withdrawn (OpenMM, unused)
    ("results/md_simulation/run/mdout.mdp",      "inputs/md/mdout_gromacs_used.mdp"),
    ("results/md_simulation/mmpbsa/md_run/mmpbsa.in", "inputs/md/mmpbsa.in"),
    ("results/md_simulation/mmpbsa/mmpbsa.in",   None),
    ("results/md_simulation/mmpbsa/tleap.in",    "inputs/md/tleap_complex.in"),
    ("results/md_simulation/mmpbsa/complex.pdb", "inputs/docking/complex_with_BPA.pdb"),
    ("results/md_simulation/mmpbsa/bpa_docked.pdb", "inputs/docking/BPA_docked_pose.pdb"),
    ("results/md_simulation/mmpbsa/bpa_gaff.mol2", "inputs/docking/BPA_gaff.mol2"),
    ("results/md_simulation/mmpbsa/bpa.frcmod",  "inputs/docking/BPA.frcmod"),
    ("results/docking/docking_summary_corrected.csv", "data/docking/docking_summary_corrected.csv"),
]

PROVENANCE = [
    ("CBI_submission/supplementary/CTD_QUERY_RECORD.md",   "provenance/CTD_QUERY_RECORD.md"),
    ("CBI_submission/supplementary/STRING_QUERY_RECORD.md", "provenance/STRING_QUERY_RECORD.md"),
    ("results/ctd/CTD_QUERY_RECORD.md",                    None),
    ("results/string/STRING_QUERY_RECORD.md",              None),
    ("results/enrichment/control_81/RUN_LOG.md",           "provenance/KEGG_control_81_RUN_LOG.md"),
    ("results/transcriptomic/pipeline_metadata.json",      "provenance/transcriptomic_pipeline_metadata.json"),
    ("results/ctd/fetch_metadata.json",                    "provenance/CTD_fetch_metadata.json"),
    ("results/string/string_fetch_metadata.json",          "provenance/STRING_fetch_metadata.json"),
    ("results/md_simulation/pbc_corrected/md_summary_pbc_corrected.json",
     "provenance/MD_pbc_corrected_summary.json"),
    ("results/md_simulation/README.md",                    "provenance/MD_README_original.md"),
    ("results/md_simulation/CPU_PERFORMANCE_OPTIMIZATION.md",
     "provenance/MD_CPU_PERFORMANCE_OPTIMIZATION.md"),
]

SCRIPTS_EXTRA = [
    ("results/ctd/fetch_ctd_data.py",                    "scripts/ctd/fetch_ctd_data.py"),
    ("results/string/fetch_string_network.py",           "scripts/string/fetch_string_network.py"),
    ("results/string/run_null_model.py",                 "scripts/string/run_null_model.py"),
    ("results/transcriptomic/transcriptomic_analysis.py", "scripts/transcriptomic/transcriptomic_analysis.py"),
    ("results/md_simulation/md_analysis.py",             "scripts/md/md_analysis.py"),
    ("results/md_simulation/run_analysis.sh",            "scripts/md/run_analysis.sh"),
    ("results/md_simulation/mmpbsa/md_run/make_index.sh", "scripts/md/make_index.sh"),
]

# large binaries -> raw/ ; they are what the derived results were computed from
RAW = [
    ("results/md_simulation/run/md_50ns.xtc",        "raw/md/apo_md_50ns.xtc"),
    ("results/md_simulation/mmpbsa/md_run/nvt.xtc",  "raw/md/complex_nvt.xtc"),
    ("results/transcriptomic/GSE130970_expression_matrix.csv",
     "raw/transcriptomic/GSE130970_expression_matrix.csv"),
    ("results/transcriptomic/GSE135251_expression_matrix.csv",
     "raw/transcriptomic/GSE135251_expression_matrix.csv"),
]

EXCLUDE_DIRS = {"__pycache__", ".piptmp", ".git", "_archive"}
EXCLUDE_SUFFIX = (".pyc", ".lock", ".npz")
EXCLUDE_NAME_PREFIX = ("#",)

# these are copied into raw/ only, so they must not be duplicated by the tree walk
RAW_SOURCES = {src for src, _ in RAW}


def keep(name):
    if name.startswith(EXCLUDE_NAME_PREFIX) and name.endswith("#"):
        return False
    if name.endswith(EXCLUDE_SUFFIX):
        return False
    return True


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


records = []   # (repo_relpath, source_relpath, size)


def add(src_rel, dst_rel, size):
    records.append((dst_rel.replace(os.sep, "/"), src_rel.replace(os.sep, "/"), size))


def copy_file(src_rel, dst_rel):
    src = os.path.join(BASE, src_rel.replace("/", os.sep))
    if not os.path.isfile(src):
        return False
    dst = os.path.join(OUT, dst_rel.replace("/", os.sep))
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copy2(src, dst)
    add(src_rel, dst_rel, os.path.getsize(src))
    return True


def copy_tree(src_rel, dst_rel):
    root = os.path.join(BASE, src_rel.replace("/", os.sep))
    n = 0
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in EXCLUDE_DIRS]
        for f in sorted(fns):
            if not keep(f):
                continue
            full = os.path.join(dp, f)
            rel = os.path.relpath(full, root)
            src = os.path.join(src_rel, rel).replace(os.sep, "/")
            if src in RAW_SOURCES:
                continue          # copied to raw/ instead
            if copy_file(src, os.path.join(dst_rel, rel)):
                n += 1
    return n


def main():
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)

    print("copying trees ...")
    for src, dst, kind in SOURCES:
        if kind == "tree":
            n = copy_tree(src, dst)
            print("  %-34s -> %-28s %4d files" % (src, dst, n))
        else:
            ok = copy_file(src, dst)
            print("  %-34s -> %-28s %s" % (src, dst, "ok" if ok else "MISSING"))

    print()
    print("copying inputs / provenance / scripts ...")
    for group, label in ((SUPP_FILES, "input"), (PROVENANCE, "provenance"),
                         (SCRIPTS_EXTRA, "script")):
        for src, dst in group:
            if dst is None:
                continue
            ok = copy_file(src, dst)
            print("  %-9s %-58s %s" % (label, src, "ok" if ok else "MISSING"))

    print()
    print("copying raw binaries ...")
    for src, dst in RAW:
        ok = copy_file(src, dst)
        print("  %-58s %s %.1f MB" % (src, "ok" if ok else "MISSING",
                                      os.path.getsize(os.path.join(BASE, src.replace("/", os.sep))) / 1e6
                                      if ok else 0))

    # ------------------------------------------------------------- manifest
    man = os.path.join(OUT, "MANIFEST.csv")
    with open(man, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["repository_path", "original_workspace_path", "bytes", "sha256"])
        for dst, src, size in sorted(records):
            w.writerow([dst, src, size, sha256(os.path.join(OUT, dst.replace("/", os.sep)))])

    total = sum(r[2] for r in records)
    print()
    print("files copied : %d" % len(records))
    print("total size   : %.1f MB" % (total / 1e6))
    print("manifest     : MANIFEST.csv")

    write_readme(total)
    audit()


def write_readme(total):
    import datetime
    readme = """# BPA-MASLD project repository

This folder is the **project repository** referred to in the Data Availability
statement of the manuscript:

> *Integrated Network Toxicology and Molecular Docking Suggest a Dual-Pathway
> Hypothesis Linking the Bisphenol A-PPARG Interaction to Metabolic Dysfunction-
> Associated Steatotic Liver Disease*

It contains every computational script, the data processing pipelines, the cached
source data and the analysis results behind Figures 1-6, Figures S1-S3 and
Supplementary Tables S1-S8.

Built {date} from the live workspace. {nfiles} files, {size:.1f} MB.

## 1. Where each Data Availability sentence is satisfied

| Data Availability statement | Folder |
|---|---|
| "All computational scripts" | `scripts/` |
| "data processing pipelines" | `scripts/pipeline/` (canonical; run order in section 3) |
| "analysis results" | `data/` |
| "CTD gene data were obtained via the CTD batchQuery REST API and are cached in the repository" | `data/ctd/` (cached gene lists and the raw CTD cache) |
| "STRING PPI network data were obtained via the STRING v12.0 REST API" | `data/string/` |
| "Transcriptomic datasets are publicly available from the Gene Expression Omnibus (GSE135251, GSE130970)" | derived tables in `data/transcriptomic/`; the expression matrices actually used are in `raw/transcriptomic/` |
| "The BPA-PPARG docking pose ... are included in the supplementary materials" | also copied to `inputs/docking/` |
| "MD simulation input files" | `inputs/md/` |
| "the GROMACS equilibration and production input files (nvt.mdp, npt.mdp, md_50ns.mdp)" | `inputs/md/nvt.mdp`, `npt.mdp`, `md_50ns.mdp` (plus `em.mdp`) |

## 2. Layout

```
BPA_MASLD_Repository/
├── README.md              this file
├── MANIFEST.csv           every file: repository path, original path, bytes, SHA-256
├── inputs/
│   ├── md/                em.mdp, nvt.mdp, npt.mdp, md_50ns.mdp (the files that ran),
│   │                      mdout_gromacs_used.mdp (GROMACS echo of the parameters),
│   │                      mmpbsa.in, tleap_complex.in
│   └── docking/           complex_with_BPA.pdb, BPA_docked_pose.pdb, BPA_gaff.mol2,
│                          BPA.frcmod
├── scripts/
│   ├── pipeline/          canonical analysis pipeline (see section 3)
│   ├── pbc_correction/    periodic-boundary correction of the MD metrics
│   ├── figure_audit/      figure/data generation and the verification suite
│   ├── figures/           generate_figures.py (all main and supplementary figures)
│   ├── md_gromacs/        GROMACS run scripts, mdps and reports (md_50ns_package)
│   ├── md_openmm/         the earlier OpenMM attempt (not used for the paper results)
│   ├── ctd/ string/ transcriptomic/ md/   in-situ copies of individual scripts
├── data/
│   ├── ctd/               cached CTD gene data (BPA 11,663 / MASLD 92 / intersection 81)
│   ├── string/            nodes, edges, topology, hub genes, null model
│   ├── enrichment/        KEGG, GO BP/MF/CC, disease associations, control_81/
│   ├── docking/           docking summaries, Vina logs, PLIP output, complexes
│   ├── docking_ffar2/     exploratory FFAR2 comparison (not reported in the paper)
│   ├── binding_analysis/  PLIP / ProLIF interaction profiling
│   ├── virtual_screening/ 28 BPA analogs: SMILES, SDF, PDBQT, multi-seed Vina results
│   ├── md_simulation/     trajectories and all MD/MM-PBSA analysis outputs
│   └── transcriptomic/    differential expression, concordance, NAS/fibrosis strata
├── provenance/            CTD and STRING query records, run logs, pipeline metadata
└── raw/                   large binaries the derived results are computed from
    ├── md/                apo_md_50ns.xtc (3.077 ns), complex_nvt.xtc (100 ps)
    └── transcriptomic/    GSE130970 and GSE135251 expression matrices
```

## 3. Pipeline (run order)

1. `scripts/pipeline/fetch_ctd_data.py` -> `data/ctd/` (BPA / MASLD gene sets, 81-gene intersection)
2. `scripts/pipeline/fetch_string_network.py` -> `data/string/` (18-node PPI network)
3. `scripts/pipeline/run_null_model.py` -> `data/string/` (degree-preserving null model)
4. `scripts/pipeline/enrichment_analysis.py` -> `data/enrichment/`
5. `scripts/pipeline/run_docking.py` -> `data/docking/` (AutoDock Vina 1.2.7, BPA-PPARG)
6. `scripts/pipeline/generate_library.py` + `sar_analysis.py` -> `data/virtual_screening/`
7. `scripts/md_gromacs/` -> energy minimisation, NVT/NPT equilibration, production
8. `scripts/md/run_analysis.sh` and `scripts/md/md_analysis.py` -> raw MD metrics
9. `scripts/pbc_correction/02_gen_pbc_corrected.py` -> `data/md_simulation/pbc_corrected/`
   (this is the authoritative RMSD/RMSF/Rg series: MDTraj `image_molecules` before
   C-alpha superposition)
10. `scripts/pbc_correction/04_complex_pbc_verify.py` -> complex PBC correction
11. gmx_MMPBSA 1.6.5 -> `data/md_simulation/mmpbsa/md_run/FINAL_RESULTS_MMPBSA.dat`
12. `scripts/pipeline/transcriptomic_analysis.py` -> `data/transcriptomic/`
13. `scripts/figures/generate_figures.py` -> Figures 1-6 and S1-S3
14. `scripts/figure_audit/35_verify_final_state.py` -> verifies the whole manuscript
    against this data (citation order, DOIs, figure/table pointers, key numbers)

`scripts/pipeline/` is canonical. The small copies under `scripts/ctd/`,
`scripts/string/`, `scripts/transcriptomic/` and `scripts/md/` are the in-situ
versions left next to the outputs they produced; where they differ, the pipeline
version is the one described in the Methods.

## 4. Environment

* Python 3.10 (numpy, pandas, scipy, matplotlib, seaborn, RDKit)
* MDTraj 1.11, MDAnalysis 2.9.0
* GROMACS 2021.4
* AutoDock Vina 1.2.7
* gmx_MMPBSA 1.6.5
* ACPYPE 2023.10.27, AmberTools (tleap, antechamber, sqm) with ff19SB + GAFF2
* Enrichr (maayanlab.cloud) for the KEGG/GO enrichment calls

## 5. Notes and exclusions

* GROMACS/Emacs `#file#` backups, `__pycache__`, `.lock` files and the superseded
  July intermediates are **not** included.
* `CBI_submission/data/` in the working archive is a duplicate of `results/` kept
  only for the journal package; it is not duplicated here.
* The raw MD trajectories in `raw/md/` are the wrapped GROMACS output; the PBC
  correction that produces the published RMSD/RMSF/Rg values is step 9 above.
* The pre-correction `md_analysis_results.json` is included as-is but carries a
  `_warning` key: its RMSF values are inflated by the periodic-imaging artefact and
  must not be quoted. The authoritative values are in
  `data/md_simulation/pbc_corrected/md_summary_pbc_corrected.json`.
* `MANIFEST.csv` lists every file with its original workspace path and SHA-256.
""".format(date=datetime.date.today().isoformat(), nfiles=len(records), size=total / 1e6)
    with open(os.path.join(OUT, "README.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(readme)
    print("readme       : README.md")


def audit():
    """Every promise in the Data Availability statement must resolve to files."""
    need = {
        "scripts present": "scripts",
        "cached CTD data": "data/ctd",
        "STRING data": "data/string",
        "enrichment results": "data/enrichment",
        "docking results": "data/docking",
        "virtual screening": "data/virtual_screening",
        "MD results": "data/md_simulation",
        "transcriptome results": "data/transcriptomic",
        "docking pose input": "inputs/docking",
        "MD input files": "inputs/md",
        "provenance records": "provenance",
        "raw trajectories": "raw/md",
        "raw expression matrices": "raw/transcriptomic",
    }
    print()
    print("audit:")
    ok = True
    for label, rel in need.items():
        d = os.path.join(OUT, rel.replace("/", os.sep))
        n = sum(len(f) for _, _, f in os.walk(d)) if os.path.isdir(d) else 0
        print("  %-26s %-24s %s (%d files)"
              % (label, rel, "OK" if n else "MISSING", n))
        ok &= bool(n)
    for f in ("README.md", "MANIFEST.csv"):
        p = os.path.join(OUT, f)
        print("  %-26s %-24s %s" % (f, "", "OK" if os.path.isfile(p) else "MISSING"))
        ok &= os.path.isfile(p)
    for f in ("md_50ns.mdp", "nvt.mdp", "npt.mdp"):
        p = os.path.join(OUT, "inputs", "md", f)
        print("  %-26s %-24s %s" % (f, "inputs/md", "OK" if os.path.isfile(p) else "MISSING"))
        ok &= os.path.isfile(p)
    print("  => %s" % ("ALL PROMISES RESOLVED" if ok else "INCOMPLETE"))


if __name__ == "__main__":
    main()
