#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Final completeness check of the CBI submission package."""
import os
import re
import zipfile

BASE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                    "..", "..", ".."))
CBI = os.path.join(BASE, "CBI_submission")

problems = []
notes = []

print("=" * 78)
print("1. CBI manuscript HTML — withdrawn claims")
html = open(os.path.join(CBI, "manuscript", "CBI_manuscript.html"), encoding="utf-8").read()
STALE = ["p < 0.02", "blue-to-red", "red = hub", "Overview of BPA (green)",
         "(C) 2D interaction diagram from PLIP",
         "100.25", "48.96", "1.96 \u00c5", "3.40 \u00c5",
         "8.61", "45.24", "22.14", "run_bpa_pparg_md",
         "Propionate-FFAR2", "5 ns NPT", "NRF2"]
for s in STALE:
    if s in html:
        print("   STALE: %s" % s)
        problems.append("manuscript HTML contains %r" % s)
print("   %s" % ("clean" if not any(s in html for s in STALE) else "issues above"))

print()
print("2. CBI manuscript HTML — every figure/table cited")
ranges = set()
for m in re.finditer(r"Tables S(\d)[\u2013-]S(\d)", html):
    ranges.update(range(int(m.group(1)), int(m.group(2)) + 1))
for n in range(1, 7):
    if ("Figure %d" % n) not in html:
        problems.append("Figure %d not cited" % n)
for n in range(1, 4):
    if ("Figure S%d" % n) not in html:
        problems.append("Figure S%d not cited" % n)
for n in range(1, 8):
    direct = ("Table S%d" % n) in html
    if not direct and n not in ranges:
        problems.append("Table S%d not cited" % n)
    elif not direct:
        notes.append("Table S%d cited via range" % n)
print("   checked Figure 1-6, S1-S3, Table S1-S8 -> %s"
      % ("all cited" if not [p for p in problems if "not cited" in p] else "MISSING"))
for n in notes:
    print("   note: %s" % n)

print()
print("3. CBI DOCX — embedded images match the current figure files")
docx = os.path.join(CBI, "manuscript", "CBI_manuscript.docx")
with zipfile.ZipFile(docx) as z:
    media = sorted(z.getinfo(n).file_size for n in z.namelist()
                   if n.startswith("word/media/"))
    xml = z.read("word/document.xml").decode("utf-8")
figs = ["Figure_1_Dual_Pathway_Model", "Figure_2_PPI_Network", "Figure_3_Enrichment",
        "Figure_4_Docking", "Figure_5_MD_Simulation", "Figure_6_Transcriptomic"]
disk = sorted(os.path.getsize(os.path.join(CBI, "figures", f + ".png")) for f in figs)
print("   in-DOCX : %s" % media)
print("   on disk : %s" % disk)
if media != disk:
    print("   -> MISMATCH")
    problems.append("CBI DOCX embeds stale figures")
else:
    print("   -> match")
for probe in ["(E) Summary statistics", "(D) NAS-stratified"]:
    if probe in xml:
        problems.append("CBI DOCX still contains %r" % probe)
        print("   STALE in DOCX: %s" % probe)

print()
print("4. CBI figure inventory")
want = ["Figure_1_Dual_Pathway_Model", "Figure_2_PPI_Network", "Figure_3_Enrichment",
        "Figure_4_Docking", "Figure_5_MD_Simulation", "Figure_6_Transcriptomic",
        "Figure_S1_Workflow", "Figure_S2_Virtual_Screening",
        "Figure_S3_GSE130970_Stratified", "Graphical_Abstract"]
for f in want:
    for ext in (".png", ".tiff"):
        p = os.path.join(CBI, "figures", f + ext)
        if not os.path.exists(p):
            problems.append("missing %s%s" % (f, ext))
print("   %d expected files, %s"
      % (len(want) * 2,
         "all present" if not [p for p in problems if p.startswith("missing")] else "MISSING"))

print()
print("5. Files older than the correction pass (2026-10-14) that are deliverables")
deliverables = [
    "CBI_manuscript.docx", "CBI_Cover_Letter.docx", "CBI_Cover_Letter.md",
    "CBI_Highlights.docx", "CBI_Highlights.md", "SUBMISSION_CHECKLIST.md",
    "REVIEWER_SUGGESTIONS.md", "supplementary/supplementary_materials.html",
]
for d in deliverables:
    p = os.path.join(CBI, d.replace("/", os.sep))
    if os.path.exists(p):
        import datetime
        mt = datetime.datetime.fromtimestamp(os.path.getmtime(p))
        flag = "" if mt.date() >= datetime.date(2026, 10, 13) else "   <- OLD"
        print("   %-46s %s%s" % (d, mt.strftime("%Y-%m-%d %H:%M"), flag))

print()
print("=" * 78)
if problems:
    print("OPEN ITEMS (%d):" % len(problems))
    for p in problems:
        print("   - %s" % p)
else:
    print("No open items detected by this check.")
