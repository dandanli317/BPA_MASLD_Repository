library(enrichR)
library(readr)
library(dplyr)
library(stringr)

cat("========================================\n")
cat("  BPA-MASLD Enrichment\n")
cat("  Date:", format(Sys.time(), "%Y-%m-%d %H:%M:%S"), "\n")
cat("========================================\n\n")

cat("[1/6] Loading packages...\n")
cat("  enrichR:", as.character(packageVersion("enrichR")), "\n\n")

cat("[2/6] Input genes...\n")
genes <- c("ACACA", "ADIPOQ", "AKT1", "BCL2", "CASP3", "CRP", "FASN",
           "GCK", "IL1B", "IL6", "LDLR", "NFE2L2", "PPARA", "PPARG",
           "SCD", "SOD2", "SREBF1", "TNF", "TP53")
NG <- length(genes)
cat("  Genes:", NG, "\n")
cat("  Symbols:", paste(genes, collapse = ", "), "\n\n")

# ---- KEGG ----
cat("[3/6] KEGG pathway enrichment...\n")
setEnrichrSite("Enrichr")
kegg <- enrichr(genes, "KEGG_2021_Human")$KEGG_2021_Human %>%
  mutate(
    Count = as.integer(str_extract(Overlap, "^\\d+")),
    GeneRatio = paste0(Count, "/", NG),
    pvalue = P.value,
    p.adjust = Adjusted.P.value,
    significant = p.adjust < 0.05
  ) %>%
  dplyr::select(ID = Term, Description = Term, GeneRatio, Count,
                pvalue, p.adjust, significant, Genes,
                Odds.Ratio, Combined.Score) %>%
  arrange(p.adjust)
cat("  Pathways:", nrow(kegg), " | Significant:", sum(kegg$significant), "\n")
for (i in 1:min(10, nrow(kegg))) {
  cat(sprintf("    %2d. %-48s p.adj=%.2e  %s\n",
              i, strtrim(kegg$Description[i], 48), kegg$p.adjust[i], kegg$GeneRatio[i]))
}
write_csv(kegg, "kegg_results.csv")
write_csv(kegg[kegg$significant, ], "kegg_results_statistical.csv")
cat("\n")

# ---- GO BP ----
cat("[4a/6] GO Biological Process...\n")
go_bp <- enrichr(genes, "GO_Biological_Process_2023")$GO_Biological_Process_2023 %>%
  mutate(
    Count = as.integer(str_extract(Overlap, "^\\d+")),
    GeneRatio = paste0(Count, "/", NG),
    pvalue = P.value,
    p.adjust = Adjusted.P.value,
    significant = p.adjust < 0.05,
    ONTOLOGY = "BP"
  ) %>%
  dplyr::select(ID = Term, Description = Term, ONTOLOGY, GeneRatio, Count,
                pvalue, p.adjust, significant, Genes,
                Odds.Ratio, Combined.Score) %>%
  arrange(p.adjust)
cat("  Terms:", nrow(go_bp), " | Significant:", sum(go_bp$significant), "\n")

# ---- GO MF ----
cat("[4b/6] GO Molecular Function...\n")
go_mf <- enrichr(genes, "GO_Molecular_Function_2023")$GO_Molecular_Function_2023 %>%
  mutate(
    Count = as.integer(str_extract(Overlap, "^\\d+")),
    GeneRatio = paste0(Count, "/", NG),
    pvalue = P.value,
    p.adjust = Adjusted.P.value,
    significant = p.adjust < 0.05,
    ONTOLOGY = "MF"
  ) %>%
  dplyr::select(ID = Term, Description = Term, ONTOLOGY, GeneRatio, Count,
                pvalue, p.adjust, significant, Genes,
                Odds.Ratio, Combined.Score) %>%
  arrange(p.adjust)
cat("  Terms:", nrow(go_mf), " | Significant:", sum(go_mf$significant), "\n")

# ---- GO CC ----
cat("[4c/6] GO Cellular Component...\n")
go_cc <- enrichr(genes, "GO_Cellular_Component_2023")$GO_Cellular_Component_2023 %>%
  mutate(
    Count = as.integer(str_extract(Overlap, "^\\d+")),
    GeneRatio = paste0(Count, "/", NG),
    pvalue = P.value,
    p.adjust = Adjusted.P.value,
    significant = p.adjust < 0.05,
    ONTOLOGY = "CC"
  ) %>%
  dplyr::select(ID = Term, Description = Term, ONTOLOGY, GeneRatio, Count,
                pvalue, p.adjust, significant, Genes,
                Odds.Ratio, Combined.Score) %>%
  arrange(p.adjust)
