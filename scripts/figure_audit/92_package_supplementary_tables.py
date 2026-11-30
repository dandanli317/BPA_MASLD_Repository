#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""92_package_supplementary_tables.py -- build the supplementary-table upload pack.

Where the tables live
---------------------
The rendered tables (what the reader sees) are the 13 <table> elements in
    CBI_submission/supplementary/supplementary_materials.html
and their full-precision CSV sources are in
    manuscript/supplemental/
(dumped from those very tables by script 43, so the two agree row for row).

What this script produces
-------------------------
    CBI_submission/supplementary_tables_upload/
        Table_S1A.csv … Table_S8.csv        15 files, named by in-text label
        00_TABLE_INDEX.csv                  label -> title, rows, columns, citation
        00_README.md                        upload instructions
        Supplementary_Tables_S1-S10.xlsx      one sheet per table (optional single file)
        supporting/                         full-length source data behind the summaries

File names follow the in-text labels so the production office can match each
file to the sentence that cites it without opening the archive.
"""

import csv
import hashlib
import io
import os
import re
import shutil
import sys

import openpyxl
from openpyxl.styles import Font

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))))


def R(*p):
    return os.path.join(BASE, *p)


SRC_DIR = R("manuscript", "supplemental")
SUPP_HTML = R("CBI_submission", "supplementary", "supplementary_materials.html")
CBI_HTML = R("CBI_submission", "manuscript", "CBI_manuscript.html")
OUT = R("CBI_submission", "supplementary_tables_upload")
SUPPORT = os.path.join(OUT, "supporting")

# in-text label -> (source csv, first-citation location is looked up automatically)
TABLES = [
    ("Table_S1A", "Table_S1A_curated_genes_19.csv"),
    ("Table_S1B", "Table_S1B_excluded_step1_36.csv"),
    ("Table_S1C", "Table_S1C_excluded_step2_1.csv"),
    ("Table_S1D", "Table_S1D_excluded_step3_36.csv"),
    ("Table_S2", "Table_S2_literature_support_11_genes.csv"),
    ("Table_S3", "Table_S3_GSE130970_differential_expression_19_genes.csv"),
    ("Table_S4", "Table_S4_KEGG_19gene_full_170.csv"),
    ("Table_S5", "Table_S5_KEGG_81gene_control_top15.csv"),
    ("Table_S6", "Table_S6_GO_BP_19gene_significant_675.csv"),
    ("Table_S7A", "Table_S7A_MD_structural_stability.csv"),
    ("Table_S7B", "Table_S7B_MD_RMSF_by_pocket_region.csv"),
    ("Table_S7C", "Table_S7C_contact_occupancy_50ns.csv"),
    ("Table_S8", "Table_S8_virtual_screening_28_analogs.csv"),
    ("Table_S9", "Table_S9_GSE135251_differential_expression_19_genes.csv"),
    ("Table_S10", "Table_S10_cross_dataset_concordance_19_genes.csv"),
]

SUPPORT_FILES = [
    ("Table_S1_81gene_intersection_list.txt", "Table S1 — the 81-gene CTD intersection (full list)"),
    ("Table_S1_intersection_summary.csv", "Table S1 — intersection summary (19 rows)"),
    ("Table_S5_KEGG_81gene_control_full.csv", "Table S5 — complete 81-gene KEGG output (235 terms)"),
    ("Table_S5_KEGG_81gene_control_significant_only.csv", "Table S5 — significant 81-gene terms (139)"),
    ("Table_S5_KEGG_19gene_recheck.csv", "Table S5 — 19-gene KEGG recheck (170 terms)"),
    ("Table_S5_KEGG_control_RUN_LOG.md", "Table S5 — run log for the control analysis"),
    ("Table_S7_MD_RMSD_timeseries.csv", "Table S7 — RMSD time series behind Table S7A"),
    ("Table_S7_MD_Rg_timeseries.csv", "Table S7 — Rg time series behind Table S7A"),
    ("Table_S7_MD_RMSF_per_residue.csv", "Table S7 — per-residue RMSF behind Table S7B"),
    ("Table_S7_MD_pbc_corrected_summary.json", "Table S7 — PBC-corrected summary statistics"),
    ("Figure_S3_source_GSE130970_NAS_stratified.csv", "Figure S3 — source data for the NAS-stratified panel"),
]

# Full 19-gene enrichment output (KEGG / GO BP).  §3.3 and §3.4 currently send the
# reader to "Supplementary Table S4" and "S6" for the adjusted p-values, but those
# tables hold the virtual-screening and GSE135251 data; the enriched 19-gene
# results live here, so they are shipped with the package as supporting data.
SUPPORT_EXTRA = [
    ("results/enrichment/kegg_results.csv",
     "KEGG_19gene_full_results.csv",
     "Full 19-gene KEGG enrichment output (all terms, with p.adjust)"),
    ("results/enrichment/go_bp_results.csv",
     "GO_BP_19gene_full_results.csv",
     "Full 19-gene GO Biological Process enrichment output (all terms, with p.adjust)"),
]

# ---------------------------------------------------------------- titles + sections
supp = open(SUPP_HTML, encoding="utf-8").read()
titles = {}
for m in re.finditer(r"(?s)<h([23])[^>]*>(.*?)</h\1>", supp):
    raw = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", m.group(2))).strip()
    mm = re.match(r"(Table S\d+[A-D]?)\.\s*(.+)", raw)
    if mm:
        titles[mm.group(1).replace(" ", "_")] = mm.group(2).strip()

man = open(CBI_HTML, encoding="utf-8").read()
body = man.partition("Figure Legends")[0].split('<div class="references"')[0]

# Parse the body into (heading | paragraph) blocks with HTMLParser: block text is
# then unambiguous, and a citation's section is simply the last heading seen.
from html.parser import HTMLParser


class Blocks(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.blocks = []        # (kind, level, text)
        self.buf = []
        self.kind = None
        self.level = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("h2", "h3", "h4"):
            self.kind, self.level = "h", int(tag[1])
            self.buf = []
        elif tag in ("p", "li", "td", "div") and self.kind is None:
            self.kind, self.level = "p", 0
            self.buf = []

    def handle_endtag(self, tag):
        if self.kind == "h" and tag == "h%d" % self.level:
            self.blocks.append(("h", self.level, clean(self.buf)))
            self.kind = None
        elif self.kind == "p" and tag in ("p", "li", "td", "div"):
            t = clean(self.buf)
            if t:
                self.blocks.append(("p", 0, t))
            self.kind = None

    def handle_data(self, data):
        if self.kind is not None:
            self.buf.append(data)


def clean(parts):
    return re.sub(r"\s+", " ", "".join(parts)).strip()


parser = Blocks()
parser.feed(body)

# Flatten to (kind, level, text, section) with the governing heading attached.
flat, section = [], "(front matter)"
for kind, level, text in parser.blocks:
    if kind == "h":
        section = text
    flat.append((kind, level, text, section))

CITE = re.compile(r"Tables?\b([^.;)]{0,90})", re.I)
LABEL = re.compile(r"S(\d+)([A-D])?")


def labels_in(phrase):
    return ["S%s%s" % (d, s or "") for d, s in LABEL.findall(phrase)]


def citations_of(label):
    """[(section, phrase)] for every phrase that names this table label."""
    want = label.split("_")[1]                  # e.g. S7C, S8
    out = []
    for kind, level, text, sec in flat:
        if kind != "p":
            continue
        for m in CITE.finditer(text):
            phrase = "Table" + m.group(1)
            found = labels_in(phrase)
            if want in found:
                out.append((sec, "…" + phrase.strip() + "…"))
            elif len(want) == 2 and want in found:      # parent label names the sub-table
                out.append((sec, "…(parent label) " + phrase.strip() + "…"))
    # de-duplicate by (section, phrase)
    seen, uniq = set(), []
    for item in out:
        if item not in seen:
            seen.add(item)
            uniq.append(item)
    return uniq


# ---------------------------------------------------------------- build
if os.path.isdir(OUT):
    shutil.rmtree(OUT)
os.makedirs(SUPPORT)
print("building %s" % os.path.relpath(OUT, BASE))

wb = openpyxl.Workbook()
wb.remove(wb.active)
index_rows = []
for label, fname in TABLES:
    src = os.path.join(SRC_DIR, fname)
    if not os.path.isfile(src):
        sys.exit("missing source table: %s" % src)
    dst = os.path.join(OUT, label + ".csv")
    shutil.copy2(src, dst)                      # byte-identical to the source
    with open(src, encoding="utf-8-sig") as fh:
        rows = list(csv.reader(fh))
    data_rows, cols = len(rows) - 1, len(rows[0]) if rows else 0
    title = titles.get(label, "")
    cites = citations_of(label)
    where = cites[0][0] if cites else "cited only via its parent table label"

    ws = wb.create_sheet(title=label.split("_")[1][:31])
    for r in rows:
        ws.append(r)
    for c in ws[1]:
        c.font = Font(bold=True)
    ws.freeze_panes = "A2"
    for i, col in enumerate(ws.columns, 1):
        w = max(len(str(c.value)) if c.value is not None else 0 for c in col)
        ws.column_dimensions[openpyxl.utils.get_column_letter(i)].width = min(52, max(10, w + 2))

    index_rows.append({
        "table_label": label.replace("_", " "),
        "file": label + ".csv",
        "table_title": title,
        "data_rows": data_rows,
        "columns": cols,
        "first_cited_in": where,
        "cited_via": ("explicit label" if cites and "parent label" not in cites[0][1]
                      else "parent table label (S%s)" % label.split("_")[1][1]),
        "citation_phrases": " | ".join(p for _s, p in cites),
        "source_file": "manuscript/supplemental/" + fname,
        "sha256": hashlib.sha256(open(dst, "rb").read()).hexdigest(),
    })
    print("  %-12s %-52s %3d x %2d  %s"
          % (label.replace("_", " "), title[:52], data_rows, cols, where[:40]))

xlsx = os.path.join(OUT, "Supplementary_Tables_S1-S10.xlsx")
wb.save(xlsx)
print("  workbook %s (%d sheets)" % (os.path.basename(xlsx), len(wb.sheetnames)))

with open(os.path.join(OUT, "00_TABLE_INDEX.csv"), "w", encoding="utf-8-sig",
          newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(index_rows[0].keys()))
    w.writeheader()
    w.writerows(index_rows)

copied = 0
for fname, desc in SUPPORT_FILES:
    src = os.path.join(SRC_DIR, fname)
    if os.path.isfile(src):
        shutil.copy2(src, os.path.join(SUPPORT, fname))
        copied += 1
for src_rel, dst_name, desc in SUPPORT_EXTRA:
    src = R(*src_rel.split("/"))
    if os.path.isfile(src):
        shutil.copy2(src, os.path.join(SUPPORT, dst_name))
        copied += 1
    else:
        print("  WARN supporting source absent: %s" % src_rel)
print("  supporting files copied: %d" % copied)

README = """# Supplementary tables — upload package

