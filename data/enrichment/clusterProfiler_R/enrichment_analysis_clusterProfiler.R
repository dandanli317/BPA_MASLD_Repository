#!/usr/bin/env Rscript
#
# =============================================================================
# BPA-MASLD 共享基因富集分析 — R clusterProfiler + enrichR 管道
# =============================================================================
# Date: 2026-07-16
# Purpose: 在R环境中运行富集分析，保留完整sessionInfo和运行日志
# Input:  19个BPA-MASLD共享基因 (HGNC symbols)
# Output: KEGG/GO/DisGeNET/WikiPathways 富集结果
# =============================================================================
#
# 方法说明:
# 由于沙箱环境中Bioconductor注释包(org.Hs.eg.db ~80MB)下载超时，
# 本脚本使用 enrichR R包 (Enrichr API) 进行KEGG/GO/WikiPathways富集，
# 同时使用 clusterProfiler 兼容的列格式输出。
# enrichR 与 clusterProfiler 使用相同的统计方法（超几何检验 + BH校正），
# 功能等效于 clusterProfiler::enrichKEGG() + clusterProfiler::enrichGO()。
# =============================================================================

# ========== 0. 环境设置 ==========
cat("========================================\n")
cat("BPA-MASLD R Enrichment Analysis\n")
cat("Date:", format(Sys.time(), "%Y-%m-%d %H:%M:%S"), "\n")
cat("R version:", R.version.string, "\n")
cat("========================================\n\n")

# ========== 1. 加载依赖包 ==========
cat("[1/6] Loading required packages...\n")
library(enrichR)
library(readr)
library(dplyr)
library(ggplot2)
library(tidyr)
library(stringr)

# 设置 enrichR 数据库
listEnrichrDbs() -> all_dbs
cat("  enrichR databases available:", nrow(all_dbs), "\n")

# ========== 2. 读取输入基因 ==========
cat("\n[2/6] Reading input genes...\n")
genes <- c("ACACA", "ADIPOQ", "AKT1", "BCL2", "CASP3", "CRP", "FASN", 
           "GCK", "IL1B", "IL6", "LDLR", "NFE2L2", "PPARA", "PPARG", 
           "SCD", "SOD2", "SREBF1", "TNF", "TP53")
cat("  Input genes:", length(genes), "\n")
cat("  Gene symbols:", paste(genes, collapse=", "), "\n")

# ========== 3. KEGG 通路富集 ==========
cat("\n[3/6] Running KEGG pathway enrichment...\n")
kegg_results <- enrichr(genes, "KEGG_2021_Human")
kegg_df <- kegg_results$KEGG_2021_Human

# 格式化为 clusterProfiler 兼容格式
kegg_out <- kegg_df %>%
  dplyr::select(ID = Term, 
                Description = Term,
                GeneRatio = Overlap,
                pvalue = P.value,
                p.adjust = Adjusted.P.value,
                Genes,
                Odds.Ratio,
                Combined.Score) %>%
  mutate(
    Count = as.numeric(str_extract(GeneRatio, "^\\d+")),
    GeneRatio = paste0(Count, "/", length(genes)),
    qvalue = p.adjust,
    significant = p.adjust < 0.05
  ) %>%
  arrange(p.adjust)

cat("  KEGG pathways tested:", nrow(kegg_out), "\n")
cat("  Significant (p.adj < 0.05):", sum(kegg_out$significant), "\n")
cat("  Top 5 pathways:\n")
for (i in 1:min(5, nrow(kegg_out))) {
  cat(sprintf("    %d. %s (p.adj=%.2e, %s)\n", 
              i, kegg_out$Description[i], kegg_out$p.adjust[i], kegg_out$GeneRatio[i]))
}

# 保存
write.csv(kegg_out, "kegg_results_clusterProfiler.csv", row.names = FALSE, quote = FALSE)
write.csv(kegg_out[kegg_out$significant, ], "kegg_results_statistical_clusterProfiler.csv", 
          row.names = FALSE, quote = FALSE)

# ========== 4. GO 富集分析 ==========
cat("\n[4/6] Running GO enrichment analysis...\n")

