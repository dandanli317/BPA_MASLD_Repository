#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""102_build_review_packet.py -- assemble the immutable review packet.

The packet is what every reviewer receives, byte for byte:

  manuscript_full.txt        the complete manuscript text (title page, abstract,
                             sections 1-5, declarations, references, figure legends)
  supplementary_inventory.txt  every supplementary table/figure, its caption and
                             row count, plus the key values it reports
  data_and_code.txt          what the deposited repository contains, which files
                             back which numbers, and what is deliberately absent
  review_brief.md            journal criteria, review axes, report skeleton and the
                             grounding rules; contains no analytical conclusions

No interpretive content is added here.  The builder copies text verbatim from the
manuscript, the supplement and the repository README/MANIFEST.
"""

import csv
import html as htmlmod
import io
import os
import re
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))))
OUT = os.path.join(BASE, "review_packet")


def R(*p):
    return os.path.join(BASE, *p)


os.makedirs(OUT, exist_ok=True)


def to_text(html):
    html = re.sub(r"(?s)<script.*?</script>", "", html)
    html = re.sub(r"(?s)<style.*?</style>", "", html)
    html = re.sub(r"(?s)<!--.*?-->", "", html)
    for lv in (1, 2, 3, 4):
        html = re.sub(r"(?s)<h%d[^>]*>(.*?)</h%d>" % (lv, lv),
                      lambda m: "\n\n%s %s\n" % ("#" * lv,
                                                 re.sub(r"\s+", " ", re.sub("<[^>]+>", "", m.group(1))).strip()),
                      html)
    html = re.sub(r"(?s)<p[^>]*>", "\n\n", html)
    html = re.sub(r"(?s)<li[^>]*>", "\n- ", html)
    html = re.sub(r"(?s)<t[dh][^>]*>", " | ", html)
    html = re.sub(r"(?s)<tr[^>]*>", "\n", html)
    html = re.sub(r"<br\s*/?>", " ", html)
    html = re.sub(r"<[^>]+>", "", html)
    html = htmlmod.unescape(html).replace("\u00a0", " ")
    html = re.sub(r"[ \t]+", " ", html)
    html = re.sub(r"\n\s*\n\s*\n+", "\n\n", html)
    return html.strip()


# ---------------------------------------------------------------- 1. manuscript
man_html = open(R("CBI_submission", "manuscript", "CBI_manuscript.html"),
                encoding="utf-8").read()
body = man_html.split("<body>")[1].split("</body>")[0]
man_txt = to_text(body)
header = """REVIEW PACKET 1 of 4 -- MANUSCRIPT (verbatim text, HTML stripped)

Target journal: Chemico-Biological Interactions (Elsevier), submission prepared as an
original research article.  The file below is the complete submitted text: title page,
abstract, keywords, sections 1-5, declarations, 34 references and the six figure legends.
Figures are supplied separately as raster/vector files; their captions are included here.

==============================================================================

