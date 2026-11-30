#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""95_add_full_enrichment_tables.py -- Supplementary Tables S4 and S6 rework.

Why
---
§3.3 said the adjusted KEGG values "are tabulated in Supplementary Table S4" and
§3.4 said the adjusted GO values "are given in Supplementary Table S6", but S4 was
the virtual-screening table and S6 the GSE135251 differential-expression table.
Simply deleting those pointers (the earlier fix) left the supplementary tables
cited out of order: S1 -> S2 -> S3 -> S5 -> S7 -> S4 -> S6 -> S8.

This script gives those two sentences something real to point at:

    NEW Table S4  KEGG enrichment, 19 curated genes, all 170 terms (111 significant)
    NEW Table S6  GO BP enrichment, 19 curated genes, 675 significant terms

and renumbers the displaced tables so that numbering follows citation order:

    old S4 (virtual screening)   -> S8
    old S6 (GSE135251 DE)        -> S9
    old S8 (cross-dataset)      -> S10

The numbers come straight from the delivered result files, and reproduce the
figures quoted in the text exactly (Lipid and atherosclerosis p = 1.42e-15 with
10 genes; NAFLD p = 6.89e-15 with 9 genes; Negative Regulation of Lipid Storage
p = 3.71e-12 with 5 genes; 111 KEGG and 675 GO terms at p.adjust < 0.05).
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


def R(*p):
    return os.path.join(BASE, *p)


SUPPS = [R("CBI_submission", "supplementary", "supplementary_materials.html"),
         R("TAP_submission", "supplementary", "supplementary_materials.html")]
MSS = [R("CBI_submission", "manuscript", "CBI_manuscript.html"),
       R("TAP_submission", "manuscript", "TAP_manuscript_trimmed.html")]
ZH = R("CBI_submission", "manuscript", "CBI_manuscript_zh.md")

KEGG = R("results", "enrichment", "kegg_results.csv")
GOBP = R("results", "enrichment", "go_bp_results.csv")


def num(x):
    return "%.2e" % float(x)


def load(path):
    return list(csv.DictReader(open(path, encoding="utf-8-sig")))


kegg = sorted(load(KEGG), key=lambda r: float(r["p_adjusted"]))
go_all = load(GOBP)
go_sig = sorted([r for r in go_all if float(r["p_adjusted"]) < 0.05],
                key=lambda r: float(r["p_adjusted"]))
assert len(kegg) == 170, len(kegg)
assert len(go_sig) == 675, len(go_sig)
print("data: KEGG %d terms (%d significant), GO BP %d returned / %d significant"
      % (len(kegg), sum(1 for r in kegg if float(r["p_adjusted"]) < 0.05),
         len(go_all), len(go_sig)))

# ---------------------------------------------------------------- build the HTML
rows4 = []
for i, r in enumerate(kegg, 1):
    sig = float(r["p_adjusted"]) < 0.05
    esc = htmlmod.escape
    rows4.append(
        '<tr><td>%d</td><td>%s</td><td>%s/%s</td><td>%s</td><td>%s</td>'
        '<td%s>%s</td></tr>'
        % (i, esc(r["Name"]), r["Overlap"], r["Gene_Set_Size"],
           num(r["p_value"]), num(r["p_adjusted"]),
           ' class="sig"' if sig else "", "Yes" if sig else "No"))

rows6 = []
for i, r in enumerate(go_sig, 1):
    esc = htmlmod.escape
    rows6.append(
        '<tr><td>%d</td><td>%s</td><td>%s</td><td>%s/%s</td><td>%s</td><td>%s</td></tr>'
        % (i, esc(r["Name"]), r["ID"], r["Overlap"], r["Gene_Set_Size"],
           num(r["p_value"]), num(r["p_adjusted"])))

