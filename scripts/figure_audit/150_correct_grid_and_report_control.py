#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""150_correct_grid_and_report_control.py -- the docking box was mis-specified, and the control
shows it.

What the deposited configuration shows (results/docking/vina_config_corrected.txt, dated
2026-06-08) and what the coordinates confirm:

    the 2PRG asymmetric unit contains two PPARgamma LBD chains, each with one BRL-49653
    the "corrected" grid centre (54.7, -21.0, 30.5) is the midpoint of those two ligands
      (54.74, -20.97, 30.48; 0.05 A apart), 40.3 A apart themselves
    that midpoint lies 20.1 A from either ligand, and 2.8-2.9 A from Thr447 and Gln444, i.e.
      on the H11 surface of the monomer used as receptor
    a 20 A box centred there contains no atom of either crystallographic ligand
      (nearest atom 16.3 A from the centre)

Positive control with AutoDock Vina 1.2.7, five seeds, the manuscript's parameters:

    manuscript grid      top-pose RMSD 23.10, 23.21, 23.10, 23.29, 23.13 A (0/5 within 2 A)
    ligand-centred grid  top-pose RMSD  5.53,  5.03,  5.06,  5.01,  5.22 A (0/5 within 2 A);
                         best secondary pose 2.45 A

This script writes those numbers into Methods and results, and states the consequence: the
docked site is the surface patch the box was centred on, and the BPA pose is a hypothesis
rather than a validated prediction.
"""

import io
import os
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = r"D:\DSH Desktop\BPA与MASLD"
MSS = [os.path.join(BASE, "CBI_submission", "manuscript", "CBI_manuscript.html"),
       os.path.join(BASE, "TAP_submission", "manuscript", "TAP_manuscript_trimmed.html")]

OLD_GRID = ("The search grid was centered at coordinates (54.7, \u221221.0, 30.5 \u00c5) \u2014 the "
            "geometric centroid of the co-crystallized full PPARG agonist BRL-49653 "
            "(rosiglitazone) in the 2PRG crystal structure \u2014 with dimensions of "
            "20.0 \u00d7 20.0 \u00d7 20.0 \u00c5\u00b3. This grid size was chosen to adequately "
            "encompass the entire PPARG ligand-binding pocket (H11 helix sub-pocket) while "
            "providing sufficient sampling volume to allow ligand reorientation during docking.")

NEW_GRID = ("The search grid was centered at coordinates (54.7, \u221221.0, 30.5 \u00c5) with "
            "dimensions of 20.0 \u00d7 20.0 \u00d7 20.0 \u00c5\u00b3. That centre was intended to be "
            "the centroid of the co-crystallized full agonist BRL-49653 (rosiglitazone), but the "
            "2PRG asymmetric unit contains two PPARG ligand-binding domains, each carrying one "
            "BRL-49653 molecule 40.3 \u00c5 apart, and the centre actually used is the midpoint of "
            "the two copies (calculated midpoint 54.74, \u221220.97, 30.48 \u00c5). That midpoint lies "
            "20.1 \u00c5 from either ligand and 2.8\u20132.9 \u00c5 from Thr447 and Gln444, so it falls on "
            "the H11 surface of the receptor, and a 20 \u00c5 box centred there contains no atom of "
            "either crystallographic ligand (the nearest ligand atom is 16.3 \u00c5 from the centre). "
            "We report this because it determines where the docked poses can lie, and we quantify "
            "its effect in the positive control below.")

CONTROL = (" Positive control for the docking protocol. The protocol was tested by redocking "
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

OLD_36 = ("The docking search space explains the discrepancy: both crystallographic bisphenol "
          "molecules lie 27\u201328 \u00c5 from the grid centre at (54.7, \u221221.0, 30.5) \u00c5 and "
          "therefore outside a 20 \u00c5 box, so a rigid-receptor search of that box could not have "
          "recovered them, regardless of scoring.")
NEW_36 = ("The docking search space explains the discrepancy, and the explanation is not a "
          "subtle one: the box was centred on the midpoint between the two crystallographic "
          "BRL-49653 molecules rather than on either of them (Section 2.2.2), the H11 surface "
          "happens to lie at that midpoint, and both crystallographic bisphenol molecules lie "
          "27\u201328 \u00c5 away and therefore outside the box. The docked H11 pose is thus the "
          "surface patch the search space selected, not evidence that BPA prefers that patch "
          "over the orthosteric pocket; the positive control in Section 2.2.2 shows the same "
          "protocol failing to reproduce its own crystal ligand even when the box is placed "
          "correctly.")


def patch(path, label):
    s = open(path, encoding="utf-8").read()
    done = []
    if NEW_GRID not in s and s.count(OLD_GRID) == 1:
        s = s.replace(OLD_GRID, NEW_GRID)
        done.append("2.2.2 grid")
    if "Positive control for the docking protocol" not in s:
        i = s.find("The exhaustiveness parameter was set to 32")
        if i > 0:
            j = s.find("</p>", i)
            s = s[:j] + CONTROL + s[j:]
            done.append("2.2.2 control")
    if NEW_36 not in s and s.count(OLD_36) == 1:
        s = s.replace(OLD_36, NEW_36)
        done.append("3.6")
    open(path, "w", encoding="utf-8", newline="").write(s)
    print("   %-28s %s" % (label, ", ".join(done) or "nothing to do"))


print("manuscripts")
for p in MSS:
    patch(p, os.path.basename(p))
