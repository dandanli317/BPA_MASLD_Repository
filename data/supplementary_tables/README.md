# Supplementary source data (mirrors Supplementary Tables S1–S9, except S8)

Every file here corresponds to a table printed in the supplementary
materials.  The table CSVs were exported directly from
`CBI_submission/supplementary/supplementary_materials.html`, so their
content is identical to what the manuscript prints; the *full-precision*
files below each table carry the underlying numbers at full precision.

| Table | File | Rows | Columns |
|---|---|---|---|
| Table S1A | `Table_S1A_curated_genes_19.csv` | 19 | 7 |
| Table S1B | `Table_S1B_excluded_step1_36.csv` | 36 | 7 |
| Table S1C | `Table_S1C_excluded_step2_1.csv` | 1 | 7 |
| Table S1D | `Table_S1D_excluded_step3_36.csv` | 36 | 7 |
| Table S1E | `Table_S1E_curation_sensitivity_KEGG.csv` | 77 | 6 |
| Table S2 | `Table_S2_literature_support_11_genes.csv` | 11 | 4 |
| Table S3 | `Table_S3_GSE130970_differential_expression_19_genes.csv` | 19 | 9 |
| Table S4 | `Table_S4_KEGG_19gene_full_170.csv` | 170 | 6 |
| Table S5 | `Table_S5_KEGG_81gene_control_top15.csv` | 15 | 6 |
| Table S6 | `Table_S6_GO_BP_19gene_significant_675.csv` | 675 | 6 |
| Table S7A | `Table_S7A_MD_structural_stability.csv` | 14 | 3 |
| Table S7B | `Table_S7B_MD_RMSF_by_pocket_region.csv` | 6 | 4 |
| Table S7C | `Table_S7C_contact_occupancy_50ns.csv` | 18 | 4 |
| Table S8 | `Table_S8_GSE135251_differential_expression_19_genes.csv` | 19 | 9 |
| Table S9 | `Table_S9_cross_dataset_concordance_19_genes.csv` | 19 | 6 |

## Full-precision and source files

| File | Backs | Origin |
|---|---|---|
| `Table_S1_81gene_intersection_list.txt` | the 81-gene CTD intersection behind Table S1 | `results/ctd/shared_genes_full.txt` |
| `Table_S1A_curated_19gene_list.txt` | the 19 curated genes listed in Table S1A | `results/ctd/shared_genes.txt` |
| `Table_S1_intersection_summary.csv` | Table S1 summary counts | `results/ctd/shared_genes_summary.csv` |
| `Table_S5_KEGG_81gene_control_full.csv` | Table S5 - all 235 returned KEGG terms | `results/enrichment/control_81/kegg_81gene_full.csv` |
| `Table_S5_KEGG_81gene_control_significant_only.csv` | Table S5 - the 139 significant terms only | `results/enrichment/control_81/kegg_81gene_significant.csv` |
| `Table_S5_KEGG_19gene_recheck.csv` | Table S5 - the 19-gene comparison run | `results/enrichment/control_81/kegg_19gene_recheck.csv` |
| `Table_S5_KEGG_control_RUN_LOG.md` | Table S5 - how the control run was executed | `results/enrichment/control_81/RUN_LOG.md` |
| `Table_S7_MD_pbc_corrected_summary.json` | Table S7 - authoritative PBC-corrected MD summary | `results/md_simulation/pbc_corrected/md_summary_pbc_corrected.json` |
| `Table_S7_MD_RMSD_timeseries.csv` | Table S7A - backbone RMSD time series (apo) | `results/md_simulation/pbc_corrected/rmsd_pbc_corrected.csv` |
| `Table_S7_MD_Rg_timeseries.csv` | Table S7A - radius of gyration time series | `results/md_simulation/pbc_corrected/rg_pbc_corrected.csv` |
| `Table_S7_MD_RMSF_per_residue.csv` | Table S7B - per-residue C-alpha RMSF | `results/md_simulation/pbc_corrected/rmsf_pbc_corrected.csv` |
| `Figure_S2_source_GSE130970_NAS_stratified.csv` | Figure S2 - NAS-stratified expression source | `results/transcriptomic/GSE130970_NAS_stratified.csv` |

## Notes

* The 19 curated genes are **8 from the 81-gene CTD intersection plus 11**
  BPA-associated genes absent from the CTD NAFLD set (Table S2).  The stepwise
  attrition is 81 → 45 → 44 → 8 → 19 curated genes.
* Allele/pathway names follow the current supplementary; gene symbols follow
  official HGNC nomenclature (`NFE2L2`, not NRF2).
* MD values are PBC-corrected (MDTraj `image_molecules` before C-alpha
  superposition).  The pre-correction raw output is deliberately not shipped
  because its RMSF values are dominated by the periodic-imaging artefact.

* Tables S3, S8 and S9 were refreshed to the current versions (Benjamini-Hochberg FDR and 10,000-permutation p values); Table S1E was added; The virtual-screen table (formerly Table S8) was withdrawn because the screen used the mis-centred search box. The raw virtual-screen outputs remain in `data/virtual_screening/` for transparency.
