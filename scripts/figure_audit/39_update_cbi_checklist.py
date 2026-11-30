# -*- coding: utf-8 -*-
"""Refresh the stale lines in the CBI submission checklist."""
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

P = r'CBI_submission/SUBMISSION_CHECKLIST.md'
s = open(P, encoding='utf-8').read()

REPL = [
 ('| 参考文献 | **按引用顺序编号**（非 author-date） | \u2705 已转换 34 条 |',
  '| 参考文献 | **按引用顺序编号**（非 author-date） | \u2705 35 条，编号严格按首次引用顺序 1\u201335 |'),

 ('4. **参考文献**：author-date \u2192 **编号式 [n]**，按首次引用顺序排列（34 条）。',
  '4. **参考文献**：author-date \u2192 **编号式 [n]**，按首次引用顺序排列（35 条，2026-10-21 复核后重新编号）。'),

 ('3. **参考文献最终格式**：已改为编号式，但作者名目前是 "Surname Initials"（如 "Calafat AM"），CBI 格式为 "Initials. Surname"（如 "A.M. Calafat"）+ 期刊名缩写。建议用 EndNote/Zotero 的 *Chemico-Biological Interactions* 样式做最终格式化（34 条，工作量小）。',
  '3. **参考文献最终格式**：\u2705 已符合 CBI 要求 \u2014\u2014 编号式 [n]、按首次引用顺序排列、"Initials. Surname" 作者格式（如 "A.M. Calafat"）、期刊名缩写，35 条全部带 DOI。仍可选：用 EndNote/Zotero 的 *Chemico-Biological Interactions* 样式做一次机器格式化校验。'),

 ('- **补充材料编号顺序**：Supplementary Figure 首次引用顺序为 S1\u2192S3\u2192S2，Table 为 S6\u2192S1\u2192S4\u2192S7\u2192S2\u2192S3/S5，未按引用顺序重排（重排会打散 "Tables S3\u2013S5" 连续区间）。如需严格顺序编号请告知。',
  '- **补充材料编号顺序**：\u2705 已按数值顺序物理重排为 Table S1\u2192S8、Figure S1\u2192S3，且 `Data Availability` 已移到全文最末（此前夹在 Figure S2 与 S3 之间）。原 "Tables S3\u2013S5" 连续区间已改写为 "Tables S3, S6 and S8"。'),
]
for a, b in REPL:
    n = s.count(a)
    print('count=%d  %s' % (n, a[:60]))
    assert n == 1
    s = s.replace(a, b)

NOTE = """
---

## 四之四、2026-10-21 参考文献修复（本轮）

1. **参考文献编号改为严格按首次引用顺序**。此前首次引用序列是
   `1–8, 35, 10–24, 9, 25–31, 33`：rosiglitazone 的 Lehmann 1995 是第 9 个被引却编号 35，
   Useini 2024 结构文是第 25 个被引却编号 9。现已整体重编号，正文引用序列与文献表
   均验证为严格 1…35。
2. **[32]/[34] 原本列在文献表但正文从未引用**。CASF-2016（Su 2019）现于 ±2 kcal/mol
   打分误差处引用；gmx_MMPBSA（Valdés-Tresanco 2021）现于新增的 §2.4 MM-PBSA 方法段引用。
3. **新增 MM-PBSA 方法段**（§2.4）：gmx_MMPBSA 1.6.5、单轨迹、80 帧、298.15 K、
   igb = 5 + LCPO、PB 用 sander。此前结果段报告了无方法支撑的 MM-PBSA 数值。
4. **Supplementary Figure S3 已补引用**（§3.10 与 Discussion）。
5. **修正补充材料错误指针**：19/81 基因富集对照原写 "Tables S4 and S5"，但 S4 是对接
   虚拟筛选表；已改为 Table S5（81 基因对照）+ Figure 3A（19 基因富集）。
6. **拼写统一为美式**（characterisation / characterised / localised / behaviour /
   centred / stabilise / 6 × signalling）。
7. **四份 DOCX 全部由 HTML 源重新生成**（pandoc 3.12.1），因此编号、新增方法段与
   图指针均已同步。
"""

if '2026-10-21 参考文献修复（本轮）' not in s:
    s = s.rstrip() + '\n' + NOTE
open(P, 'w', encoding='utf-8', newline='').write(s)
print()
print('written.  "34 条" remaining:', s.count('34 条'))
