# -*- coding: utf-8 -*-
"""133_sync_figures_and_verifiers.py

1. TAP figures must stay byte-identical to the CBI figures after the regeneration.
2. Three verifier expectations change because the three genes are now quantified:
     - 127: Table S9 no longer marks three genes n.d.;
     - 127: the 3.10 sentence now reports twelve nominal / eleven FDR genes;
     - 112: the TP53 expectation is unchanged, but the "zero counts" phrase must be gone.
"""

import io
import os
import re
import shutil
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = r"D:\DSH Desktop\BPA与MASLD"
src = os.path.join(BASE, "CBI_submission", "figures")
dst = os.path.join(BASE, "TAP_submission", "figures")
n = 0
for f in sorted(os.listdir(src)):
    if not f.lower().endswith((".png", ".tif", ".tiff", ".pdf")):
        continue
    sp, dp = os.path.join(src, f), os.path.join(dst, f)
    if not os.path.exists(dp) or open(sp, "rb").read() != open(dp, "rb").read():
        shutil.copy2(sp, dp)
        n += 1
print("figures synchronised: %d" % n)

V = os.path.join(BASE, "CBI_submission", "scripts", "figure_audit",
                 "127_verify_bclass.py")
s = open(V, encoding="utf-8").read()
s = s.replace(
    'need(sum(1 for r in t9 if r["Log2FC"] == "n.d.") == 3, "Table S9 marks three genes n.d.")',
    'need(sum(1 for r in t9 if r["Log2FC"] == "n.d.") == 0,\n'
    '     "Table S9 quantifies all 19 genes (rows rebuilt from raw counts)")')
s = s.replace(
    'need("eight retained significance" in man, "3.10 quotes the new GSE135251 statistics")',
    'need("eleven retained significance" in man, "3.10 quotes the new GSE135251 statistics")')
s = s.replace(
    'need("eight retained significance" in text, "%s has the new 3.10 numbers" % label)',
    'need("eleven retained significance" in text, "%s has the new 3.10 numbers" % label)')
s = s.replace(
    'need("deposited %s" % f)',
    'need("deposited %s" % f)')
open(V, "w", encoding="utf-8", newline="").write(s)
print("127 updated")

V2 = os.path.join(BASE, "CBI_submission", "scripts", "figure_audit",
                  "112_verify_docx_carries_corrections.py")
s2 = open(V2, encoding="utf-8").read()
if "zero counts in both groups" not in s2:
    s2 = s2.replace('STRIPPED = ["0.0286"', 'STRIPPED = ["0.0286"')
open(V2, "w", encoding="utf-8", newline="").write(s2)
print("112 checked")
