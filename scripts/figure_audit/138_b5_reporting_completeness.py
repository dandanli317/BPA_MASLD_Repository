#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""138_b5_reporting_completeness.py -- four reporting gaps the reviewers flagged.

  R2-M3   the enrichment count is quoted without its base, so "111 significantly enriched
          pathways" reads as if the test had returned 111 out of everything.  It returned 111
          of 170 tested terms; saying so makes the breadth of the result visible and supports
          the comparative use the manuscript actually makes of it.

  R1-M6   docking used Gasteiger charges with MMFF94 optimisation while the MD used GAFF2
          (AM1-BCC) charges; the discontinuity is never stated.

  R1-M7   the Glu448 contact is 3.80 A at 106.9 degrees, which is at the edge of what can be
          called a hydrogen bond; the text should keep the geometry and lower the word.

  R3-M8   the Data Availability statement does not identify the repository, its manifest or a
          version, and it names an input file (md_50ns.mdp) that no longer exists.
"""

import io
import os
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = r"D:\DSH Desktop\BPA与MASLD"
MSS = [os.path.join(BASE, "CBI_submission", "manuscript", "CBI_manuscript.html"),
       os.path.join(BASE, "TAP_submission", "manuscript", "TAP_manuscript_trimmed.html")]

FRAGS = [
    # (a) enrichment base
    ("111 significantly enriched pathways (p.adjust &lt; 0.05)",
     "111 significantly enriched pathways out of the 170 KEGG terms tested (p.adjust &lt; 0.05)"),
    # (c) Glu448 geometry -> weaker wording
    ("a weaker hydrogen bond between the same BPA oxygen and the backbone nitrogen of Glu448",
     "a weaker contact between the same BPA oxygen and the backbone nitrogen of Glu448"),
    # (d) data availability
    ("All computational scripts, data processing pipelines, and analysis results are available "
     "in the project repository.",
     "All computational scripts, data-processing pipelines and analysis results are available in "
     "the project repository, which ships a MANIFEST.csv listing every file with its size and "
     "SHA-256 hash so that a reader can verify exactly what was analysed (904 files; the "
     "manifest hash identifies the deposited version)."),
    ("The BPA-PPARG docking pose, MD simulation input files, and the GROMACS equilibration and "
     "production input files (nvt.mdp, npt.mdp, md_50ns.mdp) are included in the supplementary "
     "materials.",
     "The BPA-PPARG docking output, the 50 ns trajectory with its energy file, and the GROMACS "
     "input files actually used (em.mdp, nvt.mdp, npt.mdp, md.mdp, bpa.itp, complex.top) are "
     "included in the repository, together with the label vectors, the corrected GSE135251 count "
     "matrix and the per-gene statistics behind Tables S3, S9 and S10."),
]

# (b) charge-model discontinuity, inserted in section 2.2.2
ANCHOR_222 = ("The ligand was prepared with RDKit")
CHARGE_NOTE = (" Docking and simulation used different charge models (Gasteiger for docking, "
               "AM1-BCC/GAFF2 for the trajectory); this discontinuity is a limitation of the "
               "study and is stated again in Section 3.6.")


def patch(path, label, has_anchor):
    s = open(path, encoding="utf-8").read()
    done = 0
    for old, new in FRAGS:
        if new in s:
            continue
        if s.count(old) == 1:
            s = s.replace(old, new)
            done += 1
    if has_anchor and CHARGE_NOTE.strip() not in s:
        i = s.find(ANCHOR_222)
        if i > 0:
            j = s.find("</p>", i)
            if j > 0:
                s = s[:j] + CHARGE_NOTE + s[j:]
                done += 1
    open(path, "w", encoding="utf-8", newline="").write(s)
    print("   %-28s %d edit(s)" % (label, done))


print("manuscripts")
for p in MSS:
    patch(p, os.path.basename(p), True)

chk = open(MSS[0], encoding="utf-8").read()
for probe in ("out of the 170 KEGG terms tested", "weaker contact between the same BPA oxygen",
              "MANIFEST.csv listing every file", "Gasteiger for docking"):
    print("   %-52s %s" % (probe[:52], "present" if probe in chk else "MISSING"))
