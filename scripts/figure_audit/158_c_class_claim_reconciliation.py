#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""158_c_class_claim_reconciliation.py -- make every claim match the corrected structure.

The docking result changed from "BPA occupies the H11 sub-pocket" to "the protocol, once
validated, puts BPA where the co-crystal structure puts it, and the H11 pose is an artefact of
the search box".  The methods and Section 3.6 already say so; this script brings the rest of the
text in line:

    Section 3.5   pathway-1 narrative (docking sentence and the signalling chain)
    Section 3.6   the sentence that still called H11 an "additional peripheral site"
    Section 3.9   two sentences that still called the H11 pose a binding mode
    Section 4     two sentences that predicted a "structurally distinct H11 sub-pocket"
    Conclusions   the summary that still opened with H11
    claim verbs   "strongly validates" and "robustly validated" for a two-cohort re-analysis
                  that is, as the manuscript itself now says, mixed for the inflammatory arm
"""

import io
import os
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = r"D:\DSH Desktop\BPA与MASLD"
MSS = [os.path.join(BASE, "CBI_submission", "manuscript", "CBI_manuscript.html"),
       os.path.join(BASE, "TAP_submission", "manuscript", "TAP_manuscript_trimmed.html")]

PAIRS = [
    # ---- 3.5: the docking sentence and what follows -------------------------
    ("Molecular docking predicts that BPA occupies the PPARG H11 helix sub-pocket "
     "(\u0394G = \u22126.04 kcal/mol), with hydrogen bonds to THR447 and GLU448. This binding "
     "mode is structurally distinct from that of full PPARG agonists such as rosiglitazone, "
     "which occupy the central Y-shaped cavity.",
     "Once its search box and crystallographic waters were set correctly and the protocol had "
     "been validated by redocking the co-crystallised agonist to 1.56 \u00c5 (Section 2.2.2), "
     "molecular docking placed BPA in the Cys285/Arg288/Ile341 region that the bisphenol "
     "co-crystal structure occupies (\u0394G = \u22126.79 kcal/mol; minimum heavy-atom distance to "
     "the crystallographic bisphenol 0.6 \u00c5), and not in the central Y-shaped cavity used by "
     "full agonists such as rosiglitazone. The pose obtained with the original grid, on the H11 "
     "face, is retained only as the documented artefact of Section 3.6."),

    # ---- 3.5: the inferred chain -------------------------------------------
    ("BPA-PPARG binding in the H11 sub-pocket \u2192 AMPK activation",
     "BPA-PPARG binding in the Cys285/\u03a9 region \u2192 AMPK activation"),
    ("whether BPA-PPARG binding in the H11 sub-pocket produces the predicted",
     "whether BPA-PPARG binding in the Cys285/\u03a9 region produces the predicted"),

    # ---- 3.6: the sentence that still called H11 a site --------------------
    ("The H11 sub-pocket described here (residues 434\u2013448) is therefore best regarded as an "
     "additional, docking-predicted peripheral site rather than as the experimentally observed "
     "bisphenol site.",
     "The H11 patch described here (residues 434\u2013448) is therefore not a binding site at all "
     "but the surface region the search box happened to enclose (Section 2.2.2)."),

    # ---- 3.9: two sentences about the H11 pose -----------------------------
    ("The H11 sub-pocket should therefore be read as a favourable but not exclusive binding mode.",
     "The H11 pose should therefore be read as a product of the search box rather than as a "
     "binding mode."),
    ("a single trajectory samples both the docking-predicted H11 site and the crystallographic "
     "H3/C285 region, with the latter dominating",
     "a single trajectory samples both the H11 patch of the original docked pose and the "
     "crystallographic H3/C285 region, with the latter dominating"),

    # ---- 4: prediction statements ------------------------------------------
    ("BPA is also predicted to occupy a structurally distinct sub-pocket (H11 vs. central "
     "Y-shaped cavity), and whether this non-canonical binding mode can activate AMPK signaling "
     "is entirely unknown.",
     "BPA is predicted to occupy a peripheral region (Cys285/\u03a9; Section 3.6) rather than the "
     "central Y-shaped cavity of full agonists, and whether this non-canonical binding mode can "
     "activate AMPK signaling is entirely unknown."),
    ("under the control of a weak H11 sub-pocket ligand, has not been established",
     "under the control of a weak peripheral ligand, has not been established"),

    # ---- conclusions --------------------------------------------------------
    ("(1) a testable, computationally inferred dual-pathway hypothesis in which BPA binding to "
     "the PPARG H11 sub-pocket",
     "(1) a testable, computationally inferred dual-pathway hypothesis in which BPA binding to "
     "the PPARG Cys285/\u03a9 region"),

    # ---- claim verbs --------------------------------------------------------
    ("strongly validates the lipogenic pathway", "supports the lipogenic pathway"),
]

# a second pass for the remaining "robustly validated" phrasing
SECOND = [
    ("The lipogenic pathway (Pathway 1) is robustly validated in both cohorts",
     "The lipogenic pathway (Pathway 1) is supported by both cohorts"),
]


def patch(path, label):
    s = open(path, encoding="utf-8").read()
    done = []
    for old, new in PAIRS + SECOND:
        if new in s:
            continue
        n = s.count(old)
        if n == 1:
            s = s.replace(old, new)
            done.append(old[:34].replace("\n", " "))
    open(path, "w", encoding="utf-8", newline="").write(s)
    print("   %-28s %d edit(s)" % (label, len(done)))
    for d in done:
        print("        - %s..." % d)


print("manuscripts")
for p in MSS:
    patch(p, os.path.basename(p))

CHK = open(MSS[0], encoding="utf-8").read()
import re
print("\nremaining H11 sentences:")
for m in re.finditer(r"[^.]{0,110}H11[^.]{0,110}\.", re.sub(r"\s+", " ",
                                                           re.sub(r"<[^>]+>", " ", CHK))):
    print("  - " + m.group(0).strip()[:170])
