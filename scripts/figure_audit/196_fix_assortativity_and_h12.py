#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""196_fix_assortativity_and_h12.py -- the two recomputed claims, now corrected in the text.

A. assortativity (195_assortativity_two_sided.py, reproducing the deposit exactly)
       observed  r = -0.1804
       null      r = -0.2127 +/- 0.0207, 10,000 iterations of 500 switches
       P(null <= observed) = 0.9546   <- the number the manuscript reports as "p = 0.954"
       z = +1.56, two-sided p = 0.094
   The conclusion (not significantly different from the null) survives; the p value and the
   direction do not.

B. which part of the domain moves (194_rmsf_regions_from_deposit.py, reproducing Table S7B)
       Omega-loop  mean 1.81 A (max 2.81)   <- the most mobile region
       H12         mean 1.60 A (max 2.52)
       H4          mean 0.82 A (max 1.45)
       H11 0.86, H3 0.82, H5 0.82
       global maximum 4.14 A at residue 243
   "the only mobile element is H12" is therefore wrong on two counts (the Omega-loop is above it,
   and one helix reaches 1.45 A).
"""

import io
import os
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = r"D:\DSH Desktop\BPA与MASLD"
MAN = [os.path.join(BASE, "CBI_submission", "manuscript", "CBI_manuscript.html"),
       os.path.join(BASE, "TAP_submission", "manuscript", "TAP_manuscript_trimmed.html")]
SUP = [os.path.join(BASE, "CBI_submission", "supplementary", "supplementary_materials.html"),
       os.path.join(BASE, "TAP_submission", "supplementary", "supplementary_materials.html")]

MAN_PAIRS = [
    # A. assortativity
    ("(observed = \u22120.180; random mean = \u22120.213 \u00b1 0.021, p = 0.954)",
     "(observed = \u22120.180; random mean = \u22120.213 \u00b1 0.021; z = +1.56; two-sided "
     "p = 0.094)"),
    # B. which part moves
    ("The ligand-binding helices were uniformly rigid: H3 (281\u2013305) 0.82 \u00c5, H5 "
     "(340\u2013352) 0.82 \u00c5 and H11 (434\u2013448) 0.86 \u00c5, with appreciable motion "
     "confined to H12 (462\u2013476; 1.60 \u00c5)",
     "The helices that line the pocket moved little: H3 (281\u2013305) 0.82 \u00c5, H5 "
     "(340\u2013352) 0.82 \u00c5, H11 (434\u2013448) 0.86 \u00c5 and H4 (318\u2013336) 0.82 \u00c5 "
     "on average, the last reaching 1.45 \u00c5 at its most mobile residue; the largest excursions "
     "were in the \u03a9-loop (256\u2013278; mean 1.81 \u00c5, up to 2.81 \u00c5) and in H12 "
     "(462\u2013476; 1.60 \u00c5)"),
]

SUP_PAIRS = [
    ("Every binding-pocket helix stays below 1.1 \u00c5 RMSF over the whole 50 ns run; the only "
     "mobile element of the domain is H12.",
     "The binding-pocket helices stay at or below 1.45 \u00c5 mean RMSF; mobility is concentrated "
     "in the \u03a9-loop (mean 1.81 \u00c5, up to 2.81 \u00c5) and in H12 (1.60 \u00c5), and the "
     "global maximum is 4.14 \u00c5 at residue 243."),
]

for path in MAN:
    s = open(path, encoding="utf-8").read()
    label = os.path.basename(path)
    n_done = 0
    for old, new in MAN_PAIRS:
        if new in s:
            print("   %-30s already applied" % "")
            continue
        n = s.count(old)
        if n == 1:
            s = s.replace(old, new)
            n_done += 1
        else:
            print("   %-30s item found %d time(s): %s" % ("", n, old[:56]))
    open(path, "w", encoding="utf-8", newline="").write(s)
    print("%-34s %d replacement(s)" % (label, n_done))

for path in SUP:
    s = open(path, encoding="utf-8").read()
    label = os.path.basename(os.path.dirname(os.path.dirname(path))) + "/supplement"
    n_done = 0
    for old, new in SUP_PAIRS:
        if new in s:
            continue
        n = s.count(old)
        if n:
            s = s.replace(old, new)
            n_done += n
    open(path, "w", encoding="utf-8", newline="").write(s)
    print("%-34s %d replacement(s)" % (label, n_done))

print("\nchecks")
blob = " ".join(open(p, encoding="utf-8").read() for p in MAN + SUP)
import re
flat = re.sub(r"\s+", " ", blob)
for probe in ("p = 0.954", "two-sided p = 0.094", "z = +1.56",
              "confined to H12", "\u03a9-loop (256\u2013278; mean 1.81",
              "the only mobile element of the domain is H12"):
    print("  %-46s %d" % (probe, flat.count(probe)))
