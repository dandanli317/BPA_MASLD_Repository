#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""60_fix_figureS1_md_box.py

Figure S1 still described the previous MD setup in two places: the schematic box D
("GROMACS 2021.4 / ff19SB / 3.077 ns NPT (apo) / 100 ps NVT") and the caption
("GROMACS 2021.4 (AMBER99SB-ILDN; ff19SB/GAFF2), 3.077 ns apo NPT + 100 ps complex NVT").
Both are brought in line with the 50 ns protocol.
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


# ---------------------------------------------------------------- 1. schematic label
GEN = R("manuscript", "generate_figures.py")
s = open(GEN, encoding="utf-8").read()
OLD = "'D. MD Simulation\\nGROMACS 2021.4\\nAMBER99SB-ILDN / ff19SB\\n3.077 ns NPT (apo)\\n100 ps NVT'"
NEW = "'D. MD Simulation\\nGROMACS 2026.3\\nAMBER99SB-ILDN / GAFF2\\n50 ns NPT (complex)\\n3.077 ns apo control'"
n = s.count(OLD)
print("box D label occurrences:", n)
assert n == 1
s = s.replace(OLD, NEW)
open(GEN, "w", encoding="utf-8", newline="").write(s)
print("generate_figures.py updated")

# ---------------------------------------------------------------- 2. caption
OLD_CAP = ("GROMACS 2021.4 (AMBER99SB-ILDN; ff19SB/GAFF2), 3.077 ns apo NPT + 100 ps "
           "complex NVT")
NEW_CAP = ("GROMACS 2026.3 (AMBER99SB-ILDN; GAFF2), 50 ns NPT of the BPA-PPARG complex, "
           "with a 3.077 ns apo control shown in Figure S5")
for p in (R("CBI_submission", "supplementary", "supplementary_materials.html"),
          R("TAP_submission", "supplementary", "supplementary_materials.html")):
    h = open(p, encoding="utf-8").read()
    c = h.count(OLD_CAP)
    print("%-30s caption occurrences: %d" % (os.path.basename(p), c))
    if c:
        open(p, "w", encoding="utf-8", newline="").write(h.replace(OLD_CAP, NEW_CAP))
        print("   caption updated")

# ---------------------------------------------------------------- 3. any other stale bits
BAD = ["ff19SB", "GROMACS 2021.4", "100 ps complex NVT", "100 ps NVT"]
for p in (R("CBI_submission", "supplementary", "supplementary_materials.html"),
          R("TAP_submission", "supplementary", "supplementary_materials.html"),
          R("CBI_submission", "manuscript", "CBI_manuscript.html"),
          R("TAP_submission", "manuscript", "TAP_manuscript_trimmed.html")):
    h = open(p, encoding="utf-8").read()
    hits = {b: h.count(b) for b in BAD if h.count(b)}
    print("%-56s %s" % (os.path.relpath(p, BASE), hits if hits else "clean"))
