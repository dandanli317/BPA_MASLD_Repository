# -*- coding: utf-8 -*-
"""85_sync_pdfs_and_update_figure_checks.py

After the 600 dpi upgrade each submission folder holds 36 figure files
(12 PNG + 12 TIFF + 12 vector PDF).  Two follow-ups:

1. PDFs written separately into the two folders are visually identical but not
   byte-identical, because matplotlib stamps a creation date into each file.
   The CBI copy is promoted as the reference and copied over the TAP copy, so
   the "both folders are byte-identical" invariant still holds.

2. The verification suite still asserted the old file count (24).  It now
   asserts 36 and additionally requires a vector PDF for every figure.
"""

import io
import os
import shutil
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

import hashlib

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))))


def R(*p):
    return os.path.join(BASE, *p)


CBI = R("CBI_submission", "figures")
TAP = R("TAP_submission", "figures")

print("1. make the two figure folders byte-identical (PDFs included)")
fixed = 0
for name in sorted(os.listdir(CBI)):
    a, b = os.path.join(CBI, name), os.path.join(TAP, name)
    if not os.path.isfile(b):
        print("  missing in TAP: %s" % name)
        continue
    ha = hashlib.sha256(open(a, "rb").read()).hexdigest()
    hb = hashlib.sha256(open(b, "rb").read()).hexdigest()
    if ha != hb:
        shutil.copy2(a, b)
        fixed += 1
        print("  synced %s" % name)
print("  %d file(s) synchronised" % fixed)

print("2. update the verification suite")
P = R("CBI_submission", "scripts", "figure_audit", "35_verify_final_state.py")
s = open(P, encoding="utf-8").read()
OLD = ('check("both figure directories hold 24 files", len(c) == 24 and len(t) == 24,\n'
       '      "%d / %d" % (len(c), len(t)))')
NEW = ('# 12 figures x (PNG + TIFF + vector PDF) = 36 files per folder\n'
       'check("both figure directories hold 36 files (png+tiff+pdf)",\n'
       '      len(c) == 36 and len(t) == 36, "%d / %d" % (len(c), len(t)))\n'
       'check("every figure has a vector PDF",\n'
       '      all(f.endswith(".pdf") for f in c) and\n'
       '      len([f for f in c if f.endswith(".pdf")]) == 12,\n'
       '      len([f for f in c if f.endswith(".pdf")]))')
if NEW in s:
    print("  already updated")
else:
    n = s.count(OLD)
    if n != 1:
        sys.exit("expected 1 match for the file-count check, found %d" % n)
    open(P, "w", encoding="utf-8", newline="").write(s.replace(OLD, NEW))
    print("  patched 35_verify_final_state.py")

print("done")