"""
open(os.path.join(OUT, "manuscript_full.txt"), "w", encoding="utf-8",
     newline="\n").write(header + man_txt)
print("manuscript_full.txt      %6d chars" % (len(header) + len(man_txt)))

# ------------------------------------------------------------ 2. supplementary
supp_html = open(R("CBI_submission", "supplementary", "supplementary_materials.html"),
                 encoding="utf-8").read()
lines = ["REVIEW PACKET 2 of 4 -- SUPPLEMENTARY MATERIALS (inventory derived from the "
         "submitted supplement)", "",
         "Headings, captions and row counts are taken verbatim from the supplementary "
         "HTML; the row counts are the number of data rows in each rendered table.", "",
         "=" * 78, ""]
for m in re.finditer(r"(?s)<h([23])[^>]*>(.*?)</h\1>", supp_html):
    title = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", m.group(2))).strip()
    if not re.match(r"(Table S\d|Figure S\d|Data Availability)", title):
        continue
    lines.append(title)
    seg = supp_html[m.end():m.end() + 4000]
    note = re.search(r'(?s)class="note"[^>]*>(.*?)</p>', seg)
    if note:
        txt = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", note.group(1))).strip()
        lines.append("    caption/note: " + txt[:900])
    tbl = re.search(r"(?s)<table>.*?</table>", seg)
    if tbl:
        rows = len(re.findall(r"<tr>", tbl.group(0))) - 1
        head = re.search(r"(?s)<tr>(.*?)</tr>", tbl.group(0))
        cols = re.findall(r"<th>(.*?)</th>", head.group(1)) if head else []
        lines.append("    columns: " + " | ".join(re.sub(r"<[^>]+>", "", c) for c in cols))
        lines.append("    data rows: %d" % rows)
    lines.append("")
supp_txt = "\n".join(lines)
open(os.path.join(OUT, "supplementary_inventory.txt"), "w", encoding="utf-8",
     newline="\n").write(supp_txt)
print("supplementary_inventory.txt %4d chars" % len(supp_txt))

# ------------------------------------------------------------ 3. data and code
repo = R("BPA_MASLD_Repository")
manifest = list(csv.DictReader(open(os.path.join(repo, "MANIFEST.csv"),
                                   encoding="utf-8-sig")))
from collections import defaultdict
dirs = defaultdict(lambda: [0, 0])
for r in manifest:
    top = "/".join(r["repository_path"].split("/")[:2])
    dirs[top][0] += 1
    dirs[top][1] += int(r["bytes"])
lines = ["REVIEW PACKET 3 of 4 -- DEPOSITED DATA AND CODE (what is available for "
         "reproducibility checking)", "",
         "The repository is the one named in the Data Availability statement. Counts and "
         "sizes are computed from its MANIFEST.csv (%d entries)." % len(manifest), "",
         "%-44s %6s %12s" % ("path prefix", "files", "MB"), "-" * 66]
for k in sorted(dirs):
    n, b = dirs[k]
    lines.append("%-44s %6d %12.1f" % (k, n, b / 1e6))
lines += ["", "Key result files named in the manuscript or supplement:", ""]
KEY = [
    ("data/ctd/shared_genes_full.txt", "81-gene CTD intersection"),
    ("data/string/string_network_edges.csv", "STRING v12.0 PPI edges (124)"),
    ("data/string/topology_metrics.csv", "degree / centrality / null-model metrics"),
    ("data/enrichment/kegg_results.csv", "KEGG enrichment, 19 genes, 170 terms"),
    ("data/enrichment/go_bp_results.csv", "GO BP enrichment, 19 genes, 919 terms"),
    ("data/enrichment/control_81/kegg_81gene_full.csv", "KEGG enrichment, 81 genes, 235 terms"),
    ("data/docking/vina_results_full.csv", "BPA-PPARG docking output"),
    ("data/binding_analysis/bpa_pparg_plip.txt", "PLIP interaction profile"),
    ("data/virtual_screening/vina_results_full.csv", "28 analogues, single-seed screen"),
    ("data/virtual_screening/vina_results_multi_seed.csv", "28 analogues, 5 seeds"),
    ("data/transcriptomic/GSE135251_differential_expression.csv", "GSE135251 DE results"),
    ("data/transcriptomic/GSE130970_differential_expression.csv", "GSE130970 DE results"),
    ("data/transcriptomic/GSE130970_NAS_stratified.csv", "NAS-stratified GSE130970"),
    ("data/md50/derived.npz", "50 ns trajectory derived series (RMSD/RMSF/Rg/SASA/SS)"),
    ("data/md50/site_timeline.npz", "per-frame ligand site assignment"),
    ("data/md50/site_summary.json", "site occupancy statistics"),
    ("data/md50/contacts.csv", "per-residue contact occupancy"),
    ("data/md50/site_hbonds.csv", "hydrogen-bond occupancy by site"),
    ("data/md50/summary.json", "50 ns summary statistics"),
    ("data/supplementary_tables/", "machine-readable Tables S1A-S10"),
    ("raw/md/complex_50ns.xtc", "50 ns trajectory, 5001 frames"),
    ("raw/md/complex_50ns.edr", "energy file"),
    ("inputs/md/md.mdp", "GROMACS production input"),
    ("inputs/md/bpa.itp", "BPA topology (GAFF2)"),
    ("inputs/md/complex.top", "system topology"),
    ("raw/transcriptomic/", "GEO expression matrices used"),
    ("provenance/SOFTWARE_VERSIONS.md", "software and force-field versions"),
]
for rel, desc in KEY:
    p = os.path.join(repo, rel.replace("/", os.sep))
    if os.path.isdir(p):
        n = sum(len(fs) for _r, _d, fs in os.walk(p))
        lines.append("  %-58s present, %d files   (%s)" % (rel, n, desc))
    elif os.path.isfile(p):
        lines.append("  %-58s present, %.2f MB  (%s)"
                     % (rel, os.path.getsize(p) / 1e6, desc))
    else:
        lines.append("  %-58s NOT PRESENT          (%s)" % (rel, desc))
lines += ["", "Deliberately absent from the repository, as stated in its README:", "",
          "  MM-PBSA / gmx_MMPBSA output: the manuscript reports no free-energy "
          "calculation; the earlier dry-trajectory run was removed from the deposit.",
          "  The submitted artwork (PNG/TIFF/PDF) is part of the journal submission "
          "package, not of the repository.",
          ""]
data_txt = "\n".join(lines)
open(os.path.join(OUT, "data_and_code.txt"), "w", encoding="utf-8",
     newline="\n").write(data_txt)
print("data_and_code.txt        %6d chars" % len(data_txt))

# ---------------------------------------------------------------- 4. brief
brief = """REVIEW PACKET 4 of 4 -- REVIEW BRIEF (journal criteria, axes, skeleton, rules)

