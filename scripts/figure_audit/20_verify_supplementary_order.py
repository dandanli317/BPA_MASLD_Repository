#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Verify the supplementary renumbering by checking every citation site."""
import io
import os
import re

BASE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                    "..", "..", ".."))
MAN = os.path.join(BASE, "CBI_submission", "manuscript", "CBI_manuscript.html")
TAP = os.path.join(BASE, "TAP_submission", "manuscript", "TAP_manuscript_trimmed.html")
SUP = os.path.join(BASE, "CBI_submission", "supplementary", "supplementary_materials.html")
SUP_TAP = os.path.join(BASE, "TAP_submission", "supplementary", "supplementary_materials.html")

# (anchor context before the citation, expected citation text)
EXPECT = [
    ("integrated computational strategy (", "Supplementary Figure S1"),
    ("conducted as an exploratory analysis (", "Supplementary Figure S2"),
    ("literature-informed candidate pool (complete screening record in ", "Supplementary Table S1"),
    ("final curated genes is documented in ", "Supplementary Table S2"),
    ("lack of biological relevance (", "Supplementary Table S2"),
    ("are flagged in ", "Supplementary Table S3"),
    ("are tabulated in ", "Supplementary Table S4"),
    ("results for both gene sets are provided in ", "Supplementary Tables S4 and S5"),
    ("the adjusted values are given in ", "Supplementary Table S6"),
    ("are given in ", "Supplementary Table S7"),
    ("and molecular descriptor analysis, are presented in ", "Supplementary Figure S2 and Supplementary Table S4"),
    ("dual-pathway hypothesis (Figure 6; ", "Supplementary Tables S3, S6 and S8"),
    ("higher mean than the control group (", "Supplementary Figure S3"),
    ("no reliable SAR trends (", "Supplementary Figure S2"),
    ("virtual screening results (", "Supplementary Figure S2"),
    ("permutation p-values are flagged in ", "Supplementary Table S3"),
    ("are reported in ", "Supplementary Table S7"),
    ("is presented separately in ", "Supplementary Figure S3"),
]

problems = []
for path in (MAN, TAP):
    html = io.open(path, encoding="utf-8").read()
    print("=" * 74)
    print(os.path.basename(path))
    for anchor, expect in EXPECT:
        # find the LAST occurrence of the anchor (some anchors appear more than once)
        idx = html.rfind(anchor)
        if idx < 0:
            print("  ANCHOR NOT FOUND: %r" % anchor)
            problems.append("%s: anchor not found %r" % (os.path.basename(path), anchor))
            continue
        got = html[idx + len(anchor): idx + len(anchor) + len(expect) + 40]
        ok = got.startswith(expect)
        print("  %-46s %s" % (expect[:46], "OK" if ok else "GOT: " + got[:60].split(")")[0]))
        if not ok:
            problems.append("%s: expected %r after %r, got %r"
                            % (os.path.basename(path), expect, anchor, got[:70]))

# --- 81-gene legend must point at the KEGG control table (S5), not the screening record
html = io.open(MAN, encoding="utf-8").read()
i = html.find("81-gene pre-curation enrichment results are provided in")
got = html[i:i + 120].split(";")[0]
print("=" * 74)
print("Figure 3 legend, 81-gene pointer:")
print("  ", re.sub(r"<[^>]+>", "", got))
if "Supplementary Table S5" not in got:
    problems.append("Figure 3 legend does not point at Table S5")
elif "Table S1" in got:
    problems.append("Figure 3 legend still points at the screening record")

# --- supplementary declared order and image sources
sup = io.open(SUP, encoding="utf-8").read()
decl_t = re.findall(r"<h2>Table (S\d)\.", sup)
decl_f = re.findall(r"<h2>Figure (S\d)\.", sup)
print("=" * 74)
print("supplementary order  tables:", decl_t)
print("                     figures:", decl_f)
if decl_t != ["S%d" % i for i in range(1, len(decl_t) + 1)]:
    problems.append("tables not in order: %s" % decl_t)
if decl_f != ["S%d" % i for i in range(1, len(decl_f) + 1)]:
    problems.append("figures not in order: %s" % decl_f)
for m in re.finditer(r'<img src="([^"]+)"', sup):
    rel = os.path.normpath(os.path.join(os.path.dirname(SUP), m.group(1)))
    ok = os.path.exists(rel)
    print("  img %-44s %s" % (m.group(1), "OK" if ok else "MISSING"))
    if not ok:
        problems.append("missing image %s" % m.group(1))

# --- every cited number is declared
cited = set(re.findall(r"Tables? (S\d)", html)) | set(re.findall(r"and (S\d)\)", html))
cited |= set(re.findall(r"Tables S\d, (S\d) and (S\d)", html) and []) or set()
for a, b in re.findall(r"Tables S\d, (S\d) and (S\d)", html):
    cited |= {a, b}
missing = sorted(x for x in cited if x not in decl_t)
print("  cited tables not declared:", missing or "none")
if missing:
    problems.append("cited but undeclared: %s" % missing)

if sup != io.open(SUP_TAP, encoding="utf-8").read():
    problems.append("TAP supplementary differs from CBI copy")

print("=" * 74)
print("PROBLEMS:" if problems else "ALL CHECKS PASSED")
for p in problems:
    print("  -", p)
