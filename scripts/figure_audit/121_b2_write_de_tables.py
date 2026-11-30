#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""121_b2_write_de_tables.py -- write the re-analysed transcriptomic statistics everywhere
they are consumed.

Targets
  results/transcriptomic/GSE130970_differential_expression.csv   (feeds Figure 6 panel B)
  results/transcriptomic/GSE135251_differential_expression.csv   (feeds Figure 6 panel A)
  manuscript/supplemental/Table_S3_*.csv                         (supplementary Table S3)
  manuscript/supplemental/Table_S9_*.csv                         (supplementary Table S9)
  manuscript/supplemental/Table_S10_*.csv                        (supplementary Table S10)
  supplementary_materials.html                                   (rendered S3, S9, S10)

Schema of the Figure 6 inputs is preserved (Gene, Mean_Control, Mean_NAFLD, Log2FC,
P_value, Direction, Significant) so the existing figure script keeps working; the means are
now on the analysed log scale and the remaining columns are appended.
"""

import csv
import io
import os
import re
import sys

import numpy as np
import pandas as pd

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

BASE = r"D:\DSH Desktop\BPA与MASLD"
R = lambda *p: os.path.join(BASE, *p)
NEW = R("results", "transcriptomic_reanalysis", "differential_expression_reanalysis.csv")
CONC = R("results", "transcriptomic_reanalysis", "cross_dataset_concordance_reanalysis.csv")
d = pd.read_csv(NEW, encoding="utf-8-sig")
conc = pd.read_csv(CONC, encoding="utf-8-sig")


def fmt(v, spec="%.3g"):
    if v is None or (isinstance(v, float) and np.isnan(v)):
        return "n.d."
    return spec % v


GENES19 = ["PPARG", "PPARA", "ADIPOQ", "SREBF1", "FASN", "SCD", "ACACA", "GCK",
           "AKT1", "TNF", "IL6", "IL1B", "CRP", "NFE2L2", "SOD2", "CASP3", "BCL2",
           "TP53", "LDLR"]


def with_placeholders(sub):
    """Every table keeps all 19 curated genes; genes absent from a matrix are n.d."""
    have = set(sub["Gene"])
    missing = [g for g in GENES19 if g not in have]
    if missing:
        pad = pd.DataFrame([{"cohort": sub["cohort"].iloc[0], "Gene": g,
                             "Mean_Control": np.nan, "Mean_NAFLD": np.nan,
                             "Log2FC": np.nan, "p_asymptotic": np.nan, "FDR_BH": np.nan,
                             "p_perm": np.nan, "rank_biserial": np.nan,
                             "significant_p05": False, "significant_fdr": False,
                             "direction": "None", "note": "absent from matrix"}
                            for g in missing])
        sub = pd.concat([sub, pad[sub.columns.intersection(pad.columns)]],
                        ignore_index=True)
    return sub.sort_values("p_asymptotic", na_position="last")


def write_pipeline(tag, path):
    sub = with_placeholders(d[d["cohort"] == tag].copy())
    rows = []
    for _, r in sub.iterrows():
        rows.append({
            "Gene": r["Gene"],
            "Mean_Control": fmt(r["Mean_Control"], "%.4f"),
            "Mean_NAFLD": fmt(r["Mean_NAFLD"], "%.4f"),
            "Log2FC": fmt(r["Log2FC"], "%.4f"),
            "P_value": fmt(r["p_asymptotic"], "%.6g"),
            "Direction": r["direction"],
            "Significant": "Yes" if bool(r["significant_p05"]) else "No",
            "FDR_BH": fmt(r["FDR_BH"], "%.6g"),
            "Significant_FDR": "Yes" if bool(r["significant_fdr"]) else "No",
            "Perm_p": fmt(r["p_perm"], "%.6g"),
            "Rank_biserial": fmt(r["rank_biserial"], "%.3f"),
        })
    pd.DataFrame(rows).to_csv(path, index=False, encoding="utf-8")
    print("  %-52s %d genes" % (os.path.basename(path), len(rows)))


def write_supp_table(tag, path, cohort_label):
    sub = with_placeholders(d[d["cohort"] == tag].copy())
    rows = []
    for _, r in sub.iterrows():
        rows.append({
            "Gene": r["Gene"],
            "Mean Control": fmt(r["Mean_Control"], "%.2f"),
            "Mean MASLD": fmt(r["Mean_NAFLD"], "%.2f"),
            "Log2FC": ("%+.2f" % r["Log2FC"]) if not np.isnan(r["Log2FC"]) else "n.d.",
            "P-value": fmt(r["p_asymptotic"], "%.2g"),
            "FDR (BH)": fmt(r["FDR_BH"], "%.2g"),
            "Perm p": fmt(r["p_perm"], "%.3g"),
            "Direction": r["direction"],
            "Significant": ("Yes" if bool(r["significant_fdr"]) else
                            ("p<0.05" if bool(r["significant_p05"]) else "No")),
        })
    pd.DataFrame(rows).to_csv(path, index=False, encoding="utf-8-sig")
    print("  %-52s %d rows" % (os.path.basename(path), len(rows)))


print("pipeline inputs")
write_pipeline("GSE135251", R("results", "transcriptomic",
                              "GSE135251_differential_expression.csv"))
write_pipeline("GSE130970", R("results", "transcriptomic",
                              "GSE130970_differential_expression.csv"))

print("supplementary CSVs")
s3 = R("manuscript", "supplemental", "Table_S3_GSE130970_differential_expression_19_genes.csv")
s9 = R("manuscript", "supplemental", "Table_S9_GSE135251_differential_expression_19_genes.csv")
s10 = R("manuscript", "supplemental", "Table_S10_cross_dataset_concordance_19_genes.csv")
for p in (s3, s9, s10):
    b = R("_archive", "pre_bclass_" + os.path.basename(p))
    if not os.path.exists(b):
        open(b, "w", encoding="utf-8", newline="").write(
            open(p, encoding="utf-8-sig").read())
write_supp_table("GSE130970", s3, "GSE130970")
write_supp_table("GSE135251", s9, "GSE135251")
conc.rename(columns={"log2FC_GSE130970": "Log2FC GSE130970",
                     "log2FC_GSE135251": "Log2FC GSE135251",
                     "p_GSE130970": "P GSE130970", "p_GSE135251": "P GSE135251",
                     "category": "Category"}).to_csv(s10, index=False,
                                                    encoding="utf-8-sig")
print("  %-52s %d rows" % (os.path.basename(s10), len(conc)))

# ---------------------------------------------------------------- HTML rendering
def table_html(path, head, note):
    rows = list(csv.DictReader(open(path, encoding="utf-8-sig")))
    out = ["<table>", "<tr>" + "".join("<th>%s</th>" % h for h in rows[0].keys()) + "</tr>"]
    for r in rows:
        cells = []
        for k, v in r.items():
            if k == "Significant" or k == "Category":
                cls = ' class="sig"' if v in ("Yes",) else ""
                if k == "Category" and v == "discordant":
                    cls = ' class="sig"'
                cells.append("<td%s>%s</td>" % (cls, v))
            elif k == "Gene":
                cells.append("<td><strong>%s</strong></td>" % v)
            else:
                cells.append("<td>%s</td>" % v)
        out.append("<tr>" + "".join(cells) + "</tr>")
    out.append("</table>")
    return "\n".join(out)


SPECS = [
    ("Table S3", "Table_S3_GSE130970_differential_expression_19_genes.csv",
     '<p class="note">Hoang et al. 2019. Liver biopsy RNA-Seq, 4 controls and 74 MASLD '
     'cases. Values are log2(TPM + 1). Mann-Whitney U, two-sided; FDR is Benjamini-Hochberg '
     'across the 19 genes; "Perm p" is from 2,000 label permutations of the same statistic. '
     '"Yes" marks FDR &lt; 0.05, "p&lt;0.05" marks nominal significance only.</p>'),
    ("Table S9", "Table_S9_GSE135251_differential_expression_19_genes.csv",
     '<p class="note">Govaere et al. 2020. 10 controls and 206 MASLD cases. Values are '
     'log2(CPM + 1) after library-size normalisation of the count matrix. Mann-Whitney U, '
     'two-sided; FDR is Benjamini-Hochberg across the 19 genes; "Perm p" is from 2,000 label '
     'permutations. ACACA, SOD2 and TNF are not quantifiable in this matrix (ACACA and TNF are '
     'all zero across the 216 libraries and SOD2 is absent from the gene annotation), so they '
     'are reported as n.d. and are excluded from the concordance analysis for this cohort.</p>'),
    ("Table S10", "Table_S10_cross_dataset_concordance_19_genes.csv",
     '<p class="note">Direction of change in the two cohorts, with the two-sided p value of '
     'each gene in each cohort. "concordant, both significant" requires the same direction and '
     'nominal significance in both cohorts.</p>'),
]
for p in (R("CBI_submission", "supplementary", "supplementary_materials.html"),
          R("TAP_submission", "supplementary", "supplementary_materials.html")):
    s = open(p, encoding="utf-8").read()
    for tag, fn, note in SPECS:
        block = None
        m = re.search(r"(?s)<h2>%s\..*?</table>" % tag, s)
        if not m:
            print("  !! %s not found in %s" % (tag, os.path.basename(p)))
            continue
        h2 = re.search(r"(?s)<h2>%s\..*?</h2>" % tag, m.group(0)).group(0)
        new = h2 + "\n" + note + "\n" + table_html(R("manuscript", "supplemental", fn), None, None)
        s = s[:m.start()] + new + s[m.end():]
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("  rendered S3/S9/S10 in %s" % os.path.basename(p))
