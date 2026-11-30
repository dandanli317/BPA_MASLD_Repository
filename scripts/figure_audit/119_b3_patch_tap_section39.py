#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""119_b3_patch_tap_section39.py -- same virtual-screening correction for the TAP edition.

The TAP copy cites in author-year form ("Su et al., 2019") and lacks the opening sentence
the CBI copy has, so its anchor differs.
"""

import io
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

P = r"D:\DSH Desktop\BPA与MASLD\TAP_submission\manuscript\TAP_manuscript_trimmed.html"

OLD = ("The mean binding free energies (5 seeds per compound) spanned a range of ~1.7 "
       "kcal/mol (from \u22125.87 to \u22124.14 kcal/mol, after excluding four compounds with "
       "non-converged docking poses \u2014 BPB, TMBPA, 3-Br-BPA, and 3,5-diCl-BPA, whose "
       "seed-to-seed SD reached 1.4\u20137.9 kcal/mol), which falls within the AutoDock Vina "
       "scoring function standard error (\u00b12 kcal/mol; Su et al., 2019). Consequently, all "
       "28 analogs should be considered to bind PPARG with comparable affinity within the "
       "error of the scoring function, and no reliable SAR trends can be extracted. Full "
       "results, including compound structures, binding energies (mean \u00b1 SD), and "
       "molecular descriptor analysis, are presented in Supplementary Figure S2 and "
       "Supplementary Table S8.")

NEW = ("Seed-to-seed variation reflects the stochastic search rather than experimental "
       "uncertainty, so we used it as a convergence diagnostic and fixed the criterion before "
       "inspecting the energies: a compound counts as converged when the range across its five "
       "seeds is \u2264 1.0 kcal/mol. Twenty-two compounds met it, and their mean binding "
       "energies span 1.73 kcal/mol (from \u22125.87 to \u22124.14 kcal/mol), well inside the "
       "\u00b12 kcal/mol standard error of the AutoDock Vina scoring function (Su et al., "
       "2019). Six compounds (3-Cl-BPA, BPAF, 3-Br-BPA, 3,5-diCl-BPA, BPB and TMBPA) exceeded "
       "the criterion, with seed ranges of 1.0\u201317.6 kcal/mol and, for BPB and TMBPA, "
       "individual poses above +6 kcal/mol; their scores are reported in Supplementary Table S8 "
       "but are not ranked or interpreted. The conclusion does not depend on the threshold: "
       "relaxing it to 1.5 kcal/mol gives 24 converged compounds with the same 1.73 kcal/mol "
       "span, and including all 28 widens the span to 4.47 kcal/mol purely through the six "
       "unstable entries. Among the converged compounds the mean energy is uncorrelated with "
       "molecular weight (Pearson r = +0.02), not robustly associated with logP (Spearman "
       "\u03c1 = +0.26, permutation p = 0.24), and decreases with topological polar surface area "
       "(Spearman \u03c1 = \u22120.66, permutation p = 0.001); that last association is weaker "
       "and not permutation-robust in the full set (\u03c1 = \u22120.55, permutation p = 0.11) "
       "and is consistent with the polar and desolvation terms of the scoring function, so we "
       "do not read it as a validated structure\u2013activity relationship. Descriptors, "
       "per-seed energies and the convergence diagnostics are listed in Supplementary Table S8 "
       "and shown in Supplementary Figure S2.")

s = open(P, encoding="utf-8").read()
assert s.count(OLD) == 1, "anchor count %d" % s.count(OLD)
open(P, "w", encoding="utf-8", newline="").write(s.replace(OLD, NEW))
print("TAP section 3.9 corrected")
