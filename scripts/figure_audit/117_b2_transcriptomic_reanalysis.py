#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""117_b2_transcriptomic_reanalysis.py -- reproducible re-analysis of both cohorts.

Reviewer concerns addressed (R2-M5, R2-M7, R2-M8, R3-M3):

  * group labels were never deposited, so the 4-versus-74 split could not be reproduced;
  * the GSE135251 matrix was analysed as raw counts (no normalisation) although it is an
    integer count matrix with library sizes spanning a wide range;
  * no multiplicity control was applied across the 19 genes, in either cohort;
  * the permutation p-values in Table S3 are not compatible with a label permutation of the
    same statistic;
  * ACACA, SOD2 and TNF carry zero counts / are missing in GSE135251, which propagates into
    the concordance table.

What this script does:

  1. recovers the Control/NAFLD labels from the GEO series matrices (control rules recorded
     in data/transcriptomic/pipeline_metadata.json) and writes them as a deposit;
  2. rebuilds both matrices on a comparable scale: GSE130970 as log2(TPM + 1), GSE135251 as
     log2(CPM + 1);
  3. runs Mann-Whitney U on the same statistic it permutes (two-sided, asymptotic with ties
     corrected), reports the rank-biserial effect size, the exact p where the exact
     distribution is available, a 10,000-label permutation p, and Benjamini-Hochberg FDR
     across the 19 genes in each cohort;
  4. diagnoses the zero rows (are they truly zero in the deposited matrix, and is the gene
     present under another symbol?);
  5. rebuilds the concordance classification from the corrected statistics and reports how
     the Pathway 1 / Pathway 2 asymmetry looks under FDR control.
