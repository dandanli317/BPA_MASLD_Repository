#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""159_c_class_results_and_reporting.py -- the docking results section and two reporting leftovers.

The docking results section (3.6) still opened with the unvalidated run and called the H11 pose
"the" result, and it referred to itself ("discussed in Section 3.6").  It also needs the
corrected cross-references now that the crystallographic comparison sits in Section 3.7.

Two reporting items that the reviewers raised are closed at the same time: the Methods named
five enrichment libraries while only two are reported, and the trajectory analysis never stated
that molecules were imaged before superposition (the correction that changed a headline
quantity).
"""

import io
import os
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = r"D:\DSH Desktop\BPA与MASLD"
MSS = [os.path.join(BASE, "CBI_submission", "manuscript", "CBI_manuscript.html"),
       os.path.join(BASE, "TAP_submission", "manuscript", "TAP_manuscript_trimmed.html")]

PAIRS = [
    # ---- 3.6 opening --------------------------------------------------------
    ("AutoDock Vina docking of BPA to the PPARG ligand-binding domain yielded a binding affinity "
     "of \u22126.042 kcal/mol (\u221225.3 kJ/mol). The top three binding poses were highly "
     "converged, with RMSD values of 0.17 \u00c5 and 0.27 \u00c5 between the first and second/third "
     "poses, indicating a consistent binding mode; the pose itself is discussed in Section 3.6 "
     "and shown in Figure 4B. BPA was positioned in the H11 helix sub-pocket of PPARG (helix "
     "H11: residues 434\u2013448, the range used throughout this work), rather than the central "
     "Y-shaped ligand-binding cavity where full agonists bind.",
     "Docking BPA into the PPARG ligand-binding domain with the grid of Section 2.2.2, which is "
     "the setting whose control fails to reproduce the crystal ligand, yielded \u22126.042 kcal/mol "
     "(\u221225.3 kJ/mol) and placed BPA on the H11 face (residues 434\u2013448) rather than in the "
     "central Y-shaped cavity where full agonists bind; the top three poses were converged to "
     "0.17 and 0.27 \u00c5. Because the control and the geometry in Figure 4A\u2013B show that this "
     "pose is a product of the search box, it is reported here as an artefact rather than as a "
     "binding mode. The same ligand docked with the validated protocol (Section 2.2.2) gives "
     "\u22126.79 kcal/mol in the Cys285/Arg288/Ile341 region, 0.6 \u00c5 from the crystallographic "
     "bisphenol, and that is the pose analysed in Section 3.7."),

    # ---- 2.1.5: report the libraries that are actually reported -------------
    ("The 19 curated genes were tested against the KEGG 2021 Human [16], GO Biological Process "
     "2023, GO Molecular Function 2023, GO Cellular Component 2023, and DisGeNET databases.",
     "The 19 curated genes were tested against KEGG 2021 Human [16] and GO Biological Process "
     "2023; these are the two libraries on which every enrichment claim in this work rests and "
     "their complete output is deposited as Supplementary Tables S4\u2013S6."),

    # ---- 2.4: state the imaging step ---------------------------------------
    ("Trajectory analysis. Trajectories were analysed with MDTraj",
     "Trajectory analysis. Trajectories were analysed with MDTraj, and every frame was imaged "
     "back into the primary unit cell (MDTraj image_molecules) before any distance, RMSD or "
     "contact calculation, so that no quantity is affected by periodic-boundary wrapping"),
]


def patch(path, label):
    s = open(path, encoding="utf-8").read()
    done = []
    for old, new in PAIRS:
        if new in s:
            continue
        if s.count(old) == 1:
            s = s.replace(old, new)
            done.append(old[:40].replace("\n", " "))
    open(path, "w", encoding="utf-8", newline="").write(s)
    print("   %-28s %d edit(s)" % (label, len(done)))
    for d in done:
        print("        - %s..." % d)


print("manuscripts")
for p in MSS:
    patch(p, os.path.basename(p))

CHK = open(MSS[0], encoding="utf-8").read()
print("\nchecks")
for probe in ("\u22126.042 kcal/mol", "reported here as an artefact",
              "GO Molecular Function 2023", "image_molecules",
              "discussed in Section 3.6"):
    print("   %-38s %s" % (probe, "present" if probe in CHK else "absent"))