## 1. Input scope and assessment boundary

You receive four files and nothing else:

    manuscript_full.txt           complete submitted text, 34 references, 6 figure legends
    supplementary_inventory.txt   supplementary tables S1-S10 and figures S1-S5, with captions
    data_and_code.txt             inventory of the deposited repository named in the Data
                                  Availability statement
    review_brief.md               this file

The figure image files themselves are NOT in the packet beyond their captions, and the raw
trajectories are not supplied for re-analysis. Facts in the manuscript and supplement are
taken as the record of what was done. Anything that could only be settled by opening the
data files or the figures should be marked "not assessable from the provided material"
rather than assumed to be wrong.

## 2. Shared manuscript claim summary (neutral, as stated by the authors)

The authors combine network toxicology (CTD intersection of 81 genes curated to 19), STRING
PPI analysis, KEGG/GO enrichment, AutoDock Vina docking of bisphenol A to PPARG, a 50 ns
all-atom MD simulation of the complex, virtual screening of 28 BPA analogues, and re-analysis
of two public human MASLD transcriptomic cohorts. They propose a dual-pathway hypothesis in
which BPA binding to PPARG may drive lipogenesis (Pathway 1), while an inflammatory axis
(Pathway 2) remains unvalidated, with PPARG positioned as a candidate molecular bridge. The
authors state that all mechanistic steps are computationally inferred and require experiment.

## 3. Journal criteria to apply

The target journal is Chemico-Biological Interactions (Elsevier). Apply, in this order:

  a. Scope fit: does the work address the molecular, cellular or biochemical basis of a
     chemical-biological interaction, with mechanistic emphasis relevant to toxicology?
  b. Originality: what is new relative to the prior literature the manuscript itself cites?
  c. Technical soundness: are the methods adequate for the claims made at each step, and are
     the statistical and computational choices defensible?
  d. Evidential calibration: does each conclusion stay inside what the data support?
  e. Clarity and reporting completeness for a specialist reader in toxicology, biochemistry
     or pharmacology.

Also apply these review axes, and name the axis for every concern you raise:
`originality`, `scientific importance`, `technical soundness`, `evidential calibration`,
`reproducibility`, `clarity and reporting`.

## 4. Report skeleton (use exactly this structure)

    Overall assessment
    Who would be interested in the results, and why
    Major strengths
    Major Concerns      (each: Concern ID, Severity, Blocking, Axis, Claim pointer,
                         Evidence pointer, Concern, Why it matters, Resolution test)
    Minor Comments      (each: Concern ID, Severity, Axis, Affected element,
                         Evidence pointer, Issue, Required correction)
    Technical failings that need to be addressed before the case is established
    Assessment against journal criteria
    Recommendation posture

## 5. Grounding rules

  - Use stable IDs: <reviewer>-M<n> for major, <reviewer>-m<n> for minor.
  - Every concern needs a `Claim pointer` (quote a short phrase from the manuscript) and an
    `Evidence pointer` (the section, table, figure or file it rests on). If you cannot locate
    one, write "location not identifiable in the provided material" rather than inventing it.
  - Do not invent experiments, citations, numbers, figure contents or line numbers.
  - Mark a Major Concern `Blocking Yes` only if the manuscript cannot establish its central
    case until it is resolved. Minor Comments are never blocking.
  - Do not manufacture concerns to fill a quota; if a level has none, say so.
  - Separate what is supported, what is weak, and what is not assessable.
  - Write in professional reviewer English. Avoid em dashes, en dashes and colons as routine
    sentence connectors; use full sentences, commas, semicolons or parentheses instead.
  - Do not state an editorial decision, and do not assert that the paper belongs in a
    particular journal as settled fact.
"""
open(os.path.join(OUT, "review_brief.md"), "w", encoding="utf-8",
     newline="\n").write(brief)
print("review_brief.md          %6d chars" % len(brief))
print("\nwrote packet to %s" % OUT)