NEW_S4 = """<!-- ===== Table S4 ===== -->
<h2>Table S4. KEGG Enrichment of the 19 Curated Genes — Complete Output</h2>
<p class="note">Enrichr KEGG_2021_Human with Benjamini–Hochberg correction, 19 curated genes.
All %d returned terms are listed, ranked by p.adjust — the quantity plotted in Figure 3A;
%d terms reach p.adjust &lt; 0.05. The p values quoted in §3.3 are the unadjusted values given
in the fourth column. Overlap is <em>curated genes in the term / term size</em>. Per-term gene
lists are provided in <em>kegg_results.csv</em> in the supplementary data.</p>
<table>
<tr><th>Rank</th><th>KEGG pathway</th><th>Overlap</th><th>p value</th><th>p.adjust</th><th>Significant</th></tr>
%s
</table>

""" % (len(kegg), sum(1 for r in kegg if float(r["p_adjusted"]) < 0.05), "\n".join(rows4))

NEW_S6 = """<!-- ===== Table S6 ===== -->
<h2>Table S6. GO Biological Process Enrichment of the 19 Curated Genes — All Significant Terms</h2>
<p class="note">Enrichr GO_Biological_Process_2023 with Benjamini–Hochberg correction, 19 curated
genes. Of the %d returned terms, the %d with p.adjust &lt; 0.05 are listed here, ranked by p.adjust
— the quantity plotted in Figure 3B. The p values quoted in §3.4 are the unadjusted values given in
the fifth column. Per-term gene lists and the complete %d-term output are provided in
<em>go_bp_results.csv</em> in the supplementary data.</p>
<table>
<tr><th>Rank</th><th>GO biological process</th><th>GO ID</th><th>Overlap</th><th>p value</th><th>p.adjust</th></tr>
%s
</table>

""" % (len(go_all), len(go_sig), len(go_all), "\n".join(rows6))

# ---------------------------------------------------------------- reorder + renumber
MARK = re.compile(r"(<!-- ===== Table S(\d) ===== -->)")
ORDER_BEFORE = ["Table S1", "Table S2", "Table S3", "Table S4", "Table S5",
                "Table S6", "Table S7", "Table S8"]
# physical order after the rework: the two new tables sit where §3.3/§3.4 cite
# them, and the displaced tables follow the MD tables (S7).
NEW_ORDER = ["Table S1", "Table S2", "Table S3", "@NEW_S4", "Table S5",
             "@NEW_S6", "Table S7", "Table S8", "Table S9", "Table S10"]
RENUM = {"Table S4": "Table S8", "Table S6": "Table S9", "Table S8": "Table S10"}
KEEP = ["Table S1", "Table S2", "Table S3", "Table S5", "Table S7"]

for path in SUPPS:
    s = open(path, encoding="utf-8").read()
    if "Table S4. KEGG Enrichment of the 19 Curated Genes" in s:
        print("%s: already rebuilt" % os.path.relpath(path, BASE))
        continue
    pieces = MARK.split(s)
    preamble = pieces[0]
    segs = {}
    for i in range(1, len(pieces), 3):
        marker, number, body = pieces[i], pieces[i + 1], pieces[i + 2]
        segs["Table S" + number] = (marker, body)
    missing = [k for k in ORDER_BEFORE if k not in segs]
    if missing:
        sys.exit("supplement is not in the expected shape, missing %s" % missing)

    # everything from the first Figure marker onward stays untouched
    tail_marker = "<!-- ===== Figure S1 ===== -->"
    tail = ""
    if tail_marker in segs["Table S8"][1]:
        body8 = segs["Table S8"][1]
        cut = body8.index(tail_marker)
        segs["Table S8"] = (segs["Table S8"][0], body8[:cut])
        tail = body8[cut:]

    # renumber the displaced tables into a FRESH dict, so that S4->S8 cannot
    # overwrite the original S8 that still has to become S10.
    newsegs = {k: segs[k] for k in KEEP}
    for old, new in RENUM.items():
        marker, body = segs[old]
        newsegs[new] = (marker.replace(old, new), body.replace(old, new))

    out = [preamble]
    for key in NEW_ORDER:
        if key == "@NEW_S4":
            out.append(NEW_S4)
        elif key == "@NEW_S6":
            out.append(NEW_S6)
        else:
            marker, body = newsegs[key]
            out.append(marker + body)
    out.append(tail)
    open(path, "w", encoding="utf-8", newline="").write("".join(out))
    print("%s: rebuilt (%d table segments + new S4/S6)"
          % (os.path.relpath(path, BASE), len(newsegs)))