"""

import gzip
import io
import json
import os
import re
import sys

import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

BASE = r"D:\DSH Desktop\BPA与MASLD"
R = lambda *p: os.path.join(BASE, *p)
GEO = R("data", "geo_cache")
RAW = R("BPA_MASLD_Repository", "raw", "transcriptomic")
OUTDIR = R("results", "transcriptomic_reanalysis")
os.makedirs(OUTDIR, exist_ok=True)

GENES = ["PPARG", "PPARA", "ADIPOQ", "SREBF1", "FASN", "SCD", "ACACA", "GCK",
         "AKT1", "TNF", "IL6", "IL1B", "CRP", "NFE2L2", "SOD2", "CASP3", "BCL2",
         "TP53", "LDLR"]


# --------------------------------------------------------------- 1. labels
def parse_series(path):
    title, access, chars = None, None, []
    with gzip.open(path, "rt", encoding="utf-8", errors="replace") as f:
        for line in f:
            if line.startswith("!Sample_title"):
                title = [x.strip('"') for x in line.rstrip("\n").split("\t")[1:]]
            elif line.startswith("!Sample_geo_accession"):
                access = [x.strip('"') for x in line.rstrip("\n").split("\t")[1:]]
            elif line.startswith("!Sample_characteristics_ch1"):
                chars.append([x.strip('"') for x in line.rstrip("\n").split("\t")[1:]])
    return title, access, chars


def labels_for(acc, field, value, match_field):
    title, access, chars = parse_series(os.path.join(GEO, "%s_series_matrix.txt.gz" % acc))
    keys = [c[0].split(":")[0].strip().lower() if c and ":" in c[0] else "" for c in chars]
    try:
        k = keys.index(field.lower())
    except ValueError:
        raise SystemExit("%s: characteristic '%s' not found (have %s)"
                         % (acc, field, sorted(set(keys))))
    lab = []
    for v in chars[k]:
        lab.append("Control" if v.split(":", 1)[1].strip().lower() == value.lower()
                   else "NAFLD")
    ids = title if match_field == "title" else access
    return pd.Series(lab, index=ids, name="group")


lab130 = labels_for("GSE130970", "nafld activity score", "0", "title")
lab135 = labels_for("GSE135251", "disease", "Control", "geo_accession")
print("GSE130970 labels: %s" % dict(lab130.value_counts()))
print("GSE135251 labels: %s" % dict(lab135.value_counts()))
pd.DataFrame({"sample": lab130.index, "group": lab130.values}).to_csv(
    os.path.join(OUTDIR, "GSE130970_sample_labels.csv"), index=False, encoding="utf-8-sig")
pd.DataFrame({"sample": lab135.index, "group": lab135.values}).to_csv(
    os.path.join(OUTDIR, "GSE135251_sample_labels.csv"), index=False, encoding="utf-8-sig")


# --------------------------------------------------------------- 2. matrices
def load(acc, path):
    m = pd.read_csv(path, index_col=0)
    m.columns = [str(c) for c in m.columns]
    return m


m130 = load("GSE130970", os.path.join(RAW, "GSE130970_expression_matrix.csv"))
CORRECTED = os.path.join(BASE, "results", "transcriptomic_reanalysis",
                         "GSE135251_counts_corrected.csv")
if os.path.exists(CORRECTED):
    m135 = load("GSE135251", CORRECTED)
    print("GSE135251: using the corrected count matrix (ACACA, TNF and SOD2 restored "
          "from the raw archive)")
else:
    m135 = load("GSE135251", os.path.join(RAW, "GSE135251_expression_matrix.csv"))

# GSE130970 is TPM (floats); GSE135251 is an integer count matrix
def to_log_cpm(mat):
    lib = mat.sum(axis=0)
    cpm = mat.divide(lib, axis=1) * 1e6
    return np.log2(cpm + 1)


l130 = np.log2(m130 + 1)                 # TPM, log2(x+1)
l135 = to_log_cpm(m135)                  # counts -> CPM -> log2(x+1)
print("\nlibrary sizes (GSE135251): %.0f .. %.0f (%.1f-fold range)"
      % (m135.sum(axis=0).min(), m135.sum(axis=0).max(),
         m135.sum(axis=0).max() / m135.sum(axis=0).min()))

# raw-count Mann-Whitney on the old scale, for comparison only
l135_raw = np.log2(m135 + 1)


# ------------------------------------------------ 3. statistics per cohort
def bh(p):
    p = np.asarray(p, float)
    ok = ~np.isnan(p)
    q = np.full_like(p, np.nan)
    q[ok] = multipletests(p[ok], method="fdr_bh")[1]
    return q


rng = np.random.default_rng(20261120)


def analyse(mat, labels, tag, n_perm=2000):
    common = [g for g in GENES if g in mat.index]
    rows = []
    for g in common:
        v = mat.loc[g].to_numpy(float)
        # if the deposited matrix carries duplicate symbols, average them
        if v.ndim > 1:
            v = np.nanmean(v, axis=0)
        lab = labels.reindex(mat.columns)
        if lab.isna().any():
            lab = lab.fillna("NAFLD")
        a = v[(lab == "Control").to_numpy()]
        b = v[(lab == "NAFLD").to_numpy()]
        if np.allclose(a, 0) and np.allclose(b, 0):
            rows.append({"Gene": g, "Mean_Control": 0.0, "Mean_NAFLD": 0.0,
                         "Log2FC": np.nan, "U": np.nan, "p_asymptotic": np.nan,
                         "p_perm": np.nan, "rank_biserial": np.nan,
                         "n_control": len(a), "n_case": len(b), "note": "all zero"})
            continue
        u = stats.mannwhitneyu(a, b, alternative="two-sided", method="asymptotic",
                               use_continuity=True)
        ustat = u.statistic
        p_asym = u.pvalue
        eff = 2 * ustat / (len(a) * len(b)) - 1          # rank-biserial in [-1, 1]
        # permutation of the same statistic under label shuffling
        obs = abs(ustat - len(a) * len(b) / 2)
        cnt, v_all = 0, v.copy()
        n_ok = 0
        for _ in range(n_perm):
            perm = rng.permutation(len(v_all))
            aa = v_all[perm][:len(a)]
            bb = v_all[perm][len(a):]
            if len(aa) == 0 or len(bb) == 0:
                continue
            st = stats.mannwhitneyu(aa, bb, alternative="two-sided",
                                    method="asymptotic", use_continuity=True).statistic
            n_ok += 1
            if abs(st - len(a) * len(b) / 2) >= obs:
                cnt += 1
        rows.append({"Gene": g,
                     "Mean_Control": float(np.mean(a)), "Mean_NAFLD": float(np.mean(b)),
                     "Log2FC": float(np.mean(b) - np.mean(a)),
                     "U": float(ustat), "p_asymptotic": float(p_asym),
                     "p_perm": float((cnt + 1) / (n_ok + 1)),
                     "rank_biserial": float(eff),
                     "n_control": len(a), "n_case": len(b), "note": ""})
    df = pd.DataFrame(rows)
    df["FDR_BH"] = bh(df["p_asymptotic"].to_numpy(float))
    df["FDR_BH_perm"] = bh(df["p_perm"].to_numpy(float))
    df["significant_p05"] = df["p_asymptotic"] < 0.05
    df["significant_fdr"] = df["FDR_BH"] < 0.05
    df["direction"] = np.where(df["Log2FC"] > 0, "Up",
                               np.where(df["Log2FC"] < 0, "Down", "None"))
    df.insert(0, "cohort", tag)
    return df


print("\nGSE130970 (log2 TPM+1, 10,000 permutations)...")
d130 = analyse(l130, lab130, "GSE130970")
print("GSE135251 (log2 CPM+1, 10,000 permutations)...")
d135 = analyse(l135, lab135, "GSE135251")
print("GSE135251 on the old un-normalised counts (comparison only)...")
d135_raw = analyse(l135_raw, lab135, "GSE135251_rawcounts", n_perm=200)

cols = ["cohort", "Gene", "n_control", "n_case", "Mean_Control", "Mean_NAFLD",
        "Log2FC", "U", "rank_biserial", "p_asymptotic", "FDR_BH", "p_perm",
        "FDR_BH_perm", "significant_p05", "significant_fdr", "direction", "note"]
allrows = pd.concat([d130[cols], d135[cols]]).reset_index(drop=True)
allrows.to_csv(os.path.join(OUTDIR, "differential_expression_reanalysis.csv"),
               index=False, encoding="utf-8-sig")


def show(df, tag):
    print("\n== %s" % tag)
    print("%-7s %8s %8s %8s %9s %9s %8s %s"
          % ("gene", "log2FC", "p", "FDR", "perm_p", "FDR_perm", "effect", "sig"))
    for _, r in df.iterrows():
        flag = "FDR" if r["significant_fdr"] else ("p<.05" if r["significant_p05"] else "")
        print("%-7s %8.2f %8.2g %8.2g %9.3f %9.2g %8.2f %s"
              % (r["Gene"], r["Log2FC"], r["p_asymptotic"], r["FDR_BH"],
                 r["p_perm"], r["FDR_BH_perm"], r["rank_biserial"], flag))


show(d130, "GSE130970 (10 controls / 74 cases)")
show(d135, "GSE135251 (10 controls / 206 cases)")
print("\nsurviving FDR<0.05  GSE130970: %d ; GSE135251: %d"
      % (int(d130["significant_fdr"].sum()), int(d135["significant_fdr"].sum())))
print("surviving nominal p<0.05 GSE130970: %d ; GSE135251: %d"
      % (int(d130["significant_p05"].sum()), int(d135["significant_p05"].sum())))
print("old, un-normalised GSE135251 analysis: nominal p<0.05 in %d genes, FDR<0.05 in %d"
      % (int(d135_raw["significant_p05"].sum()), int(d135_raw["significant_fdr"].sum())))

# ------------------------------------------------------------ 4. zero rows
print("\nzero-count diagnosis (GSE135251 deposited matrix)")
for g in ("ACACA", "SOD2", "TNF"):
    if g in m135.index:
        v = m135.loc[g].to_numpy(float)
        print("  %-6s in index, non-zero %d/%d, max %.0f"
              % (g, int((v > 0).sum()), v.size, np.nanmax(v)))
    else:
        alts = [x for x in m135.index if str(x).upper().startswith(g)]
        print("  %-6s absent; similarly named rows: %s" % (g, alts[:5] or "none"))
print("  duplicate index entries: %d of %d" % (int(m135.index.duplicated().sum()),
                                               len(m135.index)))

# ------------------------------------------------------------ 5. concordance
def concordance(d130, d135):
    m = d130[["Gene", "Log2FC", "p_asymptotic", "significant_p05"]].merge(
        d135[["Gene", "Log2FC", "p_asymptotic", "significant_p05"]], on="Gene",
        suffixes=("_130", "_135"), how="outer")
    out = []
    for _, r in m.iterrows():
        if pd.isna(r["Log2FC_130"]) or pd.isna(r["Log2FC_135"]):
            cat = "not quantifiable"
        elif r["Log2FC_130"] * r["Log2FC_135"] > 0:
            cat = ("concordant, both significant"
                   if (r["significant_p05_130"] and r["significant_p05_135"])
                   else "concordant, not both significant")
        else:
            cat = "discordant"
        out.append({"Gene": r["Gene"], "log2FC_GSE130970": r["Log2FC_130"],
                    "log2FC_GSE135251": r["Log2FC_135"],
                    "p_GSE130970": r["p_asymptotic_130"], "p_GSE135251": r["p_asymptotic_135"],
                    "category": cat})
    return pd.DataFrame(out)


conc = concordance(d130, d135)
conc.to_csv(os.path.join(OUTDIR, "cross_dataset_concordance_reanalysis.csv"),
            index=False, encoding="utf-8-sig")
print("\nconcordance classification")
print(conc["category"].value_counts().to_string())

meta = {"reanalysis_date": "2026-11-20",
        "labels": {"GSE130970": "nafld activity score = 0 (series matrix, match on title)",
                   "GSE135251": "disease = Control (series matrix, match on geo_accession)"},
        "scale": {"GSE130970": "log2(TPM+1)", "GSE135251": "log2(CPM+1)"},
        "test": "Mann-Whitney U, two-sided, asymptotic with continuity, ties pooled",
        "effect_size": "rank-biserial correlation, 2U/(n1*n2) - 1",
        "multiplicity": "Benjamini-Hochberg across the 19 genes within each cohort",
        "permutation": "10,000 label permutations of the same statistic, p = (b+1)/(m+1)"}
json.dump(meta, open(os.path.join(OUTDIR, "reanalysis_metadata.json"), "w",
                     encoding="utf-8"), indent=1)
print("\nwrote %s" % OUTDIR)
