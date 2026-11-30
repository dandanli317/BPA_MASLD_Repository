#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""145_add_crystal_measurements.py -- replace the asserted comparison with a measured one.

Section 3.6 already said the H11 pose "should not be conflated" with the crystallographic
bisphenol site and then listed reasons why.  With 9F7W downloaded (script 142) and the
trajectory re-reading done (script 144) the comparison can be stated as numbers instead:

    superposition                 1.77 A C-alpha RMSD over 269 residues
    docked BPA vs crystal BPA 501  28.8 A centroid, 22.0 A minimum heavy-atom, no overlap
    docked BPA vs crystal BPA 502  28.6 A centroid, 24.4 A minimum heavy-atom, no overlap
    grid coverage                  both crystallographic BPA molecules lie 27-28 A from the
                                   grid centre, i.e. outside a 20 A box
    shared contacts                the trajectory's second site and the crystallographic
                                   omega-pocket share Leu255, Glu259 and Arg280

The docking protocol therefore could not have reached either crystallographic site, and the
simulation's second site converges on one of them.
"""

import io
import os
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = r"D:\DSH Desktop\BPA与MASLD"
MSS = [os.path.join(BASE, "CBI_submission", "manuscript", "CBI_manuscript.html"),
       os.path.join(BASE, "TAP_submission", "manuscript", "TAP_manuscript_trimmed.html")]

OLD = ("The H11 sub-pocket described here (residues 434\u2013448) is therefore best regarded as an "
       "additional, docking-predicted peripheral site rather than as the experimentally observed "
       "bisphenol site. The difference may reflect the rigid-receptor protocol and the docking "
       "search space used here (grid box centered at (54.7, \u221221.0, 30.5) \u00c5), the absence of "
       "explicit water molecules and crystal contacts in docking, or genuine conformational "
       "plasticity of the peripheral pocket.")

NEW = ("We quantified that relationship rather than asserting it. Superposing the BPA co-crystal "
       "structure (PDB 9F7W) onto the docking receptor gives a C\u03b1 RMSD of 1.77 \u00c5 over 269 "
       "residues, which is accurate enough to place both ligands in one frame. In that frame the "
       "docked H11 pose lies 28.8 \u00c5 from the first crystallographic BPA molecule (minimum "
       "heavy-atom distance 22.0 \u00c5) and 28.6 \u00c5 from the second (24.4 \u00c5), with no atom of "
       "the docked ligand within 2 \u00c5 of either. The H11 sub-pocket described here "
       "(residues 434\u2013448) is therefore best regarded as an additional, docking-predicted "
       "peripheral site rather than as the experimentally observed bisphenol site. The docking "
       "search space explains the discrepancy: both crystallographic bisphenol molecules lie "
       "27\u201328 \u00c5 from the grid centre at (54.7, \u221221.0, 30.5) \u00c5 and therefore outside a "
       "20 \u00c5 box, so a rigid-receptor search of that box could not have recovered them, "
       "regardless of scoring. The absence of explicit water molecules and crystal contacts in "
       "docking and genuine conformational plasticity of the peripheral pocket may contribute as "
       "well.")

# second paragraph: name the shared contact residues
OLD2 = ("The 50 ns trajectory resolves much of the discrepancy between the docked H11 pose and "
        "the crystallographic bisphenol site.")
NEW2 = ("The 50 ns trajectory resolves much of the discrepancy between the docked H11 pose and "
        "the crystallographic bisphenol site. Its second site shares three contact residues with "
        "the crystallographic \u03a9-pocket site, Leu255, Glu259 and Arg280, so the two independent "
        "lines of evidence converge on the same surface region even though they disagree on the "
        "H11 pose.")


def patch(path, label):
    s = open(path, encoding="utf-8").read()
    done = 0
    for old, new in ((OLD, NEW), (OLD2, NEW2)):
        if new in s:
            continue
        if s.count(old) == 1:
            s = s.replace(old, new)
            done += 1
    open(path, "w", encoding="utf-8", newline="").write(s)
    print("   %-28s %d edit(s)" % (label, done))


print("manuscripts")
for p in MSS:
    patch(p, os.path.basename(p))
