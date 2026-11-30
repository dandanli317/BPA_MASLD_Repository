#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Propagate the supplementary renumbering into the accompanying documents."""
import io
import os

BASE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                    "..", "..", ".."))

JOBS = {
    "CBI_submission/data/README.md": [
        ("`p_adjusted` 列与 Supplementary Table S2/S3。",
         "`p_adjusted` 列与 Supplementary Table S4/S6。"),
    ],
    "results/enrichment/control_81/RUN_LOG.md": [
        ("手稿与已提交的 Table S2 保持一致（均为存档值），故正文数值无需改动；",
         "手稿与已提交的 Table S4 保持一致（均为存档值），故正文数值无需改动；"),
    ],
    "CBI_submission/data/enrichment/control_81/RUN_LOG.md": [
        ("手稿与已提交的 Table S2 保持一致（均为存档值），故正文数值无需改动；",
         "手稿与已提交的 Table S4 保持一致（均为存档值），故正文数值无需改动；"),
    ],
    "TAP_submission/supplementary/control_81/RUN_LOG.md": [
        ("手稿与已提交的 Table S2 保持一致（均为存档值），故正文数值无需改动；",
         "手稿与已提交的 Table S4 保持一致（均为存档值），故正文数值无需改动；"),
    ],
    "CBI_submission/SUBMISSION_CHECKLIST.md": [
        ("├── GSE130970_NAS_stratified.csv   # Figure S2 源数据（可逐格核对）",
         "├── GSE130970_NAS_stratified.csv   # Figure S3 源数据（可逐格核对）"),
        ("Table S1–S7、Figure S1–S3 均已被正文引用。",
         "Table S1–S8、Figure S1–S3 均已被正文引用（并按首次引用顺序编号，见第 10 项）。"),
        ("**Figure S3 重建**", "**Figure S2 重建**"),
        ("并新增 **Supplementary Table S8** 呈现 81 基因对照前 15 条；正文引用改为 \"Tables S2 and S8\"。",
         "并新增 **Supplementary Table S5** 呈现 81 基因对照前 15 条；正文引用改为 \"Tables S4 and S5\"。"),
    ],
    "TAP_submission/SUBMISSION_CHECKLIST.md": [
        ("| 12 | **Figure S2 — GSE130970 Stratified** | `figures/Figure_S2_GSE130970_Stratified.tiff` |",
         "| 12 | **Figure S2 — Virtual Screening** | `figures/Figure_S2_Virtual_Screening.tiff` |"),
        ("| 13 | **Figure S3 — Virtual Screening** | `figures/Figure_S3_Virtual_Screening.tiff` |",
         "| 13 | **Figure S3 — GSE130970 Stratified** | `figures/Figure_S3_GSE130970_Stratified.tiff` |"),
        ("""- [x] Table S1: Literature support for 11 curated genes
- [x] Table S2: Virtual screening results (28 BPA analogs)
- [x] Table S3: GSE135251 differential expression (19 genes)
- [x] Table S4: GSE130970 differential expression (19 genes, with \u2020 markers)
- [x] Table S5: Cross-dataset concordance
- [x] Figure S1: Study workflow
- [x] Figure S2: GSE130970 NAS-stratified analysis
- [x] Figure S3: Virtual screening results""",
         """Numbered in order of first citation in the manuscript.

- [x] Table S1: Complete screening record of the 81-gene CTD intersection
- [x] Table S2: Literature support for 11 curated genes
- [x] Table S3: GSE130970 differential expression (19 genes, with \u2020 markers)
- [x] Table S4: Virtual screening results (28 BPA analogs)
- [x] Table S5: KEGG enrichment of the full 81-gene set (control analysis)
- [x] Table S6: GSE135251 differential expression (19 genes)
- [x] Table S7: MD simulation results (BPA-PPARG LBD complex)
- [x] Table S8: Cross-dataset concordance
- [x] Figure S1: Study workflow
- [x] Figure S2: Virtual screening results
- [x] Figure S3: GSE130970 NAS-stratified analysis"""),
    ],
    "_AUDIT_REPORT.md": [
        ("**补充材料编号说明（供作者判断，未改动）**：补充材料的编号未按引用顺序重排。原因：Supplementary Tables S3\u2013S5 是转录组三张关联表，正文以\"S3\u2013S5\"区间形式引用；若按首次引用顺序重排（S6\u2192S1、S1\u2192S2、S4\u2192S3、S7\u2192S4、S2\u2192S5、S3\u2192S6、S5\u2192S7），这个连续区间会被打散成\"Table S3、S6、S7\"，反而更难读。Supplementary Figure S1\u2192S3\u2192S2 的顺序亦未调整。如需严格按引用顺序编号，可另行执行。",
         "**补充材料编号（已按首次引用顺序重排）**：Supplementary 编号原不按引用顺序（Figure S1\u2192S3\u2192S2；Table S6\u2192S1\u2192S4\u2192S2\u2192S8\u2192S3\u2192S7\u2192S5）。已据正文首次引用顺序重排为：\n\n- **Table**：S6\u2192S1、S1\u2192S2、S4\u2192S3、S2\u2192S4、S8\u2192S5、S3\u2192S6、S7\u2192S7、S5\u2192S8\n- **Figure**：S3\u2192S2、S2\u2192S3（S1 不变）\n\n补充材料文档内的章节顺序同步重排为 S1\u2192S8 / S1\u2192S3，图片文件亦相应改名（`Figure_S2_Virtual_Screening`、`Figure_S3_GSE130970_Stratified`）。副作用：原先的\"Supplementary Tables S3\u2013S5\"（转录组三张关联表）已不连续，正文改为列表式引用\"Supplementary Tables S3, S6 and S8\"。另修正一处错指：Figure 3 图注原称 81 基因富集结果在 Table S6（实为基因筛选记录），现正确指向 81 基因 KEGG 对照表（新 S5）。"),
    ],
}

total = 0
for rel, pairs in JOBS.items():
    path = os.path.join(BASE, rel.replace("/", os.sep))
    if not os.path.exists(path):
        print("SKIP (missing): %s" % rel)
        continue
    s = io.open(path, encoding="utf-8").read()
    n_here = 0
    for old, new in pairs:
        c = s.count(old)
        if c == 0:
            print("  NOT FOUND in %s: %r" % (rel, old[:70]))
            continue
        s = s.replace(old, new)
        n_here += c
    io.open(path, "w", encoding="utf-8", newline="").write(s)
    total += n_here
    print("%-58s %d replacement(s)" % (rel, n_here))
print("\ntotal:", total)
