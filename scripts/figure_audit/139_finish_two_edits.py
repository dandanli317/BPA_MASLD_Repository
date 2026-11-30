# -*- coding: utf-8 -*-
"""139_finish_two_edits.py -- the two anchors script 138 missed (capitalised GLU448, and the
ligand-preparation sentence lives in 2.2.1 rather than 2.2.2)."""

import io
import os
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = r"D:\DSH Desktop\BPA与MASLD"
MSS = [os.path.join(BASE, "CBI_submission", "manuscript", "CBI_manuscript.html"),
       os.path.join(BASE, "TAP_submission", "manuscript", "TAP_manuscript_trimmed.html")]

PAIRS = [
    ("a weaker hydrogen bond between the same BPA oxygen and the GLU448 backbone nitrogen",
     "a weaker contact between the same BPA oxygen and the GLU448 backbone nitrogen"),
    ("optimized using the MMFF94 force field in RDKit",
     "optimized using the MMFF94 force field in RDKit with Gasteiger charges, whereas the "
     "trajectory described in Section 2.4 used AM1-BCC charges with GAFF2; that discontinuity "
     "between the docking and simulation charge models is a limitation of this study"),
]

for p in MSS:
    s = open(p, encoding="utf-8").read()
    done = 0
    for old, new in PAIRS:
        if new in s:
            continue
        if s.count(old) == 1:
            s = s.replace(old, new)
            done += 1
        else:
            print("   %-28s anchor count %d for %r"
                  % (os.path.basename(p), s.count(old), old[:45]))
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("   %-28s %d edit(s)" % (os.path.basename(p), done))

chk = open(MSS[0], encoding="utf-8").read()
print("\nweaker contact      : %s" % ("weaker contact between the same BPA oxygen" in chk))
print("charge discontinuity: %s" % ("that discontinuity between the docking and simulation"
                                    in chk))
