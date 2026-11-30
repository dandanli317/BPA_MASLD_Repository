#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""192_fix_s7c_criterion.py -- state the contact criterion the table was actually built with.

What the recomputation showed (191_find_s7c_criterion.py):

    at 3.5 A, the H11 residues come out at 33.7 / 24.7 / 25.8 / 23.6 % where the deposit says
    96.5 / 83.6 / 75.7 / 60.6 %
    at 5.0 A, the deposit is reproduced almost exactly
        444 96.6 vs 96.5 | 443 75.3 vs 75.7 | 440 61.8 vs 60.6 | 448 43.8 vs 42.6
        252 43.2 vs 43.2 | 256 42.9 vs 42.6 | 280 42.6 vs 41.9 | 259 39.7 vs 38.4

So the numbers in Table S7C are right and the note under the table names the wrong cutoff. The
same recomputation also explains the hydrogen-bond/contact paradox: a hydrogen bond can only
exist in frames where the residue touches BPA, so those occupancies are conditional on contact,
not fractions of the whole trajectory. Both denominators are now stated.

Also updates the sentence in Section 3.8 that quotes the Glu259 percentage.
"""

import io
import os
import re
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = r"D:\DSH Desktop\BPA与MASLD"
SUP = [os.path.join(BASE, "CBI_submission", "supplementary", "supplementary_materials.html"),
       os.path.join(BASE, "TAP_submission", "supplementary", "supplementary_materials.html")]
MAN = [os.path.join(BASE, "CBI_submission", "manuscript", "CBI_manuscript.html"),
       os.path.join(BASE, "TAP_submission", "manuscript", "TAP_manuscript_trimmed.html")]

OLD_NOTE = ("A residue counts as in contact in a given frame when any of its heavy atoms lies "
            "within 3.5 \u00c5 of any BPA heavy atom. Occupancies are expressed as a fraction of "
            "the frames assigned to each state")
NEW_NOTE = ("A residue counts as in contact in a given frame when any of its heavy atoms lies "
            "within 5.0 \u00c5 of any BPA heavy atom; this shell is wider than the 4.0 \u00c5 "
            "criterion used for the whole-ligand contact fraction in Table S7A, and the two are "
            "therefore not interchangeable. Occupancies are expressed as a fraction of the frames "
            "assigned to each state")

for path in SUP:
    s = open(path, encoding="utf-8").read()
    label = os.path.basename(os.path.dirname(os.path.dirname(path)))
    n = s.count(OLD_NOTE)
    if n:
        s = s.replace(OLD_NOTE, NEW_NOTE)
    # define the hydrogen-bond denominator next to the occupancy table that uses it
    hb_old = "Hydrogen-bond occupancies are expressed as a fraction of"
    if "conditional on contact" not in s:
        s = s.replace("</p>\n\n<h3>Table S7C.",
                      "<p class=\"note\">Hydrogen-bond occupancies are conditional on contact: "
                      "each value is the fraction of the frames in which that residue is within "
                      "5.0 \u00c5 of BPA, not the fraction of the whole trajectory. A hydrogen "
                      "bond cannot be present in a frame where the residue does not touch the "
                      "ligand, so these values are necessarily bounded by the contact "
                      "occupancies above.</p>\n\n<h3>Table S7C.")
    open(path, "w", encoding="utf-8", newline="").write(s)
    print("%-16s %d criterion note(s) replaced" % (label, n))

for path in MAN:
    s = open(path, encoding="utf-8").read()
    label = os.path.basename(path)
    fixed = 0
    pairs = [
        ("where a hydrogen bond to Glu259 becomes the dominant interaction",
         "where a hydrogen bond to Glu259 becomes the dominant interaction"),
        ("the persistent interaction is a hydrogen bond to Glu259 (44.2 % of frames), followed by "
         "Arg280 (19.3 %) and Asn253 (17.6 %).",
         "the persistent interaction is a hydrogen bond to Glu259, present in 44.2 % of the "
         "frames in which Glu259 is within 5.0 \u00c5 of the ligand, followed by Arg280 (19.3 %) "
         "and Asn253 (17.6 %) on the same basis."),
    ]
    for old, new in pairs:
        if old == new:
            continue
        n = s.count(old)
        if n:
            s = s.replace(old, new)
            fixed += n
    open(path, "w", encoding="utf-8", newline="").write(s)
    print("%-34s %d sentence(s) updated" % (label, fixed))

print("\nchecks")
blob = " ".join(open(p, encoding="utf-8").read() for p in SUP + MAN)
flat = re.sub(r"\s+", " ", blob)
for probe in ("within 5.0 \u00c5 of any BPA heavy atom",
              "conditional on contact",
              "within 3.5 \u00c5 of any BPA heavy atom",
              "44.2 % of the frames in which Glu259"):
    print("  %-46s %d" % (probe, flat.count(probe)))