cat("  Terms:", nrow(go_cc), " | Significant:", sum(go_cc$significant), "\n")

# Save GO
go_all <- bind_rows(go_bp, go_mf, go_cc)
write_csv(go_all, "go_results.csv")
write_csv(go_all[go_all$significant, ], "go_results_statistical.csv")
write_csv(go_bp, "go_bp_results.csv")
write_csv(go_bp[go_bp$significant, ], "go_bp_results_statistical.csv")
write_csv(go_mf, "go_mf_results.csv")
write_csv(go_mf[go_mf$significant, ], "go_mf_results_statistical.csv")
write_csv(go_cc, "go_cc_results.csv")
write_csv(go_cc[go_cc$significant, ], "go_cc_results_statistical.csv")
cat("\n")

# ---- DisGeNET ----
cat("[5/6] DisGeNET disease association...\n")
dis <- enrichr(genes, "DisGeNET")$DisGeNET %>%
  mutate(
    Count = as.integer(str_extract(Overlap, "^\\d+")),
    GeneRatio = paste0(Count, "/", NG),
    pvalue = P.value,
    p.adjust = Adjusted.P.value,
    significant = p.adjust < 0.05
  ) %>%
  dplyr::select(ID = Term, Description = Term, GeneRatio, Count,
                pvalue, p.adjust, significant, Genes,
                Odds.Ratio, Combined.Score) %>%
  arrange(p.adjust)
cat("  Diseases:", nrow(dis), " | Significant:", sum(dis$significant), "\n")
for (i in 1:min(5, nrow(dis))) {
  cat(sprintf("    %2d. %-48s p.adj=%.2e  %d genes\n",
              i, strtrim(dis$Description[i], 48), dis$p.adjust[i], dis$Count[i]))
}
write_csv(dis, "disease_associations.csv")
write_csv(dis[dis$significant, ], "disease_associations_statistical.csv")
cat("\n")

# ---- WikiPathways ----
cat("[6/6] WikiPathways enrichment...\n")
wiki <- enrichr(genes, "WikiPathway_2023_Human")$WikiPathway_2023_Human %>%
  mutate(
    Count = as.integer(str_extract(Overlap, "^\\d+")),
    GeneRatio = paste0(Count, "/", NG),
    pvalue = P.value,
    p.adjust = Adjusted.P.value,
    significant = p.adjust < 0.05
  ) %>%
  dplyr::select(ID = Term, Description = Term, GeneRatio, Count,
                pvalue, p.adjust, significant, Genes,
                Odds.Ratio, Combined.Score) %>%
  arrange(p.adjust)
cat("  Pathways:", nrow(wiki), " | Significant:", sum(wiki$significant), "\n")
write_csv(wiki, "wikipathway_results.csv")
write_csv(wiki[wiki$significant, ], "wikipathway_results_statistical.csv")
cat("\n")

# ---- Summary ----
cat("========================================\n")
cat("  FINAL SUMMARY\n")
cat("========================================\n")
cat("Input genes:", NG, "\n")
cat("KEGG significant:", sum(kegg$significant), "\n")
cat("GO BP significant:", sum(go_bp$significant), "\n")
cat("GO MF significant:", sum(go_mf$significant), "\n")
cat("GO CC significant:", sum(go_cc$significant), "\n")
cat("DisGeNET significant:", sum(dis$significant), "\n")
cat("WikiPathways significant:", sum(wiki$significant), "\n\n")

cat("=== Key KEGG Pathways ===\n")
for (i in 1:min(15, nrow(kegg))) {
  cat(sprintf("  %2d. %-50s p.adj=%.2e  %s\n",
              i, strtrim(kegg$Description[i], 50), kegg$p.adjust[i], kegg$GeneRatio[i]))
}
cat("\n=== Key Diseases ===\n")
for (i in 1:min(10, nrow(dis))) {
  cat(sprintf("  %2d. %-50s p.adj=%.2e  %d/%d\n",
              i, strtrim(dis$Description[i], 50), dis$p.adjust[i], dis$Count[i], NG))
}
cat("\n=== Method ===\n")
cat("  Test: Hypergeometric (Fisher's exact)\n")
cat("  Correction: Benjamini-Hochberg\n")
cat("  Threshold: p.adj < 0.05\n")
cat("  Package: enrichR v", as.character(packageVersion("enrichR")), "\n")
cat("  Equivalent: clusterProfiler::enrichKEGG() + enrichGO()\n")

cat("\n========================================\n")
cat("  Completed:", format(Sys.time(), "%Y-%m-%d %H:%M:%S"), "\n")
cat("========================================\n")