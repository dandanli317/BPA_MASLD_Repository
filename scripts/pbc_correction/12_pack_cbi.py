#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pack analysis scripts and integrated datasets into CBI_submission/."""
import os, shutil

BASE = r"D:\DSH Desktop\BPA与MASLD"
CBI = os.path.join(BASE, "CBI_submission")
SCR = os.path.join(CBI, "scripts")
DAT = os.path.join(CBI, "data")

# ---------- 1. 分析脚本 ----------
pipeline_scripts = {
    "results/ctd/fetch_ctd_data.py": "pipeline/fetch_ctd_data.py",
    "results/string/fetch_string_network.py": "pipeline/fetch_string_network.py",
    "results/string/run_null_model.py": "pipeline/run_null_model.py",
    "results/enrichment/enrichment_analysis.py": "pipeline/enrichment_analysis.py",
    "results/enrichment/enrichment_analysis.R": "pipeline/enrichment_analysis.R",
    "results/enrichment/clusterProfiler_R/enrichment_analysis_clusterProfiler.R": "pipeline/enrichment_analysis_clusterProfiler.R",
    "results/transcriptomic/transcriptomic_analysis.py": "pipeline/transcriptomic_analysis.py",
    "results/virtual_screening/sar_analysis.py": "pipeline/sar_analysis.py",
    "results/virtual_screening/generate_library.py": "pipeline/generate_library.py",
    "results/virtual_screening/run_docking.py": "pipeline/run_docking.py",
    "results/md_simulation/md_analysis.py": "pipeline/md_analysis.py",
    "md_5ns_openmm/run_md.py": "pipeline/run_md_openmm.py",
    "md_5ns_openmm/prep_system.py": "pipeline/prep_system.py",
    "md_5ns_openmm/integrate_md_analysis.py": "pipeline/integrate_md_analysis.py",
}
correction_scripts = {
    "_review_verify.py": "pbc_correction/01_review_verify.py",
    "_gen_pbc_corrected.py": "pbc_correction/02_gen_pbc_corrected.py",
    "_pbc_clean_test.py": "pbc_correction/03_pbc_clean_test.py",
    "_complex_pbc_verify.py": "pbc_correction/04_complex_pbc_verify.py",
    "_update_upstream.py": "pbc_correction/05_update_upstream_apo.py",
    "_update_complex.py": "pbc_correction/06_update_complex.py",
    "_gen_figure5_corrected.py": "pbc_correction/07_gen_figure5.py",
    "_fix_sar.py": "pbc_correction/08_fix_sar_wording.py",
    "_fix_nfe2l2.py": "pbc_correction/09_fix_nfe2l2_naming.py",
    "_cbi_refs.py": "pbc_correction/10_cbi_refs_numbered.py",
    "_cbi_author_fmt.py": "pbc_correction/11_cbi_author_format.py",
}

for src, dst in {**pipeline_scripts, **correction_scripts}.items():
    sp = os.path.join(BASE, src)
    dp = os.path.join(SCR, dst)
    os.makedirs(os.path.dirname(dp), exist_ok=True)
    shutil.copy2(sp, dp)

