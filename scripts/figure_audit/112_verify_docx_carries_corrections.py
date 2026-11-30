#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""112_verify_docx_carries_corrections.py -- the rebuilt DOCX must contain the fixes."""

import io
import re
import sys
import zipfile

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

BASE = r"D:\DSH Desktop\BPA与MASLD"
DOCS = {
    "CBI docx": (BASE + r"\CBI_submission\manuscript\CBI_manuscript.docx",
                 ["4.3 \u00d7 10\u207b\u00b9\u2070", "1.4 \u00d7 10\u207b\u2076",
                  "leaves it within about 4 ns",
                  "occurring at residue 243", "TP53 (Log\u2082FC = +0.32",
                  "control-to-case ratio (1:20.6)",
                  "three of the ten top-ranked terms"]),
    "TAP docx": (BASE + r"\TAP_submission\manuscript\TAP_manuscript_final.docx",
                 ["4.3 \u00d7 10\u207b\u00b9\u2070", "1.4 \u00d7 10\u207b\u2076",
                  "leaves it within about 4 ns",
                  "the larger and histologically better-characterized cohort"]),
    "ZH docx": (BASE + r"\CBI_submission\manuscript\CBI_manuscript_zh.docx",
                ["4.3 \u00d7 10\u207b\u00b9\u2070", "1.4 \u00d7 10\u207b\u2076",
                 "残基 243", "TP53", "1:20.6"]),
    "SUPP docx": (BASE + r"\CBI_submission\supplementary\CBI_Supplementary_Materials.docx",
                  ["1.4 \u00d7 10\u207b\u2076"]),
}
STRIPPED = ["0.0286", "p \u2248 1.0", "well-balanced", "100 ps NVT trajectory was available",
            "exchanges between the H11 site"]
bad = 0
for name, (path, needles) in DOCS.items():
    with zipfile.ZipFile(path) as z:
        xml = z.read("word/document.xml").decode("utf-8", "replace")
    plain = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", xml))
    print("== %s (%d chars of text)" % (name, len(plain)))
    for n in needles:
        hit = n in plain
        print("   %-55s %s" % (n[:55], "present" if hit else "MISSING"))
        bad += 0 if hit else 1
    for s in STRIPPED:
        if s in plain:
            print("   STILL PRESENT: %s" % s)
            bad += 1
print("\n%s" % ("DOCX FILES CARRY THE CORRECTIONS" if bad == 0 else "%d problem(s)" % bad))