Every file in this folder is the electronic version of one numbered table in
`supplementary_materials.html` / `CBI_Supplementary_Materials.docx`
(Chemico-Biological Interactions submission).

## File naming

| File | Table in the manuscript | Rows (data) |
|---|---|---|
%s

Table S1 has four sub-tables (S1A–S1D) and Table S7 has three (S7A–S7C); each
sub-table is a separate file so that every cited label has its own artefact.

## Files

* `Table_S1A.csv` … `Table_S8.csv` — one CSV per numbered table, UTF-8
  (some files carry a UTF-8 BOM so that Excel opens the Greek letters and `Å`
  correctly). Content is byte-identical to the source used to render the table
  in the supplementary document.
* `Supplementary_Tables_S1-S10.xlsx` — the same 15 tables in a single workbook,
  one sheet per table. Use this if the submission system prefers one file.
* `00_TABLE_INDEX.csv` — label, title, row/column count, the section of the
  manuscript where each table is first cited, source path and SHA-256.
* `supporting/` — the full-length data behind the summary tables:
  the complete 235-term KEGG output for the 81-gene control analysis, the 81-gene
  intersection list, the MD time series behind Tables S7A/S7B, the source data for
  Figure S3, and — importantly — the **full 19-gene enrichment output**
  (`KEGG_19gene_full_results.csv`, `GO_BP_19gene_full_results.csv`), which is the
  data §3.3/§3.4 quote the adjusted p-values from. These are provided for
  transparency and are not separate numbered tables.