# ---------- 2. 整合后的数据集 ----------
data_files = {
    # CTD
    "results/ctd/bpa_genes.txt": "ctd/bpa_genes.txt",
    "results/ctd/masld_genes.txt": "ctd/masld_genes.txt",
    "results/ctd/shared_genes.txt": "ctd/shared_genes_19.txt",
    "results/ctd/shared_genes_full.txt": "ctd/shared_genes_full_81.txt",
    "results/ctd/shared_genes_summary.csv": "ctd/shared_genes_summary.csv",
    "results/ctd/fetch_metadata.json": "ctd/fetch_metadata.json",
    "results/ctd/CTD_QUERY_RECORD.md": "ctd/CTD_QUERY_RECORD.md",
    # STRING
    "results/string/string_network_nodes.csv": "string/string_network_nodes.csv",
    "results/string/string_network_edges.csv": "string/string_network_edges.csv",
    "results/string/topology_metrics.csv": "string/topology_metrics.csv",
    "results/string/hub_genes.txt": "string/hub_genes.txt",
    "results/string/string_fetch_metadata.json": "string/string_fetch_metadata.json",
    "results/string/STRING_QUERY_RECORD.md": "string/STRING_QUERY_RECORD.md",
    # Enrichment（显著结果）
    "results/enrichment/kegg_results_statistical.csv": "enrichment/kegg_results.csv",
    "results/enrichment/go_bp_results_statistical.csv": "enrichment/go_bp_results.csv",
    "results/enrichment/go_mf_results_statistical.csv": "enrichment/go_mf_results.csv",
    "results/enrichment/go_cc_results_statistical.csv": "enrichment/go_cc_results.csv",
    "results/enrichment/disease_associations_statistical.csv": "enrichment/disease_associations.csv",
    "results/enrichment/ENRICHMENT_RUN_LOG.md": "enrichment/ENRICHMENT_RUN_LOG.md",
    # Transcriptomic（差异表达结果，不含大矩阵）
    "results/transcriptomic/GSE130970_differential_expression.csv": "transcriptomic/GSE130970_differential_expression.csv",
    "results/transcriptomic/GSE135251_differential_expression.csv": "transcriptomic/GSE135251_differential_expression.csv",
    "results/transcriptomic/cross_dataset_concordance.csv": "transcriptomic/cross_dataset_concordance.csv",
    "results/transcriptomic/pipeline_metadata.json": "transcriptomic/pipeline_metadata.json",
    # Docking
    "results/docking/docking_summary.csv": "docking/docking_summary.csv",
    "results/docking/docking_summary_corrected.csv": "docking/docking_summary_corrected.csv",
    "results/docking/module4_docking_report.txt": "docking/module4_docking_report.txt",
    "results/docking/module5_docking_report_corrected.txt": "docking/module5_docking_report_corrected.txt",
    "results/docking/vina_log_corrected.txt": "docking/vina_log_corrected.txt",
    "results/docking/vina_log_ffar2_corrected.txt": "docking/vina_log_ffar2_corrected.txt",
    # Virtual screening
    "results/virtual_screening/vina_results.csv": "virtual_screening/vina_results.csv",
    "results/virtual_screening/vina_results_multi_seed.csv": "virtual_screening/vina_results_multi_seed.csv",
    "results/virtual_screening/vina_results_full.csv": "virtual_screening/vina_results_full.csv",
    "results/virtual_screening/library.smi": "virtual_screening/library.smi",
    # MD（PBC 修正后数据 + 修正后汇总）
    "results/md_simulation/pbc_corrected/md_summary_pbc_corrected.json": "md/pbc_corrected/md_summary_pbc_corrected.json",
    "results/md_simulation/pbc_corrected/rmsd_pbc_corrected.csv": "md/pbc_corrected/rmsd_pbc_corrected.csv",
    "results/md_simulation/pbc_corrected/rmsf_pbc_corrected.csv": "md/pbc_corrected/rmsf_pbc_corrected.csv",
    "results/md_simulation/pbc_corrected/rg_pbc_corrected.csv": "md/pbc_corrected/rg_pbc_corrected.csv",
    "md_5ns_openmm/md_integration_summary.json": "md/md_integration_summary.json",
    "md_5ns_openmm/md_integration_report.txt": "md/md_integration_report.txt",
    "results/md_simulation/md_analysis_results.json": "md/md_analysis_results.json",
}

for src, dst in data_files.items():
    sp = os.path.join(BASE, src)
    dp = os.path.join(DAT, dst)
    os.makedirs(os.path.dirname(dp), exist_ok=True)
    shutil.copy2(sp, dp)

print("脚本与数据集已打包到 CBI_submission/。")
print(f"  scripts/: {len(pipeline_scripts)+len(correction_scripts)} 个脚本")
print(f"  data/: {len(data_files)} 个数据文件")
