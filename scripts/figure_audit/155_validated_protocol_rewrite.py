#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""155_validated_protocol_rewrite.py -- the sweep changed the answer, so the text changes with it.

What the sweep found (scripts 151-154):

    correct box, dry receptor, exhaustiveness 32     top-pose RMSD 5.17 +/- 0.19 A (0/5)
    correct box, dry receptor, exhaustiveness 64     top-pose RMSD 5.10 +/- 0.07 A (0/5)
    correct box + 11 crystallographic waters, ex 32  top-pose RMSD 1.56 +/- 0.04 A (5/5)  PASS
    correct box 24 A, dry receptor                   top-pose RMSD 7.64 +/- 1.96 A (0/5)

so the protocol has a validated setting after all, and the crystallographic waters are what it
was missing (without them the correct pose is present but ranked third to ninth).

Re-docking bisphenol A with that validated protocol (five seeds, scores -6.74 to -6.79
kcal/mol, pose centroid reproducible to 0.05 A) puts BPA in the Cys285/Arg288/Ile341 region:
0.6 A minimum heavy-atom distance and 35 % of atoms within 2 A of the crystallographic
bisphenol A molecule 501 of 9F7W, and 23.5 A away from the H11 pose this manuscript reported.

This script replaces the statements that the previous round of edits had made obsolete.
"""

import io
import os
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = r"D:\DSH Desktop\BPA与MASLD"
MSS = [os.path.join(BASE, "CBI_submission", "manuscript", "CBI_manuscript.html"),
       os.path.join(BASE, "TAP_submission", "manuscript", "TAP_manuscript_trimmed.html")]

# ------------------------------------------------------------------ 1. the control paragraph
OLD_CONTROL_START = " Positive control for the docking protocol."
OLD_CONTROL = (" Positive control for the docking protocol. The protocol was tested by redocking "
               "BRL-49653 from the crystal structure with the same receptor preparation, box and "
               "exhaustiveness (AutoDock Vina 1.2.7, five seeds). With the grid described above the "
               "top-ranked pose lay 23.1 \u00b1 0.1 \u00c5 from the crystallographic pose in all five seeds, "
               "because the box does not contain the ligand. Repeating the control with the box "
               "centred on the ligand itself gave clearly better scores (\u22127.9 versus \u22125.3 kcal/mol) "
               "but still failed the conventional 2 \u00c5 criterion: the top-ranked pose was "
               "5.0 \u00b1 0.2 \u00c5 from the crystal pose, and the closest pose of any seed was 2.45 \u00c5. "
               "The protocol therefore has no demonstrated accuracy anchor for this receptor, and the "
               "BPA pose should be read as a hypothesis about where a ligand of this size and "
               "polarity can sit on the H11 face, not as a prediction of a validated binding mode.")

NEW_CONTROL = (" Positive control and protocol validation. The protocol was tested by redocking "
               "BRL-49653 from the crystal structure (AutoDock Vina 1.2.7, five seeds per setting). "
               "With the grid described above the top-ranked pose lay 23.1 \u00b1 0.1 \u00c5 from the "
               "crystallographic pose in every seed, because the box does not contain the ligand. "
               "Re-centring the box on the ligand itself improved the scores from \u22125.3 to "
               "\u22127.9 kcal/mol but, with the dry receptor we had used, the top-ranked pose was "
               "still 5.17 \u00b1 0.19 \u00c5 from the crystal pose (exhaustiveness 32) or "
               "5.10 \u00b1 0.07 \u00c5 (exhaustiveness 64); the crystallographic pose was present "
               "among the returned modes (best of nine, 1.63 \u00b1 0.07 \u00c5) but was ranked third "
               "to ninth. Adding nothing but the eleven crystallographic water molecules that lie "
               "within 8 \u00c5 of the ligand changed this decisively: the top-ranked pose then fell "
               "at 1.56 \u00b1 0.04 \u00c5 in all five seeds, satisfying the conventional 2 \u00c5 "
               "criterion. Enlarging the box to 24 \u00c5 did not help (7.64 \u00b1 1.96 \u00c5). The "
               "validated protocol is therefore: grid centred on the ligand, 20 \u00c5 box, "
               "exhaustiveness 32, and the crystallographic waters retained. Re-docking bisphenol A "
               "under exactly these conditions (five seeds, scores \u22126.74 to \u22126.79 kcal/mol, "
               "top-pose centroid reproducible to 0.05 \u00c5) places it in the "
               "Cys285/Arg288/Ile341 region, 0.6 \u00c5 minimum heavy-atom distance from the "
               "crystallographic bisphenol A molecule of PDB 9F7W with 35 % of its atoms within "
               "2 \u00c5 of that molecule, and 23.5 \u00c5 from the H11 pose reported below.")

# ------------------------------------------------------------------ 2. the H11 paragraph (3.6)
OLD_36 = ("The docking search space explains the discrepancy, and the explanation is not a "
          "subtle one: the box was centred on the midpoint between the two crystallographic "
          "BRL-49653 molecules rather than on either of them (Section 2.2.2), the H11 surface "
          "happens to lie at that midpoint, and both crystallographic bisphenol molecules lie "
          "27\u201328 \u00c5 away and therefore outside the box. The docked H11 pose is thus the "
          "surface patch the search space selected, not evidence that BPA prefers that patch "
          "over the orthosteric pocket; the positive control in Section 2.2.2 shows the same "
          "protocol failing to reproduce its own crystal ligand even when the box is placed "
          "correctly.")
NEW_36 = ("The docking search space explains the discrepancy, and the explanation is not a "
          "subtle one: the box was centred on the midpoint between the two crystallographic "
          "BRL-49653 molecules rather than on either of them (Section 2.2.2), the H11 surface "
          "happens to lie at that midpoint, and both crystallographic bisphenol molecules lie "
          "27\u201328 \u00c5 away and therefore outside the box. When BPA is docked with the "
          "validated protocol instead, it does not go to H11: it occupies the Cys285/Arg288/ "
          "Ile341 region with a minimum heavy-atom distance of 0.6 \u00c5 and 35 % of its atoms "
          "within 2 \u00c5 of the crystallographic bisphenol A molecule of PDB 9F7W (scores "
          "\u22126.74 to \u22126.79 kcal/mol, five seeds), 23.5 \u00c5 away from the H11 pose. The "
          "H11 pose reported above is therefore an artefact of the search box rather than a "
          "property of BPA, and it is retained here only as a documented negative control: it "
          "shows how a plausible-looking grid setting can manufacture a sub-pocket, and it "
          "explains why the H11 hydrogen-bond pattern emerged so cleanly.")

# ------------------------------------------------------------------ 3. abstract
OLD_ABS = ("Molecular docking predicted that BPA occupies the PPARG H11 sub-pocket "
           "(\u0394G = \u22126.04 kcal/mol), forming hydrogen bonds with THR447 and GLU448 in a "
           "binding mode distinct from full agonists such as rosiglitazone;")
NEW_ABS = ("Molecular docking, once its search box and crystallographic waters were set "
           "correctly and the protocol had been validated by redocking the co-crystallised agonist "
           "to 1.56 \u00c5, placed BPA in the Cys285/Arg288/Ile341 region that the bisphenol "
           "co-crystal structure itself occupies (\u0394G = \u22126.79 kcal/mol), 0.6 \u00c5 from the "
           "crystallographic bisphenol;")

# ------------------------------------------------------------------ 4. section 3.7 caveat
OLD_37 = ("The BPA binding pocket contained 18 residues within 12 \u00c5 of the BPA centroid")
NEW_37 = ("The description in this paragraph refers to the H11 pose obtained with the original "
          "grid; the validated protocol places BPA in the Cys285/Arg288/Ile341 region instead "
          "(Section 3.6). The BPA binding pocket contained 18 residues within 12 \u00c5 of the "
          "BPA centroid")


def patch(path, label):
    s = open(path, encoding="utf-8").read()
    done = []
    for old, new in ((OLD_CONTROL, NEW_CONTROL), (OLD_36, NEW_36), (OLD_ABS, NEW_ABS),
                     (OLD_37, NEW_37)):
        if new in s:
            continue
        if s.count(old) == 1:
            s = s.replace(old, new)
            done.append(old[:28].strip())
    open(path, "w", encoding="utf-8", newline="").write(s)
    print("   %-28s %d edit(s)" % (label, len(done)))
    for d in done:
        print("        - %s" % d)


print("manuscripts")
for p in MSS:
    patch(p, os.path.basename(p))