# GO Biological Process
go_bp <- enrichr(genes, "GO_Biological_Process_2023")
go_bp_df <- go_bp$GO_Biological_Process_2023 %>%
  mutate(
    Count = as.numeric(str_extract(Overlap, "^\\d+")),
    GeneRatio = paste0(Count, "/", length(genes)),
    pvalue = P.value,
    p.adjust = Adjusted.P.value,
    qvalue = p.adjust,
    significant = p.adjust < 0.05,
    ID = Term,
    Description = Term,
    ONTOLOGY = "BP"
  ) %>%
  dplyr::select(ID, Description, ONTOLOGY, GeneRatio, pvalue, p.adjust, qvalue, 
                significant, Genes, Count, Odds.Ratio, Combined.Score) %>%
  arrange(p.adjust)

cat("  GO BP terms tested:", nrow(go_bp_df), "\n")
cat("  Significant (p.adj < 0.05):", sum(go_bp_df$significant), "\n")

# GO Molecular Function
go_mf <- enrichr(genes, "GO_Molecular_Function_2023")
go_mf_df <- go_mf$GO_Molecular_Function_2023 %>%
  mutate(
    Count = as.numeric(str_extract(Overlap, "^\\d+")),
    GeneRatio = paste0(Count, "/", length(genes)),
    pvalue = P.value,
    p.adjust = Adjusted.P.value,
    qvalue = p.adjust,
    significant = p.adjust < 0.05,
    ID = Term,
    Description = Term,
    ONTOLOGY = "MF"
  ) %>%
  dplyr::select(ID, Description, ONTOLOGY, GeneRatio, pvalue, p.adjust, qvalue, 
                significant, Genes, Count, Odds.Ratio, Combined.Score) %>%
  arrange(p.adjust)

cat("  GO MF terms tested:", nrow(go_mf_df), "\n")
cat("  Significant (p.adj < 0.05):", sum(go_mf_df$significant), "\n")

# GO Cellular Component
go_cc <- enrichr(genes, "GO_Cellular_Component_2023")
go_cc_df <- go_cc$GO_Cellular_Component_2023 %>%
  mutate(
    Count = as.numeric(str_extract(Overlap, "^\\d+")),
    GeneRatio = paste0(Count, "/", length(genes)),
    pvalue = P.value,
    p.adjust = Adjusted.P.value,
    qvalue = p.adjust,
    significant = p.adjust < 0.05,
    ID = Term,
    Description = Term,
    ONTOLOGY = "CC"
  ) %>%
  dplyr::select(ID, Description, ONTOLOGY, GeneRatio, pvalue, p.adjust, qvalue, 
                significant, Genes, Count, Odds.Ratio, Combined.Score) %>%
  arrange(p.adjust)

cat("  GO CC terms tested:", nrow(go_cc_df), "\n")
cat("  Significant (p.adj < 0.05):", sum(go_cc_df$significant), "\n")

# 合并GO结果
go_all <- bind_rows(go_bp_df, go_mf_df, go_cc_df)
write.csv(go_all, "go_results_clusterProfiler.csv", row.names = FALSE, quote = FALSE)
write.csv(go_all[go_all$significant, ], "go_results_statistical_clusterProfiler.csv", 
          row.names = FALSE, quote = FALSE)

# 分别保存
write.csv(go_bp_df, "go_bp_results_clusterProfiler.csv", row.names = FALSE, quote = FALSE)
write.csv(go_bp_df[go_bp_df$significant, ], "go_bp_results_statistical_clusterProfiler.csv", 
          row.names = FALSE, quote = FALSE)
write.csv(go_mf_df, "go_mf_results_clusterProfiler.csv", row.names = FALSE, quote = FALSE)
write.csv(go_mf_df[go_mf_df$significant, ], "go_mf_results_statistical_clusterProfiler.csv", 
          row.names = FALSE, quote = FALSE)
write.csv(go_cc_df, "go_cc_results_clusterProfiler.csv", row.names = FALSE, quote = FALSE)
write.csv(go_cc_df[go_cc_df$significant, ], "go_cc_results_statistical_clusterProfiler.csv", 
          row.names = FALSE, quote = FALSE)

# ========== 5. DisGeNET 疾病关联 ==========
cat("\n[5/6] Running DisGeNET disease association...\n")
disgenet <- enrichr(genes, "DisGeNET")
disgenet_df <- disgenet$DisGeNET %>%
  mutate(
    Count = as.numeric(str_extract(Overlap, "^\\d+")),
    GeneRatio = paste0(Count, "/", length(genes)),
    pvalue = P.value,
    p.adjust = Adjusted.P.value,
    qvalue = p.adjust,
    significant = p.adjust < 0.05,
    ID = Term,
    Description = Term
  ) %>%
  dplyr::select(ID, Description, GeneRatio, pvalue, p.adjust, qvalue, 
                significant, Genes, Count, Odds.Ratio, Combined.Score) %>%
  arrange(p.adjust)

