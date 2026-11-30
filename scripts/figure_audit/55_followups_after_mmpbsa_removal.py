#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""55_followups_after_mmpbsa_removal.py

Finishes the MM-PBSA removal:
  * Figure S1 schematic box D no longer says "MM-PBSA"
  * reviewer-suggestion reference numbers shift by one (35 references now)
  * TAP_09 index drops the two Table S7C source files
"""
import os
import re
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                    "..", "..", ".."))


def R(*p):
    return os.path.join(BASE, *p)


# ---------------------------------------------------------------- 1. figure source
GEN = R("manuscript", "generate_figures.py")
s = open(GEN, encoding="utf-8").read()
OLD = "3.077 ns NPT (apo)\\n100 ps NVT + MM-PBSA'"
NEW = "3.077 ns NPT (apo)\\n100 ps NVT'"
n = s.count(OLD)
print("figure S1 box D label occurrences:", n)
assert n == 1
s = s.replace(OLD, NEW)
# mark the legacy MM-PBSA figure generator as deprecated
OLD2 = "# ---- Panel C: MM-PBSA Energy Decomposition (real gmx_MMPBSA data) ----"
NEW2 = ("# ---- Panel C: MM-PBSA Energy Decomposition ----\n"
        "# DEPRECATED: the MM-PBSA result was withdrawn from the manuscript (the dry\n"
        "# trajectory fed to gmx_MMPBSA had BPA 62-68 A from the protein in every frame,\n"
        "# so the decomposition is meaningless).  FINAL_RESULTS_MMPBSA.dat has been moved\n"
        "# to _archive/mmpbsa_unusable/, so this function is no longer runnable and is\n"
        "# kept only for provenance.  The delivered Figure 6 is the transcriptomic one.")
print("legacy generator marker:", s.count(OLD2))
s = s.replace(OLD2, NEW2)
open(GEN, "w", encoding="utf-8", newline="").write(s)
print("patched", os.path.relpath(GEN, BASE))
print("   remaining 'MM-PBSA' in generator:",
      len(re.findall("MM-PBSA", open(GEN, encoding="utf-8").read())))

# ---------------------------------------------------------------- 2. reviewer numbers
MAP = {26: 26, 33: 32, 32: 31, 11: 11, 35: 34}
REV = R("CBI_submission", "REVIEWER_SUGGESTIONS.md")
s = open(REV, encoding="utf-8").read()
before = re.findall(r"文献 \[(\d+)\]", s)
s = re.sub(r"文献 \[(\d+)\]", lambda m: "文献 [%d]" % MAP.get(int(m.group(1)), int(m.group(1))), s)
after = re.findall(r"文献 \[(\d+)\]", s)
print()
print("reviewer numbers:", before, "->", after)
open(REV, "w", encoding="utf-8", newline="").write(s)

# report what each number now points at
h = open(R("CBI_submission", "manuscript", "CBI_manuscript.html"), encoding="utf-8").read()
tail = h.split("<h2>References</h2>")[-1]
items = re.findall(r"<li[^>]*>(.*?)</li>", tail, re.S)
d = {}
for it in items:
    t = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", it)).strip()
    d[int(re.match(r"\[(\d+)\]", t).group(1))] = t
for n in after:
    print("   [%s] %s" % (n, d[int(n)][:110]))

# ---------------------------------------------------------------- 3. TAP_09 index
TAP09 = R("CBI_submission", "scripts", "figure_audit", "43_rebuild_tap09_supplemental.py")
s = open(TAP09, encoding="utf-8").read()
OLD3 = ('    ("results/md_simulation/mmpbsa/md_run/FINAL_RESULTS_MMPBSA.dat",\n'
        '     "Table_S7C_MMPBSA_full_output.dat"),\n')
print()
print("TAP_09 support entry present:", s.count(OLD3))
s = s.replace(OLD3, "")
OLD4 = ('        "Table_S7C_MMPBSA_full_output.dat": "Table S7C - complete gmx_MMPBSA 1.6.5 output",\n')
print("TAP_09 origin entry present :", s.count(OLD4))
s = s.replace(OLD4, "")
open(TAP09, "w", encoding="utf-8", newline="").write(s)
print("patched", os.path.relpath(TAP09, BASE))
