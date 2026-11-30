#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Unify gene name NRF2 -> NFE2L2 in enrichment input docs and manuscript tables."""
import os

BASE = r"D:\DSH Desktop\BPA与MASLD"

files = [
    os.path.join(BASE, "results", "enrichment", "ENRICHMENT_RUN_LOG.md"),
    os.path.join(BASE, "results", "enrichment", "clusterProfiler_R", "enrichment_analysis.R"),
    os.path.join(BASE, "results", "enrichment", "clusterProfiler_R", "enrichment_analysis_clusterProfiler.R"),
    os.path.join(BASE, "results", "enrichment", "clusterProfiler_R", "run_full.log"),
    os.path.join(BASE, "results", "enrichment", "clusterProfiler_R", "RUN_LOG.txt"),
    os.path.join(BASE, "manuscript", "tables", "Table1_Shared_Genes.csv"),
    os.path.join(BASE, "manuscript", "supplemental", "Table_S9_Transcriptomic_Validation_GSE130970.csv"),
    os.path.join(BASE, "manuscript", "supplemental", "Table_S8_Transcriptomic_Validation_GSE135251.csv"),
    os.path.join(BASE, "manuscript", "supplemental", "Table_S8_Merged_Transcriptomic_Validation_2datasets.csv"),
    os.path.join(BASE, "manuscript", "supplemental", "Table_S12_GSE130970_Fibrosis_Stratified.csv"),
    os.path.join(BASE, "manuscript", "supplemental", "Table_S11_GSE130970_NAS_Stratified.csv"),
]

for p in files:
    with open(p, encoding="utf-8") as f:
        s = f.read()
    n = s.count("NRF2")
    s2 = s.replace("NRF2", "NFE2L2")
    with open(p, "w", encoding="utf-8") as f:
        f.write(s2)
    print(f"  {os.path.relpath(p, BASE)}: {n} 处 NRF2 -> NFE2L2")

# 在 ENRICHMENT_RUN_LOG.md 顶部加一条统一说明
log = os.path.join(BASE, "results", "enrichment", "ENRICHMENT_RUN_LOG.md")
with open(log, encoding="utf-8") as f:
    s = f.read()
note = ("# BPA-MASLD 富集分析运行记录\n\n"
        "> **命名说明**：本文件基因列表已统一使用官方符号 **NFE2L2**（旧别名 NRF2）。"
        "富集输入早期使用别名 NRF2，Enrichr 自动映射到 NFE2L2，富集结果数值不受影响。\n\n")
if not s.startswith("# BPA-MASLD 富集分析运行记录"):
    s = note + s
else:
    s = s.replace("# BPA-MASLD 富集分析运行记录\n\n", note)
with open(log, "w", encoding="utf-8") as f:
    f.write(s)
print(f"  已在 ENRICHMENT_RUN_LOG.md 顶部添加命名统一说明")

print("\nDone.")