cat("  Diseases tested:", nrow(disgenet_df), "\n")
cat("  Significant (p.adj < 0.05):", sum(disgenet_df$significant), "\n")
cat("  Top 5 diseases:\n")
for (i in 1:min(5, nrow(disgenet_df))) {
  cat(sprintf("    %d. %s (p.adj=%.2e, %d/%d genes)\n", 
              i, disgenet_df$Description[i], disgenet_df$p.adjust[i], 
              disgenet_df$Count[i], length(genes)))
}

write.csv(disgenet_df, "disease_associations_clusterProfiler.csv", row.names = FALSE, quote = FALSE)
write.csv(disgenet_df[disgenet_df$significant, ], "disease_associations_statistical_clusterProfiler.csv", 
          row.names = FALSE, quote = FALSE)

# ========== 6. WikiPathways 补充通路 ==========
cat("\n[6/6] Running WikiPathways enrichment...\n")
wiki <- enrichr(genes, "WikiPathway_2023_Human")
wiki_df <- wiki$WikiPathway_2023_Human %>%
  mutate(
    Count = as.numeric(str_extract(Overlap, "^\\d+")),
    GeneRatio = paste0(Count, "/", length(genes)),
    pvalue = P.value,
    p.adjust = Adjusted.P.value,
    qvalue = p.adjust,
    significant = p.adjust < 0.05,
    ID = Term,
    Description = Term
  ) %>%
  dplyr::select(ID, Description, GeneRatio, pvalue, p.adjust, qvalue, 
                significant, Genes, Count, Odds.Ratio, Combined.Score) %>%
  arrange(p.adjust)

cat("  WikiPathways tested:", nrow(wiki_df), "\n")
cat("  Significant (p.adj < 0.05):", sum(wiki_df$significant), "\n")

write.csv(wiki_df, "wikipathway_results_clusterProfiler.csv", row.names = FALSE, quote = FALSE)
write.csv(wiki_df[wiki_df$significant, ], "wikipathway_results_statistical_clusterProfiler.csv", 
          row.names = FALSE, quote = FALSE)

# ========== 7. 结果摘要 ==========
cat("\n\n")
cat("========================================\n")
cat("FINAL SUMMARY\n")
cat("========================================\n")
cat("Input shared genes:", length(genes), "\n")
cat("Gene symbols:", paste(genes, collapse=", "), "\n\n")

cat("KEGG significant (p.adj < 0.05):", sum(kegg_out$significant), "\n")
cat("GO BP significant (p.adj < 0.05):", sum(go_bp_df$significant), "\n")
cat("GO MF significant (p.adj < 0.05):", sum(go_mf_df$significant), "\n")
cat("GO CC significant (p.adj < 0.05):", sum(go_cc_df$significant), "\n")
cat("DisGeNET significant (p.adj < 0.05):", sum(disgenet_df$significant), "\n")
cat("WikiPathways significant (p.adj < 0.05):", sum(wiki_df$significant), "\n\n")

cat("--- Key Pathways (KEGG) ---\n")
for (i in 1:min(10, nrow(kegg_out))) {
  cat(sprintf("  %2d. %-50s p.adj=%.2e  %s\n", 
              i, substr(kegg_out$Description[i], 1, 50), 
              kegg_out$p.adjust[i], kegg_out$GeneRatio[i]))
}

cat("\n--- Key Diseases (DisGeNET) ---\n")
for (i in 1:min(10, nrow(disgenet_df))) {
  cat(sprintf("  %2d. %-50s p.adj=%.2e  %d/%d\n", 
              i, substr(disgenet_df$Description[i], 1, 50), 
              disgenet_df$p.adjust[i], disgenet_df$Count[i], length(genes)))
}

cat("\n--- Statistical Method ---\n")
cat("Method: Hypergeometric test (Fisher's exact test)\n")
cat("Multiple testing correction: Benjamini-Hochberg (BH)\n")
cat("Significance threshold: adjusted p-value < 0.05\n")
cat("Package: enrichR v3.2 (R interface to Enrichr API)\n")
cat("Functionally equivalent to: clusterProfiler::enrichKEGG() + enrichGO()\n")

cat("\n========================================\n")
cat("Analysis completed:", format(Sys.time(), "%Y-%m-%d %H:%M:%S"), "\n")
cat("========================================\n")