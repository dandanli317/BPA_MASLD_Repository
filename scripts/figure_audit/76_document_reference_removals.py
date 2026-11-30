# -*- coding: utf-8 -*-
"""Append Appendix D (reference count 36 -> 34) to CHANGELOG_manuscript.md."""

import io
import os
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                    "..", "..", ".."))
P = os.path.join(BASE, "CHANGELOG_manuscript.md")

ADD = """

## 附录 D：参考文献 36 → 34 的两条删除（2026-11-11 复核）

工作区保留了三个历史快照，按 DOI 逐条比对即可精确复原本轮参考文献数量的变化：

| 快照 | 条数 |
|---|---|
| `_archive/pre_mmpbsa_removal/CBI_manuscript.html` | **36** |
| `_archive/pre_refix_backup/CBI_manuscript.html` | 35 |
| `_archive/pre_50ns_rewrite/CBI_manuscript.html` | 35 |
| `CBI_submission/manuscript/CBI_manuscript.html`（现稿） | **34** |

从 36 条减到 34 条的过程中**只删除 2 条、没有新增**，而且这两条都是因为“文献所支撑的方法学陈述本身不成立”才被删除：

| 删除的文献 | 当时被引用的位置 | 删除原因 |
|---|---|---|
| Tian C, Kasavajhala K, Belfon KAA, et al. **ff19SB**: amino-acid-specific protein backbone parameters trained against quantum mechanical calculations. *J Chem Theory Comput.* 2020;16(1):528–552. doi:10.1021/acs.jctc.9b00591 | §2.4 复合物制备：“the receptor described by ff19SB [23]” | 交付的 50 ns 轨迹实际使用 **AMBER99SB-ILDN**（现稿第 [20] 条，Lindorff-Larsen 2010），并非 ff19SB。保留该引用等于给出错误的力场声明，故随该句一并删除 |
| Valdés-Tresanco MS, Valdés-Tresanco ME, Valiente PA, Moreno E. **gmx_MMPBSA**: a new tool to perform end-state free energy calculations with GROMACS. *J Chem Theory Comput.* 2021;17(10):6281–6291. doi:10.1021/acs.jctc.1c00645 | §2.4“MM-PBSA binding free energy calculations … estimated with gmx_MMPBSA (version 1.6.5) [29]” | MM-PBSA 方法与结果整节删除：送入 gmx_MMPBSA 的“干”轨迹在全部 101 帧中 BPA 距蛋白 62–68 Å，得 ΔG_GB = 0.00 / ΔG_PB = −0.09 kcal/mol，无物理意义；既然文中不再报告任何 MM-PBSA 计算，该工具引用也不应保留 |

在同一次“MD 描述改为以交付数据为准”的修订中，更早一步还删除了 **OpenMM 7**（Eastman et al. 2017）与 **ff14SB**（Maier et al. 2015）两条，并新增 **GROMACS**（Abraham et al. 2015，现第 [19] 条）与 **AMBER99SB-ILDN**（Lindorff-Larsen et al. 2010，现第 [20] 条）；这一步前后都是 35 条，净条数不变。

**现状校验**（脚本 `74_reference_count_history.py`、`75_verify_dropped_references.py`）：

- 现稿 34 条，CBI 与 TAP 两版 DOI 集合完全一致；
- 正文引用编号覆盖 1–34，无空号、无悬空编号；
- 正文中 `ff19SB` / `ff14SB` / `OpenMM` / `MM-PBSA` / `gmx_MMPBSA` / `MM/GBSA` / `−6.79` 出现次数均为 0；
- 仅 `MM-GBSA` 出现 3 次，均属 Discussion 中引用文献 [32] 已发表的 −20 至 −31 kcal/mol 作为背景，并明确声明本研究未做自由能计算。
"""

s = open(P, encoding="utf-8").read()
if "附录 D：参考文献 36 → 34" in s:
    print("Appendix D already present")
else:
    open(P, "w", encoding="utf-8", newline="\n").write(s.rstrip("\n") + ADD)
    print("Appended Appendix D; file is now %d characters"
          % len(open(P, encoding="utf-8").read()))
