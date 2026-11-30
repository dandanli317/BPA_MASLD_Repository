#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""115_b3_virtual_screening_sensitivity.py -- replace the data-dependent exclusion in 3.9.

Current text excludes four compounds (BPB, TMBPA, 3-Br-BPA, 3,5-diCl-BPA) because their
seed-to-seed SD is large, and then reports a 1.7 kcal/mol span for the remaining 24.  The
exclusion was chosen after seeing that it produces a narrow span, which is the problem a
reviewer raised.

This script:
  1. declares the stability criterion before looking at the span
     (range across the five seeds <= 1.0 kcal/mol);
  2. reports the span for all 28 compounds and for the stable subset;
  3. reports the descriptor correlations for both sets, with Spearman as well as Pearson,
     plus permutation p-values so the null of no association can be judged;
  4. writes a per-compound table with both the mean and a leave-one-seed-out range.
"""

import io
import itertools
import json
import os
import sys

import numpy as np
import pandas as pd
from scipy import stats

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

BASE = r"D:\DSH Desktop\BPA与MASLD"
SRC = os.path.join(BASE, "results", "virtual_screening", "vina_results_full.csv")
OUT = os.path.join(BASE, "results", "virtual_screening")
SEEDS = ["Seed42", "Seed123", "Seed456", "Seed789", "Seed1011"]
STABLE_RANGE = 1.0          # declared before inspecting the span

df = pd.read_csv(SRC, encoding="utf-8-sig")
seeds = df[SEEDS].to_numpy(float)
df["seed_range"] = seeds.max(axis=1) - seeds.min(axis=1)
df["stable"] = df["seed_range"] <= STABLE_RANGE
df["mean_all"] = seeds.mean(axis=1)
df["sd_all"] = seeds.std(axis=1, ddof=1)
# leave-one-seed-out sensitivity: how much does the mean move if any single seed is dropped
loo = []
for i in range(len(df)):
    row = []
    for k in range(len(SEEDS)):
        keep = [j for j in range(len(SEEDS)) if j != k]
        row.append(seeds[i, keep].mean())
    loo.append((max(row) - min(row)))
df["loo_mean_shift"] = loo

print("compounds: %d ; stable (seed range <= %.1f kcal/mol): %d ; unstable: %d\n"
      % (len(df), STABLE_RANGE, int(df["stable"].sum()), int((~df["stable"]).sum())))
print("%-18s %8s %8s %8s %8s %s" % ("compound", "mean", "SD", "min", "max", "stable"))
for _, r in df.iterrows():
    print("%-18s %8.2f %8.2f %8.2f %8.2f %s"
          % (r["Compound"], r["mean_all"], r["sd_all"], r["Min"], r["Max"],
             "" if r["stable"] else "<-- unstable"))

a_all = df["mean_all"]
a_st = df.loc[df["stable"], "mean_all"]
print("\nspan, all 28          : %.2f kcal/mol (%.2f to %.2f)"
      % (a_all.max() - a_all.min(), a_all.min(), a_all.max()))
print("span, %2d stable       : %.2f kcal/mol (%.2f to %.2f)"
      % (len(a_st), a_st.max() - a_st.min(), a_st.min(), a_st.max()))
print("largest single-compound leave-one-seed-out mean shift: %.2f kcal/mol"
      % df["loo_mean_shift"].max())

rng = np.random.default_rng(7)


def corr_block(sub, label):
    out = {}
    mw, logp, tpsa = sub["MW"].to_numpy(float), sub["logP"].to_numpy(float), \
        sub["TPSA"].to_numpy(float)
    e = sub["mean_all"].to_numpy(float)
    for name, x in (("MW", mw), ("logP", logp), ("TPSA", tpsa)):
        r_p, p_p = stats.pearsonr(x, e)
        r_s, p_s = stats.spearmanr(x, e)
        cnt, n = 0, 0
        for _ in range(10000):
            perm = rng.permutation(e)
            n += 1
            if abs(stats.pearsonr(x, perm)[0]) >= abs(r_p):
                cnt += 1
        out[name] = {"pearson_r": round(float(r_p), 3), "pearson_p": float("%.3g" % p_p),
                     "spearman_rho": round(float(r_s), 3),
                     "spearman_p": float("%.3g" % p_s),
                     "perm_p": round(cnt / n, 3)}
        print("%-22s %-5s r=%+.3f (p=%.2g) rho=%+.3f (p=%.2g) perm_p=%.3f"
              % (label, name, r_p, p_p, r_s, p_s, cnt / n))
    return out


print("\ndescriptor association with the mean docking energy")
c_all = corr_block(df, "all 28")
print()
c_st = corr_block(df[df["stable"]], "%d stable" % int(df["stable"].sum()))

# rank agreement between the full set and the stable subset
merged = df.sort_values("mean_all", ascending=True).reset_index()
sub = merged[merged["stable"]].reset_index(drop=True)
rho, p = stats.spearmanr(sub["mean_all"], df.set_index("Compound").loc[
    sub["Compound"], "mean_all"].to_numpy(float))
print("\nrank agreement, full versus stable subset: rho = %.3f" % rho)

res = {"criterion": "range across five seeds <= %.1f kcal/mol" % STABLE_RANGE,
       "n_all": int(len(df)), "n_stable": int(df["stable"].sum()),
       "span_all": round(float(a_all.max() - a_all.min()), 2),
       "span_stable": round(float(a_st.max() - a_st.min()), 2),
       "unstable": df.loc[~df["stable"], "Compound"].tolist(),
       "correlations_all": c_all, "correlations_stable": c_st}
json.dump(res, open(os.path.join(OUT, "vs_sensitivity.json"), "w", encoding="utf-8"),
          indent=1)
df.to_csv(os.path.join(OUT, "vs_sensitivity_per_compound.csv"), index=False,
          encoding="utf-8-sig")
print("\nwrote results/virtual_screening/vs_sensitivity.{json,csv}")
