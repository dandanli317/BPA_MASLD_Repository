# KEGG 富集：81 基因对照 vs 19 基因 curated 集

运行日期：2026-10-15
库：`KEGG_2021_Human`（Enrichr，经 gseapy 1.3.1）
输入：`CBI_submission/data/ctd/shared_genes_full_81.txt`（81 个）与
`results/ctd/shared_genes.txt`（19 个，与存档运行完全相同的清单）

> 两套在同一会话、同一库版本下运行，因此两者的比较内部一致。

## 显著通路数（p.adjust < 0.05）

| 基因集 | 输入 | 返回条目 | 显著条目 |
|---|---|---|---|
| 19 基因 curated | 19 | 170 | **112** |
| 81 基因 control | 81 | 235 | **139** |

**结论：81 基因组返回的显著通路更多，不是更少。**
（与手稿原表述 "fewer (18 vs. 111)" 方向相反——原数字应废弃。）

## 与手稿原说法逐条核对

| 手稿原表述 | 实测结果 | 判定 |
|---|---|---|
| 81 基因组显著通路"更少（18 vs 111）" | **139 vs 112，更多** | ❌ 方向错误 |
| 首位为外源物代谢（Metabolism of xenobiotics by cytochrome P450, p = 1.5e-4） | 首位是 **Pathways in cancer**（21/531, p.adj=4.0e-13）；外源物代谢仅 **第 8 位**，p.adj=**2.25e-8** | ❌ 排序与量级均错 |
| 还涉及 chemical carcinogenesis、glutathione metabolism | chemical carcinogenesis 第 4 位 ✓；glutathione metabolism 仅第 49 位（p.adj=4.0e-4），很弱 | ⚠️ 部分成立 |
| MASLD 相关通路（NAFLD/AMPK/PPAR/TNF）在 81 基因组中"缺失或显著变弱" | **NAFLD 在两套中都排第 2**（19: 9/155, p.adj=5.9e-13；81: 13/155, p.adj=6.1e-12）。AMPK 3→20 位（6.3e-10 → 6.6e-6），PPAR 24→19，TNF 14→16 | ❌ NAFLD 部分错误，AMPK 部分成立 |
| "curation 对分离 MASLD 信号是必需的" | NAFLD 与 lipid/atherosclerosis 在两套中都居前 3，故这两个通路的富集来自 CTD 交集本身，不依赖 curation | ❌ 过度断言 |

## 实际成立、可用于改写的事实

1. 81 基因组显著通路更多（139 vs 112），符合"输入更大更泛"的预期；两套 top-10 仅 **4 条重合**。
2. 81 基因组的高位由**宽泛通路**占据（Pathways in cancer，531 基因中命中 21 个）以及**curation 已剔除的外源物代谢/化学致癌条目**。
   外源物代谢通路命中的 8 个基因：`ADH4, GSTM1, ADH1B, GSTP1, CYP1A2, GSTA1, GSTT1, CYP2E1`
   —— 与手稿点名的 I/II 相代谢酶**完全吻合**，机制解释成立。
3. 假说所依赖的信号模块在 curated 集中**更锐利**：AMPK 第 3 位（p.adj=6.3e-10）→ 81 基因组第 20 位（p.adj=6.6e-6），差约 4 个数量级；
   PPAR、TNF 两套排序相近。
4. **NAFLD 与 lipid/atherosclerosis 的富集是 CTD 交集本身的属性**，curation 并未"创造"该信号。

## 复现性说明（重要）

存档的 19 基因结果（`kegg_results*.csv`，111 条显著）与本次复跑（112 条）差异来自
**Enrichr KEGG 库的基因符号映射更新**：`LDLR` 现在被正确映射，使其额外命中
"Lipid and atherosclerosis"（10/215 → 11/215）与 "Fluid shear stress and atherosclerosis"。
手稿引用的 7 个原始 p 值中，**6 个精确复现**（NAFLD 6.89e-15、AMPK 1.11e-11、
AGE-RAGE 3.45e-10、Insulin resistance 4.58e-8、TNF 5.50e-8、PPAR 6.42e-7），
仅 Lipid & atherosclerosis 由 1.42e-15 变为 1.20e-17（overlap 10/215 → 11/215）。
手稿与已提交的 Table S4 保持一致（均为存档值），故正文数值无需改动；
此处仅记录库漂移以供溯源。

## 输出文件

| 文件 | 内容 |
|---|---|
| `kegg_81gene_full.csv` | 81 基因集 KEGG 全部 235 条结果 |
| `kegg_81gene_significant.csv` | 81 基因集显著条目（139） |
| `kegg_19gene_recheck.csv` | 19 基因集复跑全部 170 条结果 |
| `RUN_LOG.md` | 本文件 |

复跑脚本：`CBI_submission/scripts/figure_audit/15_run_81gene_control.py`
对比脚本：`CBI_submission/scripts/figure_audit/16_compare_81_vs_19.py`
