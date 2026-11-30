#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""125_patch_figureS2_criterion.py -- make Figure S2 use the declared convergence criterion.

Changes to scripts/figure_audit/13_fix_figureS3_virtual_screening.py:

  * the convergence flag becomes "range across the five seeds <= 1.0 kcal/mol", the criterion
    the manuscript now states, instead of "SD <= 1.0";
  * the counts in the panel titles are computed from the data rather than hard-coded;
  * panel C reports both descriptor associations that section 3.9 quotes (molecular weight
    and topological polar surface area), with the statistics computed in the script.
"""

import io
import os
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

P = r"D:\DSH Desktop\BPA与MASLD\CBI_submission\scripts\figure_audit\13_fix_figureS3_virtual_screening.py"
s = open(P, encoding="utf-8").read()

# 1. criterion constant
s = s.replace(
    "SD_CUT = 1.0          # compounds with seed-to-seed SD above this are non-converged",
    "RANGE_CUT = 1.0       # a compound is converged when its five seeds span <= 1.0 kcal/mol")

# 2. the flag itself
s = s.replace(
    "        r['sd'] = float(r['SD'])\n        r['conv'] = r['sd'] <= SD_CUT",
    "        r['sd'] = float(r['SD'])\n"
    "        seeds = [float(r[k]) for k in ('Seed42', 'Seed123', 'Seed456',\n"
    "                                       'Seed789', 'Seed1011')]\n"
    "        r['range'] = max(seeds) - min(seeds)\n"
    "        r['conv'] = r['range'] <= RANGE_CUT")

# 3. dynamic counts in the panel titles and legend
s = s.replace(
    "'converged set (n = 24) spans %.2f kcal/mol; four non-converged compounds '\n"
    "                 'hatched' % conv_span,",
    "'converged set (n = %d) spans %.2f kcal/mol; %d non-converged compounds '\n"
    "                 'hatched' % (len(conv), conv_span, len(bad)),")
s = s.replace("label='non-converged (SD > 1)')", "label='non-converged (seed range > 1)')")

# 4. panel C gains the TPSA statistics the text quotes
s = s.replace(
    "    r_pear = float(np.corrcoef(mw, en)[0, 1])",
    "    r_pear = float(np.corrcoef(mw, en)[0, 1])\n"
    "    tpsa = np.array([float(r['TPSA']) for r in conv])\n"
    "    from scipy import stats as _st\n"
    "    rho_t, p_t = _st.spearmanr(tpsa, en)\n"
    "    print('TPSA vs energy (converged): rho=%.3f p=%.4f' % (rho_t, p_t))")
s = s.replace(
    "'C. Descriptor analysis: MW vs binding energy\\n'\n"
    "                 '(converged compounds, Pearson r = %+.2f)' % r_pear,",
    "'C. Descriptor analysis: MW vs binding energy\\n'\n"
    "                 '(Pearson r = %+.2f; TPSA Spearman rho = %+.2f, p = %.3f)'\n"
    "                 % (r_pear, rho_t, p_t),")

open(P, "w", encoding="utf-8", newline="").write(s)

for probe in ("RANGE_CUT", "r['range']", "rho_t", "len(conv), conv_span"):
    print("  %-18s %s" % (probe, "present" if probe in s else "MISSING"))
