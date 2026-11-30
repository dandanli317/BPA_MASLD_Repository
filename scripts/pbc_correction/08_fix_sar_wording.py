#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fix SAR 'ΔΔG < 1 kcal/mol' wording and disclose failed docking poses."""
import os

BASE = r"D:\DSH Desktop\BPA与MASLD"

def patch(path, pairs):
    with open(path, encoding="utf-8") as f:
        s = f.read()
    for old, new in pairs:
        if old not in s:
            print(f"  [WARN] not found in {os.path.basename(path)}: {old[:70]!r}")
        s = s.replace(old, new)
    with open(path, "w", encoding="utf-8") as f:
        f.write(s)
    print(f"Updated: {path}")

# 1. 手稿 HTML
man = os.path.join(BASE, "TAP_submission", "manuscript", "TAP_manuscript_trimmed.html")
patch(man, [
    # Abstract
    ("no reliable SAR (ΔΔG < 1 kcal/mol, within Vina error; Supplementary Figure S3)",
     "no reliable SAR (binding energies spanned ~1.7 kcal/mol, within Vina error; Supplementary Figure S3)"),
    # Section 3.9
    ("The mean binding free energies spanned a narrow range (ΔΔG < 1 kcal/mol) that falls entirely within the AutoDock Vina scoring function standard error (±2 kcal/mol; Su et al., 2019).",
     "The mean binding free energies (5 seeds per compound) spanned a range of ~1.7 kcal/mol (from −5.87 to −4.14 kcal/mol, after excluding four compounds with non-converged docking poses — BPB, TMBPA, 3-Br-BPA, and 3,5-diCl-BPA, whose seed-to-seed SD reached 1.4–7.9 kcal/mol), which falls within the AutoDock Vina scoring function standard error (±2 kcal/mol; Su et al., 2019)."),
])

# 2. CBI 补充 Figure S3 图注
cbi = os.path.join(BASE, "CBI_submission", "supplementary", "supplementary_materials.html")
patch(cbi, [
    ("All 28 analogs bind PPARG with comparable affinity within the scoring function error range (ΔΔG < 1 kcal/mol).",
     "All 28 analogs bind PPARG with comparable affinity within the scoring function error range (mean span ~1.7 kcal/mol, excluding four compounds — BPB, TMBPA, 3-Br-BPA, 3,5-diCl-BPA — with non-converged poses)."),
])

# 3. sar_analysis.py 打印说明
sar = os.path.join(BASE, "results", "virtual_screening", "sar_analysis.py")
patch(sar, [
    ('print(f"Note: All 28 analogs bind PPARG with comparable affinity (ΔΔG < 1 kcal/mol)")',
     'print(f"Note: 24 of 28 analogs bind PPARG with comparable affinity (mean span ~1.7 kcal/mol)")'),
    ('print(f"This falls entirely within the AutoDock Vina scoring function error (±2 kcal/mol)")',
     'print(f"Four compounds (BPB, TMBPA, 3-Br-BPA, 3,5-diCl-BPA) had non-converged poses (SD 1.4-7.9 kcal/mol)")\nprint(f"This falls within the AutoDock Vina scoring function error (±2 kcal/mol)")'),
])

# 4. 投稿信模板
cov = os.path.join(BASE, "TAP_submission", "Cover_Letter_template.docx.md")
patch(cov, [
    ("no reliable SAR (ΔΔG < 1 kcal/mol, within Vina scoring error ±2 kcal/mol)",
     "no reliable SAR (binding energies spanned ~1.7 kcal/mol, within Vina scoring error ±2 kcal/mol)"),
])

print("\nDone.")
