#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""111_sync_zh_remainder.py -- finish the five Chinese anchors that script 110 missed.

The Chinese copy paraphrases some passages, so the anchors differ from the English.
"""

import io
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

P = r"D:\DSH Desktop\BPA与MASLD\CBI_submission\manuscript\CBI_manuscript_zh.md"

EDITS = [
    # A1
    ("流行病学研究反复证实，尿 BPA 浓度与 MASLD 风险呈正相关，"
     "荟萃分析报告最高暴露类别相对最低暴露类别的合并比值比为 1.3–1.5 [5]。",
     "流行病学研究反复报告尿 BPA 浓度与 MASLD 风险呈正相关；"
     "在美国规模最大的生物监测分析中，较高的尿 BPA 在校正协变量后与现患 NAFLD 相关 [5]。"),
    # A3 section 3.1
    ("超几何检验表明该重叠不具有统计学显著性（p ≈ 1.0；考虑到 BPA 相关基因集高达 "
     "11,663 个基因，81 个基因的重叠明显低于随机期望的约 54 个）。",
     "超几何检验给出 81 个基因重叠的上尾 p = 4.3 × 10⁻¹⁰（零期望约 54 个基因）；"
     "由于 BPA 相关基因集覆盖 11,663 个基因（约占蛋白编码基因组的 58%），"
     "该值反映的是参照基因集的规模而非 BPA–MASLD 关系的特异性，"
     "因此本文不把该重叠视为已验证的富集。"),
    # A3 discussion
    ("如超几何检验所示（p ≈ 1.0），CTD 中的 BPA 与 MASLD 基因集以广泛表达的基因为主",
     "如超几何检验所示（上尾 p 为 4.3 × 10⁻¹⁰，对应约 54 个基因的期望，"
     "该值由 11,663 个基因的 BPA 基因集驱动），CTD 中的 BPA 与 MASLD 基因集以广泛表达的基因为主"),
    # A5 ranks
    ("PPAR 信号（第 24 位对第 19 位）与 TNF 信号（第 14 位对第 16 位）",
     "PPAR 信号（第 23 位对第 19 位）与 TNF 信号（第 13 位对第 16 位）"),
    # A11 conclusions
    ("未获得规模更大、组间均衡的 GSE135251 队列支持",
     "未获得规模更大的 GSE135251 队列支持"),
]

s = open(P, encoding="utf-8").read()
done, missing = 0, []
for old, new in EDITS:
    if new in s:
        continue
    n = s.count(old)
    if n != 1:
        missing.append((n, old[:40]))
        continue
    s = s.replace(old, new)
    done += 1
open(P, "w", encoding="utf-8", newline="").write(s)
print("zh remainder: %d applied" % done)
for n, frag in missing:
    print("   UNMATCHED (%d): %s" % (n, frag))
print("remaining: p ≈ 1.0 = %d | 0.0286 = %d | 第 24 位 = %d"
      % (s.count("p ≈ 1.0"), s.count("0.0286"), s.count("第 24 位")))
sys.exit(0 if not missing else 1)
