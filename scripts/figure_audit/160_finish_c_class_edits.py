#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""160_finish_c_class_edits.py -- imaging statement (both editions) and TAP's library sentence.

The two remaining edits differ between editions because the TAP copy cites in author-year form
and keeps a slightly different Methods wording.
"""

import io
import os
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = r"D:\DSH Desktop\BPA与MASLD"
CBI = os.path.join(BASE, "CBI_submission", "manuscript", "CBI_manuscript.html")
TAP = os.path.join(BASE, "TAP_submission", "manuscript", "TAP_manuscript_trimmed.html")

IMAGING = ("; every frame was imaged back into the primary unit cell (MDTraj image_molecules) "
           "before any distance, RMSD or contact calculation, so that no reported quantity is "
           "affected by periodic-boundary wrapping")

# ---- imaging statement, both editions
for path, label in ((CBI, "CBI"), (TAP, "TAP")):
    s = open(path, encoding="utf-8").read()
    if "image_molecules" in s:
        print("   %-4s imaging statement already present" % label)
        continue
    anchor = "MDAnalysis (version 2.9.0)"
    i = s.find(anchor)
    if i < 0:
        print("   %-4s !! MDAnalysis anchor not found" % label)
        continue
    j = s.find(".", i)
    s = s[:j] + IMAGING + s[j:]
    open(path, "w", encoding="utf-8", newline="").write(s)
    print("   %-4s imaging statement added" % label)

# ---- TAP library sentence
s = open(TAP, encoding="utf-8").read()
old_start = "The 19 curated genes were tested against the KEGG 2021 Human"
i = s.find(old_start)
if i >= 0:
    j = s.find(".", i)
    old = s[i:j + 1]
    if "two libraries" not in old:
        new = ("The 19 curated genes were tested against KEGG 2021 Human (Kanehisa et al., 2023) "
               "and GO Biological Process 2023; these are the two libraries on which every "
               "enrichment claim in this work rests, and their complete output is deposited as "
               "Supplementary Tables S4-S6.")
        s = s[:i] + new + s[j + 1:]
        open(TAP, "w", encoding="utf-8", newline="").write(s)
        print("   TAP  library sentence tightened")
    else:
        print("   TAP  library sentence already current")

for path, label in ((CBI, "CBI"), (TAP, "TAP")):
    s = open(path, encoding="utf-8").read()
    print("   %-4s image_molecules %s ; MF/CC/DisGeNET %s"
          % (label, "present" if "image_molecules" in s else "absent",
             "absent" if ("GO Molecular Function 2023" not in s and
                          "GO Cellular Component 2023" not in s) else "still present"))
