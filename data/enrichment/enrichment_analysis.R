#!/usr/bin/env Rscript
#
# Title: BPA-MASLD 共享基因富集分析
# Description: KEGG/GO/DO 富集分析，使用 clusterProfiler
# Date: 2026-07-10
# Input: shared_genes.txt (19个共享基因，HGNC gene symbols)
#

# 依赖包
# install.packages("clusterProfiler")
# install.packages("org.Hs.eg.db")
# install.packages("readr")
# install.packages("dplyr")
# BiocManager::install("clusterProfiler")

library(clusterProfiler)
library(org.Hs.eg.db)
library(readr)
library(dplyr)

# ========== 读取输入 ==========
# 从工作区读取19个共享基因
genes <- read_lines("../ctd/shared_genes.txt")
cat("Input genes: ", length(genes), "\n")
print(genes)

# ========== 基因ID转换 ==========
# HGNC symbol -> Entrez ID
gene_map <- bitr(genes, fromType = "SYMBOL", toType = "ENTREZID", OrgDb = org.Hs.eg.db)
cat("\nAfter mapping: ", nrow(gene_map), " genes\n")

entrez_ids <- gene_map$ENTREZID

# ========== KEGG 通路富集 ==========
# https://www.genome.jp/kegg/
kk <- enrichKEGG(gene = entrez_ids,
                 organism = "hsa",
                 pvalueCutoff = 0.05,
                 pAdjustMethod = "BH")

cat("\n=== KEGG enrichment results ===\n")
cat("Number of significant pathways: ", nrow(kk@result[kk@result$p.adjust < 0.05, ]), "\n")
print(head(kk@result[order(kk@result$p.adjust), ], 10))

# 保存KEGG结果
write.csv(kk@result, "kegg_results.csv", row.names = FALSE, quote = FALSE)
write.csv(kk@result[kk@result$p.adjust < 0.05, ], "kegg_results_statistical.csv", row.names = FALSE, quote = FALSE)

# ========== GO 生物过程富集 ==========
go_bp <- enrichGO(gene = entrez_ids,
                 OrgDb = org.Hs.eg.db,
                 keyType = "ENTREZID",
                 ont = "BP",
                 pAdjustMethod = "BH",
                 pvalueCutoff = 0.05,
                 qvalueCutoff = 0.1)

cat("\n=== GO Biological Process enrichment results ===\n")
cat("Number of significant BP: ", nrow(go_bp@result[go_bp@result$p.adjust < 0.05, ]), "\n")
print(head(go_bp@result[order(go_bp@result$p.adjust), ], 10))

write.csv(go_bp@result, "go_bp_results.csv", row.names = FALSE, quote = FALSE)
write.csv(go_bp@result[go_bp@result$p.adjust < 0.05, ], "go_bp_results_statistical.csv", row.names = FALSE, quote = FALSE)

# ========== GO 分子功能富集 ==========
go_mf <- enrichGO(gene = entrez_ids,
                 OrgDb = org.Hs.eg.db,
                 keyType = "ENTREZID",
                 ont = "MF",
                 pAdjustMethod = "BH",
                 pvalueCutoff = 0.05,
                 qvalueCutoff = 0.1)

cat("\n=== GO Molecular Function enrichment results ===\n")
cat("Number of significant MF: ", nrow(go_mf@result[go_mf@result$p.adjust < 0.05, ]), "\n")

write.csv(go_mf@result, "go_mf_results.csv", row.names = FALSE, quote = FALSE)
write.csv(go_mf@result[go_mf@result$p.adjust < 0.05, ], "go_mf_results_statistical.csv", row.names = FALSE, quote = FALSE)

# ========== GO 细胞组分富集 ==========
go_cc <- enrichGO(gene = entrez_ids,
                 OrgDb = org.Hs.eg.db,
                 keyType = "ENTREZID",
                 ont = "CC",
                 pAdjustMethod = "BH",
                 pvalueCutoff = 0.05,
                 qvalueCutoff = 0.1)

cat("\n=== GO Cellular Component enrichment results ===\n")
cat("Number of significant CC: ", nrow(go_cc@result[go_cc@result$p.adjust < 0.05, ]), "\n")

write.csv(go_cc@result, "go_cc_results.csv", row.names = FALSE, quote = FALSE)
write.csv(go_cc@result[go_cc@result$p.adjust < 0.05, ], "go_cc_results_statistical.csv", row.names = FALSE, quote = FALSE)

# ========== DO 疾病富集 ==========
# DO: Disease Ontology
do <- enrichDO(gene = entrez_ids,
               ont = "DO",
               pvalueCutoff = 0.05,
               pAdjustMethod = "BH",
               readable = TRUE)

cat("\n=== DO Disease enrichment results ===\n")
cat("Number of significant DO: ", nrow(do@result[do@result$p.adjust < 0.05, ]), "\n")
print(head(do@result[order(do@result$p.adjust), ], 10))

write.csv(do@result, "disease_associations.csv", row.names = FALSE, quote = FALSE)
write.csv(do@result[do@result$p.adjust < 0.05, ], "disease_associations_statistical.csv", row.names = FALSE, quote = FALSE)

# ========== 结果摘要 ==========
cat("\n\n========== FINAL SUMMARY ==========\n")
cat("Input shared genes: ", length(genes), "\n")
cat("Mapped to Entrez ID: ", nrow(gene_map), "\n")
cat("KEGG significant (p.adj < 0.05): ", nrow(kk@result[kk@result$p.adjust < 0.05, ]), "\n")
cat("GO BP significant (p.adj < 0.05): ", nrow(go_bp@result[go_bp@result$p.adjust < 0.05, ]), "\n")
cat("GO MF significant (p.adj < 0.05): ", nrow(go_mf@result[go_mf@result$p.adjust < 0.05, ]), "\n")
cat("GO CC significant (p.adj < 0.05): ", nrow(go_cc@result[go_cc@result$p.adjust < 0.05, ]), "\n")
cat("DO disease significant (p.adj < 0.05): ", nrow(do@result[do@result$p.adjust < 0.05, ]), "\n")

cat("\nDone.\n")
