#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""97_sync_table_files_after_renumbering.py -- rename/regenerate the table files.

The supplementary renumbering (script 95) moved three tables and added two, so
the on-disk table files must follow:

    manuscript/supplemental/
        Table_S4_KEGG_19gene_full_170.csv              NEW  (170 rows)
        Table_S8_virtual_screening_28_analogs.csv      was Table_S4_*
        Table_S6_GO_BP_19gene_significant_675.csv      NEW  (675 rows)
        Table_S9_GSE135251_differential_expression_19_genes.csv   was Table_S6_*
        Table_S10_cross_dataset_concordance_19_genes.csv          was Table_S8_*

It then updates the two scripts that hard-code those names (43 for TAP_09, 92 for
the upload package) and the verification expectations in 35.
"""

import csv
import io
import os
import shutil
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))))


def R(*p):
    return os.path.join(BASE, *p)


SRC = R("manuscript", "supplemental")

print("1. generate the two new table CSVs")
kegg = sorted(csv.DictReader(open(R("results", "enrichment", "kegg_results.csv"),
                                 encoding="utf-8-sig")),
              key=lambda r: float(r["p_adjusted"]))
out = os.path.join(SRC, "Table_S4_KEGG_19gene_full_170.csv")
with open(out, "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["Rank", "KEGG pathway", "KEGG ID", "Overlap", "Term size",
                "p value", "p.adjust", "Significant", "Genes"])
    for i, r in enumerate(kegg, 1):
        w.writerow([i, r["Name"], r["ID"], r["Overlap"], r["Gene_Set_Size"],
                    r["p_value"], r["p_adjusted"],
                    "Yes" if float(r["p_adjusted"]) < 0.05 else "No", r["Genes"]])
print("   %-52s %d rows" % (os.path.basename(out), len(kegg)))

go = [r for r in csv.DictReader(open(R("results", "enrichment", "go_bp_results.csv"),
                                     encoding="utf-8-sig"))
      if float(r["p_adjusted"]) < 0.05]
go.sort(key=lambda r: float(r["p_adjusted"]))
out6 = os.path.join(SRC, "Table_S6_GO_BP_19gene_significant_675.csv")
with open(out6, "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["Rank", "GO biological process", "GO ID", "Overlap", "Term size",
                "p value", "p.adjust", "Genes"])
    for i, r in enumerate(go, 1):
        w.writerow([i, r["Name"], r["ID"], r["Overlap"], r["Gene_Set_Size"],
                    r["p_value"], r["p_adjusted"], r["Genes"]])
print("   %-52s %d rows" % (os.path.basename(out6), len(go)))

print("2. rename the displaced table CSVs")
RENAMES = [
    ("Table_S4_virtual_screening_28_analogs.csv",
     "Table_S8_virtual_screening_28_analogs.csv"),
    ("Table_S6_GSE135251_differential_expression_19_genes.csv",
     "Table_S9_GSE135251_differential_expression_19_genes.csv"),
    ("Table_S8_cross_dataset_concordance_19_genes.csv",
     "Table_S10_cross_dataset_concordance_19_genes.csv"),
]
for old, new in RENAMES:
    a, b = os.path.join(SRC, old), os.path.join(SRC, new)
    if os.path.isfile(b):
        print("   already renamed: %s" % new)
        continue
    if not os.path.isfile(a):
        print("   WARN missing %s" % old)
        continue
    os.rename(a, b)
    print("   %s -> %s" % (old, new))

print("3. update the scripts that hard-code the table list")


def patch(rel, old, new, label=""):
    p = R(*rel.split("/"))
    s = open(p, encoding="utf-8").read()
    if new in s and old not in s:
        print("   already  %s" % (label or rel))
        return True
    if s.count(old) != 1:
        print("   WARN %d match(es) in %s" % (s.count(old), label or rel))
        return False
    open(p, "w", encoding="utf-8", newline="").write(s.replace(old, new))
    print("   patched  %s" % (label or rel))
    return True


# --- script 43: TAP_09 contents
ok = True
ok = patch("CBI_submission/scripts/figure_audit/43_rebuild_tap09_supplemental.py",
           '    ("Table_S4_virtual_screening_28_analogs.csv", "Table S4"),\n'
           '    ("Table_S5_KEGG_81gene_control_top15.csv", "Table S5"),\n'
           '    ("Table_S6_GSE135251_differential_expression_19_genes.csv", "Table S6"),\n'
           '    ("Table_S7A_MD_structural_stability.csv", "Table S7A"),\n'
           '    ("Table_S7B_MD_RMSF_by_pocket_region.csv", "Table S7B"),\n'
           '    ("Table_S7C_contact_occupancy_50ns.csv", "Table S7C"),\n'
           '    ("Table_S8_cross_dataset_concordance_19_genes.csv", "Table S8"),',
           '    ("Table_S4_KEGG_19gene_full_170.csv", "Table S4"),\n'
           '    ("Table_S5_KEGG_81gene_control_top15.csv", "Table S5"),\n'
           '    ("Table_S6_GO_BP_19gene_significant_675.csv", "Table S6"),\n'
           '    ("Table_S7A_MD_structural_stability.csv", "Table S7A"),\n'
           '    ("Table_S7B_MD_RMSF_by_pocket_region.csv", "Table S7B"),\n'
           '    ("Table_S7C_contact_occupancy_50ns.csv", "Table S7C"),\n'
           '    ("Table_S8_virtual_screening_28_analogs.csv", "Table S8"),\n'
           '    ("Table_S9_GSE135251_differential_expression_19_genes.csv", "Table S9"),\n'
           '    ("Table_S10_cross_dataset_concordance_19_genes.csv", "Table S10"),',
           "43 (TAP_09 table list)") and ok

# --- script 92: upload package table list
ok = patch("CBI_submission/scripts/figure_audit/92_package_supplementary_tables.py",
           '    ("Table_S4", "Table_S4_virtual_screening_28_analogs.csv"),\n'
           '    ("Table_S5", "Table_S5_KEGG_81gene_control_top15.csv"),\n'
           '    ("Table_S6", "Table_S6_GSE135251_differential_expression_19_genes.csv"),',
           '    ("Table_S4", "Table_S4_KEGG_19gene_full_170.csv"),\n'
           '    ("Table_S5", "Table_S5_KEGG_81gene_control_top15.csv"),\n'
           '    ("Table_S6", "Table_S6_GO_BP_19gene_significant_675.csv"),',
           "92 (upload package, S4/S6)") and ok
ok = patch("CBI_submission/scripts/figure_audit/92_package_supplementary_tables.py",
           '    ("Table_S8", "Table_S8_cross_dataset_concordance_19_genes.csv"),\n]',
           '    ("Table_S8", "Table_S8_virtual_screening_28_analogs.csv"),\n'
           '    ("Table_S9", "Table_S9_GSE135251_differential_expression_19_genes.csv"),\n'
           '    ("Table_S10", "Table_S10_cross_dataset_concordance_19_genes.csv"),\n]',
           "92 (upload package, S8-S10)") and ok

# --- script 35: verification expectations
ok = patch("CBI_submission/scripts/figure_audit/35_verify_final_state.py",
           'check("TAP_09 holds 26 files", len(t9) == 26, len(t9))',
           'check("TAP_09 holds 29 files", len(t9) == 29, len(t9))',
           "35 (TAP_09 file count)") and ok
ok = patch("CBI_submission/scripts/figure_audit/35_verify_final_state.py",
           '                   ("Table_S4_virtual_screening_28_analogs.csv", 28),\n'
           '                   ("Table_S5_KEGG_81gene_control_top15.csv", 15),\n'
           '                   ("Table_S6_GSE135251_differential_expression_19_genes.csv", 19),\n'
           '                   ("Table_S7A_MD_structural_stability.csv", 14),\n'
           '                   ("Table_S7B_MD_RMSF_by_pocket_region.csv", 6),\n'
           '                   ("Table_S8_cross_dataset_concordance_19_genes.csv", 19)):',
           '                   ("Table_S4_KEGG_19gene_full_170.csv", 170),\n'
           '                   ("Table_S5_KEGG_81gene_control_top15.csv", 15),\n'
           '                   ("Table_S6_GO_BP_19gene_significant_675.csv", 675),\n'
           '                   ("Table_S7A_MD_structural_stability.csv", 14),\n'
           '                   ("Table_S7B_MD_RMSF_by_pocket_region.csv", 6),\n'
           '                   ("Table_S8_virtual_screening_28_analogs.csv", 28),\n'
           '                   ("Table_S9_GSE135251_differential_expression_19_genes.csv", 19),\n'
           '                   ("Table_S10_cross_dataset_concordance_19_genes.csv", 19)):',
           "35 (TAP_09 table rows)") and ok

print("\n4. table files now in manuscript/supplemental")
for n in sorted(os.listdir(SRC)):
    if n.startswith("Table_S") and n.endswith(".csv"):
        rows = len(list(csv.reader(open(os.path.join(SRC, n), encoding="utf-8-sig")))) - 1
        print("   %-58s %4d rows" % (n, rows))

print("\n%s" % ("done" if ok else "INCOMPLETE"))
