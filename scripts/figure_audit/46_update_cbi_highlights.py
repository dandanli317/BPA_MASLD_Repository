#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""46_update_cbi_highlights.py

Rewrite highlight #2 so it agrees with the corrected curation arithmetic
(81 intersection genes -> 73 excluded, 8 kept, + 11 added from the literature
= the 19 curated genes), then regenerate CBI_Highlights.md and .docx.

Note: the wording the author asked for,
    "81 co-reported genes curated to 19 MASLD targets (8 from intersection, 11 from literature)"
is 90 characters and exceeds Elsevier's 85-character ceiling per highlight, so the
second "from" is dropped, giving 81 characters.
"""
import os
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                    "..", "..", ".."))
MD = os.path.join(BASE, "CBI_submission", "CBI_Highlights.md")
DOCX = os.path.join(BASE, "CBI_submission", "CBI_Highlights.docx")

OLD = "Network toxicology curated 81 co-reported genes to 19 MASLD genes"
NEW = "81 co-reported genes curated to 19 MASLD targets (8 intersection + 11 literature)"

HIGHLIGHTS = [
    "BPA docks into the PPARG H11 sub-pocket (\u0394G = \u22126.04 kcal/mol)",
    NEW,
    "A dual-pathway hypothesis links BPA-PPARG to MASLD lipogenesis",
    "Transcriptomic re-analysis of two MASLD cohorts supports lipogenesis",
    "50 ns MD: rigid H11 pocket, but BPA migrates to a second H3 site",
]

# ---- 1. markdown: rebuild the whole file from HIGHLIGHTS (idempotent)
md = open(MD, encoding="utf-8").read()
if OLD in md:
    md = md.replace(OLD, NEW)
    print("legacy bullet replaced")
md = "# Highlights\n\n" + "\n".join("- " + h for h in HIGHLIGHTS) + "\n"
open(MD, "w", encoding="utf-8", newline="\n").write(md)
print("markdown rebuilt from HIGHLIGHTS")

# ---- 2. docx (same construction as the original generator)
from docx import Document

doc = Document()
p = doc.add_paragraph("Highlights")
p.runs[0].bold = True
for h in HIGHLIGHTS:
    doc.add_paragraph(h, style="List Bullet")
doc.save(DOCX)

# ---- 3. verify
print()
print("=== character counts (Elsevier limit: 85) ===")
ok = True
for i, h in enumerate(HIGHLIGHTS, 1):
    flag = "OK" if len(h) <= 85 else "TOO LONG"
    ok &= len(h) <= 85
    print("  %d. (%3d) %-4s %s" % (i, len(h), flag, h))

md_after = open(MD, encoding="utf-8").read()
print()
print("md bullets        :", md_after.count("\n- "))
print("md matches list   :", all(h in md_after for h in HIGHLIGHTS))
print("old wording gone  :", OLD not in md_after)

import re
import zipfile
with zipfile.ZipFile(DOCX) as z:
    x = z.read("word/document.xml").decode("utf-8")
x = re.sub(r"</w:p>", "\n", x)
x = re.sub(r"<[^>]+>", "", x)
lines = [l.strip() for l in x.split("\n") if l.strip()]
print("docx paragraphs   :", len(lines), "->", lines[0])
for l in lines[1:]:
    print("   ", l)
print("docx matches list :", lines[1:] == HIGHLIGHTS)
print()
print("ALL OK" if ok and lines[1:] == HIGHLIGHTS else "PROBLEM")