## How to upload (Elsevier / Editorial Manager)

1. Item type **"Supplementary material"** (or "Table" where available); upload
   `Supplementary_Tables_S1-S10.xlsx`, or the individual `Table_Sx.csv` files if
   the system wants one artefact per table.
2. Name the artefact in the system with the same label used in the text
   (e.g. "Supplementary Table S7C"), so the production office can match it
   without opening the file.
3. Keep the supplementary DOCX too: it carries the rendered tables with their
   captions and footnotes. The CSVs are the machine-readable mirror, not a
   replacement.
4. `supporting/` may be uploaded as a single ZIP, or left to the data
   repository deposit if the journal prefers fewer attachments.

## Notes

* Values are reported to the precision used in the manuscript; no rounding or
  editing has been applied when producing these files.
* MD values are PBC-corrected (`Trajectory.image_molecules()` before Cα
  superposition).
* The 50 ns BPA–PPARG trajectory was produced with GROMACS 2026.3 /
  AMBER99SB-ILDN / GAFF2 / TIP3P; the apo control (Table S7A, right column)
  predates it and is not quantitatively comparable (see §2.4).
""" % "\n".join(
    "| `%s.csv` | %s | %d |" % (r["file"][:-4], r["table_label"], r["data_rows"])
    for r in index_rows)

open(os.path.join(OUT, "00_README.md"), "w", encoding="utf-8", newline="\n").write(README)

print("\nverification")
ok = True
for r in index_rows:
    p = os.path.join(OUT, r["file"])
    with open(p, encoding="utf-8-sig") as fh:
        n = len(list(csv.reader(fh))) - 1
    good = n == r["data_rows"] and os.path.getsize(p) > 0
    print("  %-14s %3d data rows  %s" % (r["file"], n, "OK" if good else "MISMATCH"))
    ok = ok and good
print("  workbook sheets: %s" % ", ".join(wb.sheetnames))
print("  index rows: %d" % len(index_rows))
print("  supporting files: %d" % copied)
if not ok:
    sys.exit("package verification failed")
print("\nOK: %s contains %d table files, 1 workbook, 1 index, 1 readme, %d supporting files"
      % (os.path.relpath(OUT, BASE), len(index_rows), copied))
