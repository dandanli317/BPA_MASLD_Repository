#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""43_rebuild_tap09_supplemental.py

The old TAP_09 carried the July table set (manuscript/supplemental/Table_S1..S12),
whose numbering no longer matches the supplementary (Table S1-S8).  Rebuild that
directory from the CURRENT supplementary tables: every <table> in
supplementary_materials.html is dumped to a CSV named after the table it renders,
and the full-precision source files behind those tables are copied alongside.

The archive itself is rebuilt by 10_repackage_tap_zips.py, which now builds
TAP_09 from this directory tree instead of from the old zip's entry list.

Run from the workspace root.
"""
import csv
import os
import re
import shutil
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                    "..", "..", ".."))
SUPP_HTML = os.path.join(BASE, "CBI_submission", "supplementary",
                         "supplementary_materials.html")
OUTDIR = os.path.join(BASE, "manuscript", "supplemental")
LEGACY = os.path.join(BASE, "_archive", "july_intermediates",
                      "manuscript_supplemental_legacy")

NAMES = [
    ("Table_S1A_curated_genes_19.csv", "Table S1A"),
    ("Table_S1B_excluded_step1_36.csv", "Table S1B"),
    ("Table_S1C_excluded_step2_1.csv", "Table S1C"),
    ("Table_S1D_excluded_step3_36.csv", "Table S1D"),
    ("Table_S2_literature_support_11_genes.csv", "Table S2"),
    ("Table_S3_GSE130970_differential_expression_19_genes.csv", "Table S3"),
    ("Table_S4_KEGG_19gene_full_170.csv", "Table S4"),
    ("Table_S5_KEGG_81gene_control_top15.csv", "Table S5"),
    ("Table_S6_GO_BP_19gene_significant_675.csv", "Table S6"),
    ("Table_S7A_MD_structural_stability.csv", "Table S7A"),
    ("Table_S7B_MD_RMSF_by_pocket_region.csv", "Table S7B"),
    ("Table_S7C_contact_occupancy_50ns.csv", "Table S7C"),
    ("Table_S8_virtual_screening_28_analogs.csv", "Table S8"),
    ("Table_S9_GSE135251_differential_expression_19_genes.csv", "Table S9"),
    ("Table_S10_cross_dataset_concordance_19_genes.csv", "Table S10"),
]

SUPPORT = [
    ("results/ctd/shared_genes_full.txt",
     "Table_S1_81gene_intersection_list.txt"),
    ("results/ctd/shared_genes.txt",
     "Table_S1A_curated_19gene_list.txt"),
    ("results/ctd/shared_genes_summary.csv",
     "Table_S1_intersection_summary.csv"),
    ("results/enrichment/control_81/kegg_81gene_full.csv",
     "Table_S5_KEGG_81gene_control_full.csv"),
    ("results/enrichment/control_81/kegg_81gene_significant.csv",
     "Table_S5_KEGG_81gene_control_significant_only.csv"),
    ("results/enrichment/control_81/kegg_19gene_recheck.csv",
     "Table_S5_KEGG_19gene_recheck.csv"),
    ("results/enrichment/control_81/RUN_LOG.md",
     "Table_S5_KEGG_control_RUN_LOG.md"),
    ("results/md_simulation/pbc_corrected/md_summary_pbc_corrected.json",
     "Table_S7_MD_pbc_corrected_summary.json"),
    ("results/md_simulation/pbc_corrected/rmsd_pbc_corrected.csv",
     "Table_S7_MD_RMSD_timeseries.csv"),
    ("results/md_simulation/pbc_corrected/rg_pbc_corrected.csv",
     "Table_S7_MD_Rg_timeseries.csv"),
    ("results/md_simulation/pbc_corrected/rmsf_pbc_corrected.csv",
     "Table_S7_MD_RMSF_per_residue.csv"),
    ("results/transcriptomic/GSE130970_NAS_stratified.csv",
     "Figure_S3_source_GSE130970_NAS_stratified.csv"),
]


def cell_text(raw):
    t = re.sub(r"<[^>]+>", "", raw)
    t = (t.replace("&lt;", "<").replace("&gt;", ">").replace("&amp;", "&")
          .replace("&nbsp;", " ").replace("&minus;", "-").replace("&ndash;", "-")
          .replace("&plusmn;", "\u00b1"))
    return re.sub(r"\s+", " ", t).strip()


def table_rows(tbl):
    rows = []
    for tr in re.findall(r"<tr.*?</tr>", tbl, re.S):
        cells = [cell_text(c) for c in
                 re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", tr, re.S)]
        if any(c for c in cells):
            rows.append(cells)
    return rows


def main():
    # 1. archive the superseded July set
    os.makedirs(LEGACY, exist_ok=True)
    moved = 0
    if os.path.isdir(OUTDIR):
        for f in sorted(os.listdir(OUTDIR)):
            src = os.path.join(OUTDIR, f)
            if not os.path.isfile(src):
                continue
            dst = os.path.join(LEGACY, f)
            if os.path.exists(dst):
                os.remove(dst)
            shutil.move(src, dst)
            moved += 1
    print("archived %d legacy files -> %s" % (moved, os.path.relpath(LEGACY, BASE)))
    os.makedirs(OUTDIR, exist_ok=True)

    # 2. dump the current tables
    h = open(SUPP_HTML, encoding="utf-8").read()
    tables = re.findall(r"<table.*?</table>", h, re.S)
    print("tables found in the current supplementary:", len(tables))
    assert len(tables) == len(NAMES), (len(tables), len(NAMES))

    written = []
    for tbl, (fname, label) in zip(tables, NAMES):
        rows = table_rows(tbl)
        path = os.path.join(OUTDIR, fname)
        with open(path, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            for r in rows:
                w.writerow(r)
        written.append((fname, label, len(rows) - 1, len(rows[0])))
        print("  %-58s %-10s %3d data rows x %d cols"
              % (fname, label, len(rows) - 1, len(rows[0])))

    # 3. copy the full-precision source files
    print()
    for rel, fname in SUPPORT:
        src = os.path.join(BASE, rel.replace("/", os.sep))
        if not os.path.isfile(src):
            print("  !! missing source:", rel)
            continue
        shutil.copy2(src, os.path.join(OUTDIR, fname))
        print("  %-58s <- %s" % (fname, rel))

    # 4. index
    lines = [
        "# Supplementary source data (mirrors Supplementary Tables S1\u2013S8)",
        "",
        "Every file here corresponds to a table printed in the supplementary",
        "materials.  The table CSVs were exported directly from",
        "`CBI_submission/supplementary/supplementary_materials.html`, so their",
        "content is identical to what the manuscript prints; the *full-precision*",
        "files below each table carry the underlying numbers at full precision.",
        "",
        "| Table | File | Rows | Columns |",
        "|---|---|---|---|",
    ]
    for fname, label, nrow, ncol in written:
        lines.append("| %s | `%s` | %d | %d |" % (label, fname, nrow, ncol))
    lines += [
        "",
        "## Full-precision and source files",
        "",
        "| File | Backs | Origin |",
        "|---|---|---|",
    ]
    ORIGIN = {
        "Table_S1_81gene_intersection_list.txt": "the 81-gene CTD intersection behind Table S1",
        "Table_S1A_curated_19gene_list.txt": "the 19 curated genes listed in Table S1A",
        "Table_S1_intersection_summary.csv": "Table S1 summary counts",
        "Table_S5_KEGG_81gene_control_full.csv": "Table S5 - all 235 returned KEGG terms",
        "Table_S5_KEGG_81gene_control_significant_only.csv": "Table S5 - the 139 significant terms only",
        "Table_S5_KEGG_19gene_recheck.csv": "Table S5 - the 19-gene comparison run",
        "Table_S5_KEGG_control_RUN_LOG.md": "Table S5 - how the control run was executed",
        "Table_S7_MD_pbc_corrected_summary.json": "Table S7 - authoritative PBC-corrected MD summary",
        "Table_S7_MD_RMSD_timeseries.csv": "Table S7A - backbone RMSD time series (apo)",
        "Table_S7_MD_Rg_timeseries.csv": "Table S7A - radius of gyration time series",
        "Table_S7_MD_RMSF_per_residue.csv": "Table S7B - per-residue C-alpha RMSF",
        "Figure_S3_source_GSE130970_NAS_stratified.csv": "Figure S3 - NAS-stratified expression source",
    }
    for rel, fname in SUPPORT:
        lines.append("| `%s` | %s | `%s` |"
                     % (fname, ORIGIN.get(fname, ""), rel))
    lines += [
        "",
        "## Notes",
        "",
        "* The 19 curated genes are **8 from the 81-gene CTD intersection plus 11**",
        "  BPA-associated genes absent from the CTD NAFLD set (Table S2).  The stepwise",
        "  attrition is 81 \u2192 45 \u2192 44 \u2192 8 \u2192 19 curated genes.",
        "* Allele/pathway names follow the current supplementary; gene symbols follow",
        "  official HGNC nomenclature (`NFE2L2`, not NRF2).",
        "* MD values are PBC-corrected (MDTraj `image_molecules` before C-alpha",
        "  superposition).  The pre-correction raw output is deliberately not shipped",
        "  because its RMSF values are dominated by the periodic-imaging artefact.",
        "",
    ]
    with open(os.path.join(OUTDIR, "README.md"), "w", encoding="utf-8",
              newline="\n") as f:
        f.write("\n".join(lines))
    print()
    print("wrote index: manuscript/supplemental/README.md")
    print("files in %s: %d" % (os.path.relpath(OUTDIR, BASE), len(os.listdir(OUTDIR))))


if __name__ == "__main__":
    main()
