#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""107_remainder_aclass_fixes.py -- finish the four edits script 106 could not match.

The passages contain inline markup (``<em>U</em>``) or appear twice with different
surrounding sentences, so each needs its own exact anchor.  The TAP edition cites
its sources in author-year form.
"""

import io
import os
import re
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

BASE = r"D:\DSH Desktop\BPA与MASLD"
CBI = os.path.join(BASE, "CBI_submission", "manuscript", "CBI_manuscript.html")
TAP = os.path.join(BASE, "TAP_submission", "manuscript", "TAP_manuscript_trimmed.html")

# --- 1. section 2.6 sentence, which contains <em>U</em> ----------------------
OLD_26 = ("With only 4 observations in the control group, the minimum achievable "
          "two-sided exact p-value is 0.0286 (the test is underpowered to detect effects "
          "at more stringent thresholds), and the asymptotic normal approximation \u2014 "
          "which the Mann-Whitney <em>U</em> test relies on for large samples \u2014 may be "
          "unreliable when one group is this small.")
NEW_26 = ("With only 4 observations in the control group the exact null distribution is "
          "coarse (the smallest attainable two-sided p-value is 2/C(78,4) \u2248 1.4 \u00d7 "
          "10\u207b\u2076, which is not in itself the limiting factor), but the test is "
          "underpowered to detect modest effects, and the asymptotic normal approximation, "
          "which the Mann-Whitney <em>U</em> test relies on for large samples, may be "
          "unreliable when one group is this small.")

# --- 2. the two remaining 0.0286 sentences, each with its own anchor --------
OLD_DISC = ("constrains statistical power (minimum achievable two-sided exact p = 0.0286).")
NEW_DISC = ("constrains statistical power (four controls; the smallest attainable "
            "two-sided exact p is \u2248 1.4 \u00d7 10\u207b\u2076, so power rather than the "
            "attainable floor is the limitation).")
OLD_CAP = ("should be considered suggestive (minimum achievable two-sided exact p = 0.0286).")
NEW_CAP = ("should be considered suggestive (four controls; the smallest attainable "
           "two-sided exact p is \u2248 1.4 \u00d7 10\u207b\u2076, but power is limited by the "
           "group size).")

# --- 3. Conclusions still calls GSE135251 "well-balanced" -------------------
OLD_CONC = "was not supported by the larger, well-balanced GSE135251 cohort"
NEW_CONC = "was not supported by the larger GSE135251 cohort"

# --- 4. TAP edition cites Kim et al. (2019) in author-year form -------------
OLD_TAP_EPI = ("with meta-analyses reporting pooled odds ratios of 1.3\u20131.5 for the "
               "highest versus lowest BPA exposure categories (Kim et al., 2019).")
NEW_TAP_EPI = ("in the largest US biomonitoring-based analysis, higher urinary BPA was "
               "associated with prevalent NAFLD after adjustment for covariates "
               "(Kim et al., 2019).")


def apply(path, edits, label):
    s = open(path, encoding="utf-8").read()
    done, missing = 0, []
    for old, new in edits:
        if new in s:
            continue
        n = s.count(old)
        if n != 1:
            missing.append((n, old[:60]))
            continue
        s = s.replace(old, new)
        done += 1
    open(path, "w", encoding="utf-8", newline="").write(s)
    print("%-28s %d edit(s)%s" % (label, done,
                                  "" if not missing else "  UNMATCHED %r" % (missing,)))
    return not missing


ok = True
ok = apply(CBI, [(OLD_26, NEW_26), (OLD_DISC, NEW_DISC), (OLD_CAP, NEW_CAP),
                 (OLD_CONC, NEW_CONC)], "CBI") and ok
ok = apply(TAP, [(OLD_26, NEW_26), (OLD_DISC, NEW_DISC), (OLD_CAP, NEW_CAP),
                 (OLD_CONC, NEW_CONC), (OLD_TAP_EPI, NEW_TAP_EPI)], "TAP") and ok

print()
for p in (CBI, TAP):
    s = open(p, encoding="utf-8").read()
    print("%-28s 0.0286: %d | well-balanced: %d | p \u2248 1.0: %d | '100 ps NVT trajectory': %d"
          % (os.path.basename(p), s.count("0.0286"), s.count("well-balanced"),
             s.count("p \u2248 1.0"), s.count("100 ps NVT trajectory")))
print("\n%s" % ("done" if ok else "INCOMPLETE"))
