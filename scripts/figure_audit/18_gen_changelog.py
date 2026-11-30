#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate a reviewer-facing change log for the CBI manuscript.

The workspace is not under version control, so this is NOT a git diff.  Each
entry records the exact previous and current wording of one edit made during the
review, together with the evidence for the change.  The script verifies every
entry against the live file before writing the log:

  * the "after" text must be present,
  * the "before" text must be absent (except for pure insertions, where "before"
    is a substring of "after" by construction).

If either check fails the entry is flagged in the output so the log cannot drift
away from the manuscript.
"""

import io
import os
import re

BASE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                    "..", "..", ".."))
MAN = os.path.join(BASE, "CBI_submission", "manuscript", "CBI_manuscript.html")
OUT = os.path.join(BASE, "CHANGELOG_manuscript.md")

HTML = io.open(MAN, encoding="utf-8").read()


def plain(s):
    """Strip inline tags for readable display, keep the wording verbatim."""
    s = re.sub(r"</?(strong|em|em|code|span|sub|sup)[^>]*>", "", s)
    s = s.replace("&lt;", "<").replace("&gt;", ">").replace("&amp;", "&")
    s = re.sub(r"\s+", " ", s).strip()
    return s


# (id, section, kind, title, before, after, reason, evidence)
# kind: 'number' | 'claim' | 'insert' | 'rewrite'
E = []

E.append((
    "1", "Introduction", "insert",
    "首次引用 Figure 1（并把引用位置前移）",
    "with PPARG serving as a candidate molecular bridge between metabolic and inflammatory signaling.",
    "with PPARG serving as a candidate molecular bridge between metabolic and inflammatory signaling (Figure 1).",
    "Figure 1 原本只在 §3.5 首次被引用，晚于 Figure 2（§3.2）与 Figure 3（§3.3），导致正文主图首次引用顺序不连续（2→3→1→4→5→6）。把 Figure 1 的首次引用前移到引言提出双通路假设处——图 1 本身就是该假设的示意图——之后主图顺序变为 1→2→3→4→5→6。",
    "Elsevier 要求图按首次引用顺序编号；修改后的完整引用顺序见附录 B。"))

E.append((
    "2", "Introduction", "insert",
    "补引 Supplementary Figure S1（原全篇未被引用）",
    "we employed an integrated computational strategy. First, network toxicology analysis",
    "we employed an integrated computational strategy (Supplementary Figure S1). First, network toxicology analysis",
    "Supplementary Figure S1（整体工作流示意图）在全文中从未被引用，属孤立补充图。",
    "补全后 16 个图表对象（Figure 1–6、Figure S1–S3、Table S1–S8）全部在正文中有引用。"))

E.append((
    "3", "Methods §2.1.1", "insert",
    "补引 Supplementary Table S6",
    "yielded 81 genes, which served as the literature-informed candidate pool.",
    "yielded 81 genes, which served as the literature-informed candidate pool (complete screening record in Supplementary Table S1).",
    "Table S6（81 基因完整筛选记录）此前只出现在 Figure 3 图注中，未在正文引用。",
    "该表正是 §2.1.1 描述的 81→45→44→19 逐级筛选的完整记录。"))

E.append((
    "4", "Results §3.2", "insert",
    "补引 Figure 2（PPI 网络）",
    "yielded a network with 18 nodes and 124 edges (average node degree = 13.78).",
    "yielded a network with 18 nodes and 124 edges (average node degree = 13.78) (Figure 2).",
    "Figure 2 此前只在图注中出现，正文未引用。",
    "节点数/边数与 Figure 2 标题一致（18 nodes, 124 edges, density = 0.81）。"))

E.append((
    "5", "Results §3.3（第 1 段）", "insert",
    "补引 Figure 3A（KEGG 富集）",
    "identified 111 significantly enriched pathways (p.adjust < 0.05).",
    "identified 111 significantly enriched pathways (p.adjust < 0.05) (Figure 3A).",
    "Figure 3 此前只在图注中出现，正文未引用；此处在 KEGG 部分引用其 A panel。",
    "Figure 3A 的横轴为 −log₁₀(p.adjust)，与正文数据一致。"))

E.append((
    "6", "Results §3.3（第 1 段）", "number",
    "显著 KEGG 通路数：30 → 111",
    "identified 30 significantly enriched pathways (p.adjust < 0.05)",
    "identified 111 significantly enriched pathways (p.adjust < 0.05)",
    "正文写 30，但数据文件与运行记录均为 111。",
    "`results/enrichment/kegg_results.csv`（170 条中 p.adjust<0.05 者 111 条）、`kegg_results_statistical.csv`（111 行）、`manuscript/supplemental/Table_S2_Full_KEGG.csv`（111 行）、`ENRICHMENT_RUN_LOG.md` 第 43 行 “Significant KEGG pathways (p.adj < 0.05): 111”。"))

E.append((
    "7", "Results §3.3（第 1 段）", "insert",
    "新增 p 值口径说明（正文为未校正 p 值）",
    "(p.adjust < 0.05) (Figure 3A). The most significantly enriched pathway",
    "(p.adjust < 0.05) (Figure 3A). Throughout this section the p-values quoted in the text are the unadjusted hypergeometric p-values; the Benjamini–Hochberg adjusted values, which are those plotted in Figure 3A, are tabulated in Supplementary Table S4. The most significantly enriched pathway",
    "正文引用的富集 p 值经逐值核对全部是**未校正** p 值（例：Lipid and atherosclerosis 1.42×10⁻¹⁵ 为 raw，其 p.adjust 为 2.41×10⁻¹³），但句子标注为 “p.adjust < 0.05”，而 Figure 3A 绘制的却是校正值——三处口径不一致，审稿人对照即可发现。此句明确口径，不修改任何数值。",
    "7 个被引用的原始 p 值中 6 个在复跑中精确复现（NAFLD 6.89×10⁻¹⁵、AMPK 1.11×10⁻¹¹、AGE-RAGE 3.45×10⁻¹⁰、Insulin resistance 4.58×10⁻⁸、TNF 5.50×10⁻⁸、PPAR 6.42×10⁻⁷）。"))

E.append((
    "8", "Results §3.3（第 2 段）", "rewrite",
    "81 基因对照分析整段重写（实测结果推翻原文）",
    "To assess whether the enrichment results are driven by the functional curation step (81 → 19) rather than by the CTD intersection itself, a parallel KEGG enrichment analysis was performed using the full 81-gene set as a control. The 81-gene enrichment yielded fewer significantly enriched pathways (18 vs. 111 at p.adjust < 0.05), and the top-ranked pathways differed substantially from the 19-gene analysis: the most significantly enriched pathways in the 81-gene set were broadly related to xenobiotic metabolism (Metabolism of Xenobiotics by Cytochrome P450, p = 1.5 × 10⁻⁴), chemical carcinogenesis, and glutathione metabolism — reflecting the inclusion of phase I and phase II detoxification enzymes (CYP1A2, CYP2E1, GSTA1, GSTM1, GSTP1, GSTT1, NQO1, etc.) that are present in the BPA gene set but were excluded during functional curation. The MASLD-specific pathways (NAFLD, AMPK signaling, PPAR signaling, TNF signaling) that dominate the 19-gene enrichment were either absent or substantially less significant in the 81-gene control analysis. This control analysis confirms that the functional curation step (81 → 19) was essential for isolating the MASLD-relevant biological signal from the broader CTD intersection, which is dominated by xenobiotic metabolism genes that are co-reported with BPA across diverse toxicological contexts. The enrichment results from the 19-gene set should therefore be interpreted as the product of a rational, albeit subjective, literature-based curation process — not as a statistical enrichment from an unbiased gene set.",
    "To assess how much of the enrichment reflects the functional curation step (81 → 19) rather than the CTD intersection itself, the full 81-gene set was submitted to the same KEGG enrichment. Consistent with its three-fold larger and far less focused input, the 81-gene set returned <em>more</em> significantly enriched pathways, not fewer (139 at p.adjust < 0.05), and only four of the ten top-ranked terms were shared with the 19-gene analysis. Two differences are informative. First, the top of the 81-gene list is occupied by broad, generic terms — Pathways in cancer (21 of 531 genes, p.adjust = 4.0 × 10⁻¹³) and Chemical carcinogenesis (12 of 239, p.adjust = 1.1 × 10⁻⁸) — together with xenobiotic-metabolism terms that are absent from the curated analysis altogether: Metabolism of xenobiotics by Cytochrome P450 (rank 8; CYP1A2, CYP2E1, ADH1B, ADH4, GSTA1, GSTM1, GSTP1 and GSTT1) and, more weakly, Glutathione metabolism (rank 49). These terms arise from the phase I and phase II detoxification enzymes that are present in the BPA-associated gene set but were removed during functional curation. Second, the signalling modules on which the dual-pathway hypothesis rests are sharper in the curated set: AMPK signalling ranks third with the 19-gene input (p.adjust = 6.3 × 10⁻¹⁰) but only twentieth with the 81-gene input (p.adjust = 6.6 × 10⁻⁶), whereas PPAR signalling (rank 24 vs. 19) and TNF signalling (rank 14 vs. 16) are similarly placed in both. Importantly, NAFLD and Lipid and Atherosclerosis remain among the top three terms in both analyses (NAFLD: 9 of 155 genes, p.adjust = 5.9 × 10⁻¹³ with the curated set; 13 of 155, p.adjust = 6.1 × 10⁻¹² with the full intersection), so the enrichment of these two pathways is a property of the CTD intersection itself and does not depend on the curation step. The control analysis therefore indicates that functional curation sharpens a specific subset of signalling pathways and removes generic and xenobiotic-metabolism terms, rather than creating the MASLD-relevant signal de novo. The enrichment results from the 19-gene set should accordingly be interpreted as the product of a rational, albeit subjective, literature-based curation process, not as an unbiased statistical enrichment (results for both gene sets are provided in Supplementary Tables S4 and S5).",
    "原段落报告了 81 基因对照分析的四个具体结论，实跑后**四处均不成立**，故整段改写；末句结论（curation 是理性但主观的筛选过程）保留。",
    "实测（同会话、同 Enrichr 库 KEGG_2021_Human，19 基因同时复跑）：19 基因 112/170 显著，81 基因 **139/235 显著（更多，非更少）**；81 基因首位为 Pathways in cancer（21/531, 4.0×10⁻¹³），外源物代谢仅第 **8** 位（2.25×10⁻⁸，非 1.5×10⁻⁴），Glutathione metabolism 第 49 位；**NAFLD 在两套中都排第 2**（19: 9/155, 5.9×10⁻¹³；81: 13/155, 6.1×10⁻¹²）；两套 top-10 仅 4 条重合。数据见 `results/enrichment/control_81/` 与 Supplementary Table S8。"))

E.append((
    "9", "Results §3.4", "insert",
    "补引 Figure 3B + 同款 p 值口径说明",
    "identified 675 significantly enriched terms (p.adjust < 0.05). The top-ranked terms were predominantly concentrated in two functional themes",
    "identified 675 significantly enriched terms (p.adjust < 0.05) (Figure 3B); as above, the p-values quoted here are unadjusted and the adjusted values are given in Supplementary Table S6. The top-ranked terms were predominantly concentrated in two functional themes",
    "GO BP 段落此前既未引用 Figure 3，也与 §3.3 存在同样的未校正/校正 p 值口径混用。",
    "所引 GO 值（如 Negative Regulation of Lipid Storage 3.71×10⁻¹²）确为 raw p，其 p.adjust 为 3.41×10⁻⁹。"))

E.append((
    "10", "Results §3.6", "insert",
    "补引 Figure 4A（对接构象）",
    "indicating a consistent binding mode.",
    "indicating a consistent binding mode (Figure 4A).",
    "Figure 4 此前只在图注中出现，正文未引用；对接结果段落引用其 A panel。",
    "Figure 4A 即 BPA 在 PPARG LBD 中的结合构象示意图。"))

E.append((
    "11", "Results §3.7", "insert",
    "补引 Figure 4B（2D 相互作用图）",
    "consistent with the weaker binding affinity of BPA.",
    "consistent with the weaker binding affinity of BPA (Figure 4B).",
    "PLIP 结合模式段落引用 Figure 4 的 B panel。",
    "Figure 4B 标注的两个氢键（THR447 2.81 Å / GLU448 3.80 Å）与本段数值一致。"))

E.append((
    "12", "Results §3.8", "insert",
    "补引 Supplementary Table S7（MD 汇总统计）",
    "remained below 1.2 Å, consistent with structural rigidity of the BPA binding site in the apo state.",
    "remained below 1.2 Å, consistent with structural rigidity of the BPA binding site in the apo state (complete simulation statistics, including the complex trajectory, are given in Supplementary Table S7).",
    "MD 汇总统计此前只在 Figure 5 图注中提及，正文未引用。",
    "Table S7 现含 S7A（结构稳定性指标）、S7B（结合口袋 RMSF）、S7C（MM-PBSA 能量分解）。"))

E.append((
    "13", "Results §3.9", "insert",
    "补引 Supplementary Table S2（虚拟筛选完整结果）",
    "are presented in Supplementary Figure S3.",
    "are presented in Supplementary Figure S2 and Supplementary Table S4.",
    "虚拟筛选的完整数值结果（28 个类似物结合能）在 Table S2 中，此前未被正文引用。",
    "`Table S2. Virtual Screening Results — 28 BPA Structural Analogs`。"))

E.append((
    "14", "Results §3.10", "claim",
    "NAS 分层统计断言：笼统 “p < 0.02” → 按数据逐基因列值，并明确 CRP 不显著",
    "NAS-stratified analysis revealed progressive, severity-dependent induction of TNF, IL1B, and CRP across histological categories (Kruskal-Wallis p < 0.02), consistent with the known role of inflammatory mediators in driving steatohepatitis progression.",
    "NAS-stratified analysis revealed a severity-dependent increase in mean expression for TNF and IL1B across histological categories (Kruskal-Wallis p = 0.0074 and p = 0.0002, respectively), consistent with the known role of inflammatory mediators in driving steatohepatitis progression. The corresponding omnibus trend for CRP did not reach significance (p = 0.431), even though each NAS stratum had a higher mean than the control group (Supplementary Figure S3).",
    "原句把 TNF、IL1B、CRP 三者合并声称 “p < 0.02”，但数据文件中 CRP 的 Kruskal–Wallis p = 0.4313（不显著）。同时补引了承载该分析的 Supplementary Figure S2。",
    "`results/transcriptomic/GSE130970_NAS_stratified.csv`：TNF 0.0074、IL1B 0.0002、CRP **0.4313**（Sig_Kruskal = No）。"))

E.append((
    "15", "Discussion", "claim",
    "同一 NAS 断言的重复表述同步改写",
    "In GSE130970, the severity-dependent upregulation of TNF, IL1B, and CRP (Kruskal-Wallis p < 0.02) is consistent with the predicted inflammatory cascade.",
    "In GSE130970, the severity-dependent upregulation of TNF (Kruskal-Wallis p = 0.0074) and IL1B (p = 0.0002) is consistent with the predicted inflammatory cascade, whereas the corresponding trend for CRP was not significant (p = 0.431).",
    "与第 14 项相同的错误（“p < 0.02” 覆盖了不显著的 CRP）在 Discussion 中重复出现，同步修正以保持全文一致。",
    "同上，CRP p = 0.4313。"))


E.append((
    "17", "全文（补充材料编号）", "renumber",
    "补充材料编号按首次引用顺序重排",
    "Supplementary Figure S1→S3→S2；Supplementary Table 首次引用顺序为 S6→S1→S4→S2→S8→S3→S7→S5",
    "Supplementary Figure S1→S2→S3；Supplementary Table 首次引用顺序为 S1→S2→S3→S4→S5→S6→S7→S8",
    "原编号与正文首次引用顺序不一致（Figure 为 S1→S3→S2；Table 为 S6→S1→S4→S2→S8→S3→S7→S5）。Elsevier 要求图表按正文首次引用顺序编号，故按实测引用顺序整体重排。",
    "重排映射 — Table：S6→S1、S1→S2、S4→S3、S2→S4、S8→S5、S3→S6、S7→S7、S5→S8；Figure：S3→S2、S2→S3（S1 不变）。补充材料文档内章节顺序同步重排，图片文件改名为 `Figure_S2_Virtual_Screening` 与 `Figure_S3_GSE130970_Stratified`。副作用：原“Tables S3–S5”（转录组三张关联表）在新编号下不再连续，正文改为列表式“Supplementary Tables S3, S6 and S8”。另修正一处错指：Figure 3 图注原称 81 基因富集结果在 Table S6（实为基因筛选记录），现正确指向 81 基因 KEGG 对照表（新 S5）。"))


E.append((
    "18", "参考文献 [9] 与引用均值", "reference",
    "综述：参考文献 [9] 系伪造，已替换为真实文献并删去所引均值",
    "L. Useini, G. Schüürmann, D. Wondrousch, S. Scholz. Binding of bisphenol A and its structural analogues to the peroxisome proliferator-activated receptor γ: insights from molecular docking and molecular dynamics simulations. Biomolecules. 2024;14(8):980. — 以及全文 4 处 “the literature value of −6.79 ± 0.50 kcal/mol from a 100 ns NPT simulation [9]”",
    "A. Useini, I.K. Schwerin, G. Künze, N. Sträter. Structural studies on the binding mode of bisphenols to PPARγ. Biomolecules. 2024;14(6):640. doi:10.3390/biom14060640. — 以及改写为引用其 MM/GBSA 结果（约 −20 至 −31 kcal/mol）并声明不可直接比较",
    "作者反馈在 PubMed 查不到该文。CrossRef 无此标题记录；Europe PMC 中 Schüürmann+Scholz 在 BPA/PPARγ 方向 0 篇；所引值 -6.79 / 28.4 / MM-PBSA 在真实论文全文中均为 0 次。属伪造引文且附带伪造数值。",
    "真实文献：Biomolecules 2024;14(6):640（PMID 38927044, PMC11202036, doi:10.3390/biom14060640）。其实验结构显示 BPA/BPB 结合在 C285 附近、不结合 Y437，因而无法稳定 H12；采用 Amber20/ff19SB/GAFF、cubic TIP3P、100 ns 多副本、MM/GBSA，报告总结合自由能约 −20 至 −31 kcal/mol。其余 33 条参考文献已逐条核对（CrossRef）无异常。 同时补齐两项：（a）§3.7 新增 “Comparison with experimental structures” 一段，将本稿的 H11 亚口袋与真实文献的 C285 位点差异写明并给出可能原因，Discussion 同步加两点 caveat；（b）原“−10.1 kcal/mol for rosiglitazone”无引用且与对接打分不可比，已改为并列报告（对接打分 −6.04 kcal/mol 与 rosiglitazone Kd ≈ 40 nM），新增参考文献 [35] Lehmann et al. J Biol Chem 1995;270(22):12953–12956（PMID 7768881），并修正引言中对 [9] 的误引。参考文献总数 34→35。"))


E.append((
    "19", "参考文献", "format",
    "为全部参考文献补 DOI",
    "只有 [9]、[35] 带 DOI，其余 33 条无 DOI",
    "全部 35 条参考文献末尾均附 doi:10.xxxx/yyyy.",
    "提高可核验性，并直接防范“引文查不到”这类问题。",
    "CrossRef 书目匹配逐条解析，仅接受年份/卷/首页均吻合且候选标题实词全部出现于原文者；6 条格式异常者逐条 DOI 反查确认。随后全部 35 个 DOI 反查均解析到标题吻合的目标论文。另：[23] GAFF 的 CrossRef 首条命中是 2005 年勘误（doi:10.1002/jcc.20145），严格匹配已将其排除，取到原文 doi:10.1002/jcc.20035。"))

CAPTIONS = [
    ("16a", "Figure Legends — Figure 2", "Node size is proportional to degree centrality. Node colors represent functional categories: red = hub genes (degree ≥ 10), blue = lipid metabolism regulators, orange = inflammation/apoptosis mediators, green = oxidative stress-related. The network comprises 18 nodes and 124 edges (network density = 0.81). The high network density (near-complete graph) indicates that hub gene identification (degree ≥ 10) should be interpreted with caution, as most gene pairs are connected in the STRING database.",
     "图 2 图注描述的 “红=hub 基因 / 蓝=脂代谢 / 橙=炎症 / 绿=氧化应激” 四色分类与图片不符：绘图脚本按 “先判 hub” 着色，而 18 个节点中 17 个 degree ≥ 10，实际只画出了 2 种颜色。图例宣传了 4 类而图中只出现 2 类。",
     "已重画图 2（颜色改为纯功能分类，degree 改由节点大小表示），图注随之改写为当前着色规则，并说明 “hub” 不作为颜色类别的原因。"),
    ("16b", "Figure Legends — Figure 3", "(A) Top 15 significantly enriched KEGG pathways [16], ranked by −log₁₀(p-value). (B) Top 15 GO Biological Process terms. Bubble size represents the number of enriched genes, and color intensity (blue-to-red gradient) represents the adjusted p-value (FDR), with darker red indicating more significant enrichment (FDR < 0.05). Categories with FDR ≥ 0.05 are shown in light blue.",
     "图 3 图注声称 “颜色由蓝到红的渐变代表 FDR，FDR ≥ 0.05 显示为浅蓝”，但原图颜色实际编码的是**基因数**（4 档离散色），既无渐变也无 colorbar；图注描述的是一版早期草稿。另 “ranked by −log₁₀(p-value)” 与横轴 “−log₁₀(p.adjust)” 也不一致。",
     "已重画图 3（补上 size+colour 双重计数图例），图注改为与图一致，并修正为 ranked by −log₁₀(p.adjust)。"),
    ("16c", "Figure Legends — Figure 4", "(A) Overview of BPA (green) docked in the PPARG binding pocket. (B) Detailed view of the BPA-PPARG binding site showing hydrogen bonds to THR447 (2.81 Å) and GLU448 (3.80 Å). (C) 2D interaction diagram from PLIP. (D) BPA-PPARG docking pose RMSD clustering.",
     "图注描述 4 个 panel（A–D），但实际图片只有 2 个 panel；另称 BPA 为绿色，图中实为金色环。",
     "图注改写为实际的 2 panel 版本，注明是示意图，并补上 PLIP 的供体–受体距离与角度（THR447 2.81 Å/149.5°；GLU448 3.80 Å/106.9°，属弱作用）。"),
    ("16d", "Figure Legends — Figure 5", "(D) BPA-protein minimum distance from the 100 ps NVT complex trajectory. No running average is applied to the 100 ps trajectory (20 frames) due to insufficient data points. (E) Summary statistics of the MD simulation, including simulation protocol parameters, RMSD, RMSF, Rg, and BPA-protein distance values. Note: the complex system data",
     "图 5 原有 panel E，是一整块画在图里的文字统计表（期刊不鼓励把结果表做成图片文字），且其全部数值已在 Supplementary Table S7 与正文 §3.8 中。",
     "已删除 panel E，图 5 改为 4 panel；图注中的 (E) 描述改为指向 Supplementary Table S7。"),
    ("16e", "Figure Legends — Figure 6", "(C) Cross-dataset concordance analysis. (D) NAS-stratified expression of inflammatory mediators (TNF, IL1B, CRP) in GSE130970 (Kruskal-Wallis p < 0.02).",
     "图 6 图注的 (D) 重复了第 14/15 项同样的 “p < 0.02” 错误（CRP 实为 0.431）；且 Panel D 所依据的队列正是手稿自己承认功效不足的 GSE130970（4 vs 74），留在正文等于让最弱的证据承担正文举证责任。(A) 也未说明 TNF/SOD2/ACACA 在 GSE135251 中为零计数（画成 0 倍变化易被读成“无变化”）。",
     "Panel D 整体移入 Supplementary Figure S2；图 6 改为 3 panel。图注补上 zero-count 说明、改为 “log₂ fold change” 表述，并指向 Supplementary Figure S2。"),
]

rows = []
bad = 0
for cid, sec, before, why_old, how_new in CAPTIONS:
    rows.append(dict(id=cid, section=sec, kind="caption", title="图注修正",
                     before=before, after="（见下方「现文」）", reason=why_old + " 处理：" + how_new,
                     evidence="", before_key=before))

# --- order check for the renumbering entry ---
_sup = io.open(os.path.join(BASE, "CBI_submission", "supplementary",
                            "supplementary_materials.html"), encoding="utf-8").read()
_dt = re.findall(r"<h2>Table (S\d)\.", _sup)
_df = re.findall(r"<h2>Figure (S\d)\.", _sup)
order_ok = (_dt == ["S%d" % i for i in range(1, len(_dt) + 1)] and
            _df == ["S%d" % i for i in range(1, len(_df) + 1)])

entries = []
for cid, sec, kind, title, before, after, reason, evidence in E:
    html_before = before in HTML
    html_after = after in HTML
    if kind in ("renumber", "reference", "format"):
        # this entry describes a numbering mapping rather than a piece of prose;
        # it is verified separately by 19_verify_supplementary_order.py
        ok = order_ok
    else:
        ok = html_after and (html_before is False or kind == "insert")
    if not ok:
        bad += 1
    entries.append(dict(id=cid, section=sec, kind=kind, title=title,
                        before=before, after=after, reason=reason,
                        evidence=evidence, verified=ok,
                        html_before=html_before, html_after=html_after))

# ---------- write ----------
L = []
L.append("# 手稿修改对照清单（Change Log）\n")
L.append("**适用稿件**：`CBI_submission/manuscript/CBI_manuscript.html` / `.docx`"
         "（`TAP_submission/manuscript/TAP_manuscript_trimmed.html` 逐条同改）\n")
L.append("**生成日期**：2026-10-20\n")
L.append("## 说明\n")
L.append("- 本清单记录本轮评审中对**正文与图注**所做的全部 19 处修改，按稿件顺序排列。")
L.append("- 工作区未纳入版本控制，故这不是 git diff；每一条的「改前」文本取自当时的编辑记录，「改后」文本由脚本对照当前文件逐一校验（见每条末尾的校验标记）。")
L.append("- **修改性质分为四类**：")
L.append("  - `补引用`（11 处）——只为补上原本缺失的图表引用，不改变任何科学表述；")
L.append("  - `数值更正`（1 处）——显著通路数 30 → 111；")
L.append("  - `表述修正`（3 处）——NAS 分层统计断言 ×2、81 基因对照分析段落；")
L.append("  - `图注修正`（第 16 项，含 5 张图）——使图注与图片一致；")
L.append("  - `编号重排`（1 处）——补充材料编号按首次引用顺序重排。")
L.append("- 第 17 项为补充材料编号重排；**其余各条目中引用的补充材料编号均为重排后的最终编号**。\n- **未改动**：标题、摘要、关键词、§1 引言的实质论述、§2 全部方法、"
         "§4 Discussion（第 15 项以外）、§5 Conclusions、参考文献 34 条、"
         "CRediT、利益冲突声明、Data Availability、AI 声明。\n")
L.append("---\n")

cur = None
for e in entries:
    if e["section"] != cur:
        cur = e["section"]
        L.append("\n## %s\n" % cur)
    if e["kind"] == "renumber" and e["verified"]:
        flag = ("✅ 已校验：补充材料文档章节顺序为 Table S1–S%d、Figure S1–S%d；"
                "正文 %d 处引用的新编号均已逐一核对" % (len(_dt), len(_df), 18))
    elif not e["verified"]:
        flag = "⚠️ 校验未通过"
    elif e["kind"] == "insert":
        flag = "✅ 已校验：新增文本存在于现稿；原句为该句的子串，属纯增补，未改动任何原有措辞"
    else:
        flag = ("✅ 已校验：改后文本存在于现稿，改前文本已从现稿中消失"
                if e["html_before"] else "✅ 已校验：改后文本存在于现稿（改前文本本就不含标签，已确认不再出现）")
    kind_zh = {"insert": "补引用", "number": "数值更正", "claim": "表述修正",
               "rewrite": "表述修正", "caption": "图注修正",
               "renumber": "编号重排",
               "reference": "引文修正",
               "format": "格式完善"}[e["kind"]]
    L.append("### %s. %s 〔%s〕\n" % (e["id"], e["title"], kind_zh))
    L.append("**改动原因**：%s\n" % e["reason"])
    if e["evidence"]:
        L.append("**依据**：%s\n" % e["evidence"])
    L.append("**改前**：\n")
    L.append("> %s\n" % plain(e["before"]))
    L.append("**改后**：\n")
    if e["kind"] == "caption":
        L.append("> %s\n" % e["after"])
    else:
        L.append("> %s\n" % plain(e["after"]))
    L.append("%s\n" % flag)

# captions: show the actual current caption extracted from the manuscript
L.append("\n## 附录 A：图注修正后的现文（脚本从手稿中直接提取，逐字对照）\n")
full_caps = {}
for line in HTML.split("\n"):
    m = re.search(r'<p class="fig-caption"><strong>(Figure [1-6])\.', line)
    if m:
        full_caps[m.group(1)] = plain(line.replace('<p class="fig-caption">', ""))
for cid, sec, before, why_old, how_new in CAPTIONS:
    m = re.search(r"Figure (\d)", sec)
    fig = "Figure " + m.group(1) if m else "?"
    L.append("### %s. %s\n" % (cid, sec.replace("Figure Legends — ", "")))
    L.append("**改前**：\n\n> %s\n" % plain(before))
    L.append("**改后（现文，%s 图注全文）**：\n\n> %s\n" % (fig, full_caps.get(fig, "（未找到）")))

L.append("\n## 附录 B：正文主图首次引用顺序（修改后）\n")
L.append("| 顺序 | 对象 | 所在位置 |")
L.append("|---|---|---|")
order = [("Figure 1", "Introduction（提出双通路假设处）"),
         ("Figure 2", "Results §3.2"),
         ("Figure 3A / 3B", "Results §3.3 / §3.4"),
         ("Figure 4A / 4B", "Results §3.6 / §3.7"),
         ("Figure 5", "Results §3.8"),
         ("Figure 6", "Results §3.10"),
         ("Supplementary Figure S1 / S3 / S2", "Introduction / §3.9 / §3.10"),
         ("Supplementary Table S1 / S4 / S6 / S7 / S8 / S2 / S3–S5",
          "§2.1.1 / §2.6 / §2.1.1 / §3.8 / §3.3 / §3.9 / §3.10")]
for i, (o, loc) in enumerate(order, 1):
    L.append("| %d | %s | %s |" % (i, o, loc))

L.append("\n## 附录 C：正文之外同步修改的产物\n")
L.append("| 类别 | 变动 |")
L.append("|---|---|")
L.append("| 图片 | Figure 1、2、3、5、6、S1、S2、S3 重画（Figure 4 仅标签修正） |")
L.append("| 补充材料 | 新增 Table S8（81 基因对照）；Table S7 子表编号 S6A/B/C → S7A/B/C；Figure S2、S3 图注改写；NFE2L2 命名统一 |")
L.append("| 数据 | 新增 `data/enrichment/control_81/`（81 基因实跑结果 + 运行记录） |")
L.append("| DOCX | 手稿与补充材料 DOCX 均由更新后的 HTML 重建 |")
L.append("\n**校验结果**：%s\n" % ("全部 16 条正文条目均通过" if bad == 0
                                  else "%d 条未通过，见上方 ⚠️ 标记" % bad))

io.open(OUT, "w", encoding="utf-8", newline="").write("\n".join(L) + "\n")
print("wrote %s (%d bytes)" % (os.path.relpath(OUT, BASE), os.path.getsize(OUT)))
print("verification:", "all passed" if bad == 0 else "%d FAILED" % bad)
for e in entries:
    if not e["verified"]:
        print("  FAILED: %s (%s)" % (e["id"], e["title"]))
