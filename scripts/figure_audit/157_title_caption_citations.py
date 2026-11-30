#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""157_title_caption_citations.py -- the new title, the new Figure 4 caption, and the two
citations that pointed at panels that no longer exist.

Title.  The previous title promised a dual-pathway hypothesis anchored on a docking result that
turned out to be an artefact of the search box.  The new one states what the paper now shows:
network toxicology plus a docking protocol that was validated, corrected, and shown to converge
with a co-crystal structure and with the trajectory, on the Cys285 / omega pocket.

Caption.  Figure 4 is now four panels: the misplaced box, the three poses in one frame, and the
redocking control scored two ways.

Citations.  "(Figure 4A)" referred to a pose schematic that no longer exists and "(Figure 4B)"
to a 2D interaction diagram that has been removed from the figure; the interaction geometry is
reported in the text and in Supplementary Table S7C.
"""

import io
import os
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = r"D:\DSH Desktop\BPA与MASLD"
MSS = [os.path.join(BASE, "CBI_submission", "manuscript", "CBI_manuscript.html"),
       os.path.join(BASE, "TAP_submission", "manuscript", "TAP_manuscript_trimmed.html")]

OLD_TITLE = ("Integrated Network Toxicology and Molecular Docking Suggest a Dual-Pathway "
             "Hypothesis Linking the Bisphenol A\u2013PPARG Interaction to "
             "Metabolic Dysfunction-Associated Steatotic Liver Disease")
NEW_TITLE = ("Bisphenol A Occupies the PPARG Cys285/\u03a9 Pocket Rather Than the H11 "
             "Sub-Pocket: A Search-Box Artefact, Detectable by Re-Docking, and Convergence of "
             "Validated Docking, 50 ns Molecular Dynamics and a Co-Crystal Structure")

OLD_CAP_START = '<p class="fig-caption"><strong>Figure 4. Molecular Docking of BPA to PPARG.'
NEW_CAP = ('<p class="fig-caption"><strong>Figure 4. Search space, docked poses and the '
           're-docking control.</strong> (A) The 20 \u00c5 search box used for the docking '
           'reported in this study. The 2PRG asymmetric unit contains two PPARG '
           'ligand-binding domains, each with one BRL-49653 molecule (green, orange); the box '
           'was centred on the midpoint of the two (black cross, 20.2 \u00c5 from either '
           'centroid) and therefore contains no atom of the ligand it was meant to enclose. '
           '(B) The same frame with three BPA poses: the pose obtained with the grid in (A), '
           'which sits on the H11 face (red); the crystallographic BPA molecule of the bisphenol '
           'co-crystal structure PDB 9F7W, superposed onto this receptor (C\u03b1 RMSD 1.77 \u00c5 '
           'over 269 residues; blue); and the pose obtained with the validated protocol '
           '(purple), whose minimum heavy-atom distance to the crystallographic molecule is '
           '0.6 \u00c5. The red pose is 22.0 \u00c5 from the crystallographic molecule and '
           '23.5 \u00c5 from the purple one. (C) Re-docking control, top-ranked pose: BRL-49653 '
           'was re-docked with its own crystal coordinates under four settings, five seeds '
           'each, and the RMSD to the crystallographic pose is plotted per seed with the mean '
           'as a bar. Centre and box as in (A) except where stated; \u201cdry\u201d means the '
           'receptor without crystallographic waters. (D) The same runs scored on the best of the '
           'nine returned modes, which shows that without the waters the correct pose is present '
           'but ranked third to ninth. All structure panels are projections onto the x\u2013z '
           'plane. No experimental structure of a BPA\u2013PPARG complex was determined in this '
           'study.</p>')

CITE_FIXES = [
    ("27 \u00c5 between the first and second/third poses, indicating a consistent binding mode "
     "(Figure 4A).",
     "27 \u00c5 between the first and second/third poses, indicating a consistent binding mode; "
     "the pose itself is discussed in Section 3.6 and shown in Figure 4B."),
    ("9\u00b0) (Figure 4B).",
     "9\u00b0), and per-residue contact distances are listed in Supplementary Table S7C."),
]


def patch(path, label):
    s = open(path, encoding="utf-8").read()
    done = []
    if NEW_TITLE in s:
        done.append("title (already)")
    elif OLD_TITLE in s:
        s = s.replace(OLD_TITLE, NEW_TITLE)
        done.append("title")
    # caption
    i = s.find(OLD_CAP_START)
    if i >= 0:
        j = s.find("</p>", i)
        old = s[i:j + 4]
        if NEW_CAP not in old:
            s = s[:i] + NEW_CAP + s[j + 4:]
            done.append("caption")
    for old, new in CITE_FIXES:
        if new in s:
            continue
        if s.count(old) == 1:
            s = s.replace(old, new)
            done.append("citation")
    open(path, "w", encoding="utf-8", newline="").write(s)
    print("   %-28s %s" % (label, ", ".join(done) or "nothing to do"))


print("manuscripts")
for p in MSS:
    patch(p, os.path.basename(p))

# cover letter title
CL = os.path.join(BASE, "CBI_submission", "CBI_Cover_Letter.md")
s = open(CL, encoding="utf-8").read()
if OLD_TITLE in s:
    s = s.replace(OLD_TITLE, NEW_TITLE)
    open(CL, "w", encoding="utf-8", newline="").write(s)
    print("   %-28s title updated" % "CBI_Cover_Letter.md")
elif NEW_TITLE in s:
    print("   %-28s title already current" % "CBI_Cover_Letter.md")
else:
    print("   %-28s !! title not found" % "CBI_Cover_Letter.md")
