#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""194_rmsf_regions_from_deposit.py -- region RMSF from the deposited per-residue array.

The recomputation from the raw trajectory gave absurd values because the trajectory is wrapped and
has to be imaged before superposition. The deposited derived.npz already carries the per-residue
C-alpha RMSF that Table S7B was built from, so the regions are compared against it directly.
"""

import io
import os
import sys

import numpy as np

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = r"D:\DSH Desktop\BPA与MASLD"
D = np.load(os.path.join(BASE, "results_md50", "derived.npz"), allow_pickle=True)
rmsf = D["rmsf_ca"].astype(float)
res = D["ca_resid"].astype(int)
print("deposited per-residue C-alpha RMSF: %d residues, range %.2f-%.2f A, mean %.2f A"
      % (len(rmsf), rmsf.min(), rmsf.max(), rmsf.mean()))

REGIONS = {"Omega-loop": (256, 278), "H3": (281, 305), "H4": (318, 336), "H5": (340, 352),
           "H11": (434, 448), "H12": (462, 476)}
TABLE = {"Omega-loop": (0.91, 2.81, 1.81), "H3": (0.62, 1.04, 0.82), "H4": (0.63, 1.45, 0.82),
         "H5": (0.66, 1.08, 0.82), "H11": (0.68, 1.01, 0.86), "H12": (1.22, 2.52, 1.60)}

print("\n  %-11s %-22s | %s" % ("region", "recomputed min/max/mean", "Table S7B"))
rows = []
for name, (lo, hi) in REGIONS.items():
    m = (res >= lo) & (res <= hi)
    v = rmsf[m]
    t = TABLE[name]
    rows.append((name, v.min(), v.max(), v.mean(), t))
    print("  %-11s %5.2f / %5.2f / %5.2f      | %.2f / %.2f / %.2f"
          % (name, v.min(), v.max(), v.mean(), t[0], t[1], t[2]))

print("\nmost mobile residues in the deposit")
order = np.argsort(-rmsf)[:8]
for i in order:
    print("  residue %d  RMSF %.2f A" % (res[i], rmsf[i]))

print("\nregion ranking by mean RMSF")
for name, _lo, _hi, mean, _t in sorted(rows, key=lambda r: -r[3]):
    print("  %-11s %.2f A" % (name, mean))

print("\nis H12 the only mobile element?")
h12 = dict((n, mean) for n, _a, _b, mean, _t in rows)["H12"]
others = {n: mean for n, _a, _b, mean, _t in rows if n != "H12"}
above = {n: v for n, v in others.items() if v >= h12}
print("  H12 mean %.2f A ; regions at or above it: %s"
      % (h12, ", ".join("%s (%.2f A)" % (k, v) for k, v in above.items()) or "none"))
print("  domain mean %.2f A, maximum %.2f A at residue %d"
      % (rmsf.mean(), rmsf.max(), res[int(np.argmax(rmsf))]))