# ---------------------------------------------------------------- manuscript text
EDITS = [
    # §3.3 -- point at the new Table S4 (KEGG complete output)
    ("the Benjamini–Hochberg adjusted values, which are those plotted in Figure 3A, are "
     "provided in full with the deposited analysis output (Data Availability).",
     "the Benjamini–Hochberg adjusted values, which are those plotted in Figure 3A, are "
     "tabulated in Supplementary Table S4."),
    # §3.4 -- point at the new Table S6 (GO complete output)
    ("the p-values quoted here are unadjusted; the adjusted values are those plotted in "
     "Figure 3B and are provided in full with the deposited analysis output "
     "(Data Availability).",
     "the p-values quoted here are unadjusted and the adjusted values are given in "
     "Supplementary Table S6."),
    # §3.9 -- virtual screening table moved to S8
    ("are presented in Supplementary Figure S2 and Supplementary Table S4.",
     "are presented in Supplementary Figure S2 and Supplementary Table S8."),
    # §3.10 -- the cited list shifts
    ("(Figure 6; Supplementary Tables S3, S6 and S8)",
     "(Figure 6; Supplementary Tables S3, S9 and S10)"),
]

for path in MSS:
    s = open(path, encoding="utf-8").read()
    done = 0
    for old, new in EDITS:
        if new in s and old not in s:
            continue
        n = s.count(old)
        if n != 1:
            print("%s: WARN %d match(es) for %r" % (os.path.basename(path), n, old[:60]))
            continue
        s = s.replace(old, new)
        done += 1
    open(path, "w", encoding="utf-8", newline="").write(s)
    print("%s: %d pointer(s) updated" % (os.path.basename(path), done))

ZH_EDITS = [
    ("Benjamini–Hochberg 校正值（即图 3A 中所绘制的值）随分析结果一并完整存档（见数据可用性）。",
     "Benjamini–Hochberg 校正值（即图 3A 中所绘制的值）列于补充表 S4。"),
    ("此处所引 p 值为未校正值；校正值即图 3B 中所绘制者，并随分析结果一并完整存档（见数据可用性）。",
     "此处所引 p 值为未校正值，校正值见补充表 S6。"),
    ("并见补充图 S2 与补充表 S4。", "并见补充图 S2 与补充表 S8。"),
    ("（图 6；补充表 S3、S6 与 S8）", "（图 6；补充表 S3、S9 与 S10）"),
]
z = open(ZH, encoding="utf-8").read()
done = 0
for old, new in ZH_EDITS:
    if new in z and old not in z:
        continue
    n = z.count(old)
    if n != 1:
        print("ZH: WARN %d match(es) for %r" % (n, old[:50]))
        continue
    z = z.replace(old, new)
    done += 1
open(ZH, "w", encoding="utf-8", newline="\n").write(z)
print("ZH translation: %d pointer(s) updated" % done)

# ---------------------------------------------------------------- verify
print("\nverification")
sup = open(SUPPS[0], encoding="utf-8").read()
heads = [re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", m.group(1))).strip()
         for m in re.finditer(
             r"(?s)<h2[^>]*>((?:Table|Figure) S\d+[A-D]?\.[^<]*|Data Availability)</h2>", sup)]
for h in heads:
    print("  " + h[:78])
man = open(MSS[0], encoding="utf-8").read()
plain = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", man))
print("\nmanuscript pointers now:")
for m in re.finditer(r"Tables?\s*S\d+[A-D]?(?:\s*(?:,\s*S\d+[A-D]?)*\s*and\s*S\d+[A-D]?)?", plain):
    print("  %-22s ...%s..." % (m.group(0), plain[max(0, m.start() - 55):m.end() + 25].strip()[:110]))
