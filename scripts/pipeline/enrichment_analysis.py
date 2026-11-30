#!/usr/bin/env python3
"""
BPA-MASLD 共享基因富集分析 (Python实现)
等效于 R clusterProfiler 的 enrichKEGG / enrichGO / enrichDO 分析

输出列说明:
- Gene_Set_Size: 通路/条目中的总基因数
- Gene_Ratio: Overlap / 输入基因数(19)
- Gene_Ratio_Str: "Overlap/Gene_Set_Size" 分数格式
"""

import os
import sys
import pandas as pd
import gseapy as gp

N_INPUT = 19  # 输入基因数

# ========== 读取输入 ==========
script_dir = os.path.dirname(os.path.abspath(__file__))
genes_file = os.path.join(os.path.dirname(script_dir), "ctd", "shared_genes.txt")

with open(genes_file, "r") as f:
    genes = [line.strip() for line in f if line.strip()]

print(f"=== Input: {len(genes)} shared genes ===")
print(genes)

# ========== 基因列表 ==========
gene_list = genes

# ========== KEGG 通路富集 ==========
print("\n" + "="*60)
print("KEGG Pathway Enrichment (clusterProfiler equivalent: enrichKEGG)")
print("="*60)

try:
    kegg_results = gp.enrichr(
        gene_list=gene_list,
        gene_sets="KEGG_2021_Human",
        organism="human",
        cutoff=0.05,
        outdir=None,
        no_plot=True
    )
    kegg_df = kegg_results.results
    if kegg_df is not None and len(kegg_df) > 0:
        kegg_sig = kegg_df[kegg_df["Adjusted P-value"] < 0.05]
        print(f"Significant KEGG pathways (p.adj < 0.05): {len(kegg_sig)}")
        
        # 解析 Overlap 列获取基因集大小
        splits = kegg_df["Overlap"].str.split("/")
        overlap_count = splits.str[0].astype(int)
        gene_set_size = splits.str[1].astype(int)
        gene_ratio = overlap_count / N_INPUT
        gene_ratio_str = overlap_count.astype(str) + "/" + gene_set_size.astype(str)
        
        # 格式化输出，包含效应量
        kegg_out = pd.DataFrame({
            "ID": kegg_df["Term"].str.extract(r"\((hsa\d+)\)")[0].tolist(),
            "Name": kegg_df["Term"].str.replace(r" Homo sapiens.*$", "", regex=True).str.replace(r"\(hsa\d+\)", "", regex=True).str.strip().tolist(),
            "Gene_Set_Size": gene_set_size.tolist(),
            "Overlap": overlap_count.tolist(),
            "Gene_Ratio": gene_ratio.round(4).tolist(),
            "Gene_Ratio_Str": gene_ratio_str.tolist(),
            "p_value": kegg_df["P-value"].tolist(),
            "p_adjusted": kegg_df["Adjusted P-value"].tolist(),
            "Significant": ["Yes" if p < 0.05 else "No" for p in kegg_df["Adjusted P-value"]],
            "Genes": kegg_df["Genes"].tolist()
        })
        kegg_out = kegg_out[["ID", "Name", "Gene_Set_Size", "Overlap", "Gene_Ratio", "Gene_Ratio_Str",
                              "p_value", "p_adjusted", "Significant", "Genes"]]
        kegg_out.to_csv(os.path.join(script_dir, "kegg_results.csv"), index=False)
        kegg_sig_out = kegg_out[kegg_out["Significant"] == "Yes"]
        kegg_sig_out.to_csv(os.path.join(script_dir, "kegg_results_statistical.csv"), index=False)
        print(kegg_sig_out[["Name", "Overlap", "Gene_Ratio_Str", "p_adjusted"]].head(10).to_string())
    else:
        print("No significant KEGG results.")
except Exception as e:
    print(f"KEGG enrichment error: {e}")

# ========== GO 生物过程富集 ==========
print("\n" + "="*60)
print("GO Biological Process Enrichment (clusterProfiler equivalent: enrichGO, ont='BP')")
print("="*60)

try:
    go_bp_results = gp.enrichr(
        gene_list=gene_list,
        gene_sets="GO_Biological_Process_2023",
        organism="human",
        cutoff=0.05,
        outdir=None,
        no_plot=True
    )
    go_bp_df = go_bp_results.results
    if go_bp_df is not None and len(go_bp_df) > 0:
        go_bp_sig = go_bp_df[go_bp_df["Adjusted P-value"] < 0.05]
        print(f"Significant GO BP terms (p.adj < 0.05): {len(go_bp_sig)}")
        
        # 解析 Overlap 列获取基因集大小
        splits = go_bp_df["Overlap"].str.split("/")
        overlap_count = splits.str[0].astype(int)
        gene_set_size = splits.str[1].astype(int)
        gene_ratio = overlap_count / N_INPUT
        gene_ratio_str = overlap_count.astype(str) + "/" + gene_set_size.astype(str)
        
        go_bp_out = pd.DataFrame({
            "ID": go_bp_df["Term"].str.extract(r"\((GO:\d+)\)")[0].tolist(),
            "Name": go_bp_df["Term"].str.replace(r"\(GO:\d+\)", "", regex=True).str.strip().tolist(),
            "Gene_Set_Size": gene_set_size.tolist(),
            "Overlap": overlap_count.tolist(),
            "Gene_Ratio": gene_ratio.round(4).tolist(),
            "Gene_Ratio_Str": gene_ratio_str.tolist(),
            "p_value": go_bp_df["P-value"].tolist(),
            "p_adjusted": go_bp_df["Adjusted P-value"].tolist(),
            "Significant": ["Yes" if p < 0.05 else "No" for p in go_bp_df["Adjusted P-value"]],
            "Genes": go_bp_df["Genes"].tolist()
        })
        go_bp_out = go_bp_out[["ID", "Name", "Gene_Set_Size", "Overlap", "Gene_Ratio", "Gene_Ratio_Str",
                               "p_value", "p_adjusted", "Significant", "Genes"]]
        go_bp_out.to_csv(os.path.join(script_dir, "go_bp_results.csv"), index=False)
        go_bp_sig_out = go_bp_out[go_bp_out["Significant"] == "Yes"]
        go_bp_sig_out.to_csv(os.path.join(script_dir, "go_bp_results_statistical.csv"), index=False)
        print(go_bp_sig_out[["Name", "Overlap", "Gene_Ratio_Str", "p_adjusted"]].head(10).to_string())
    else:
        print("No significant GO BP results.")
except Exception as e:
    print(f"GO BP enrichment error: {e}")

# ========== GO 分子功能富集 ==========
print("\n" + "="*60)
print("GO Molecular Function Enrichment (clusterProfiler equivalent: enrichGO, ont='MF')")
print("="*60)

try:
    go_mf_results = gp.enrichr(
        gene_list=gene_list,
        gene_sets="GO_Molecular_Function_2023",
        organism="human",
        cutoff=0.05,
        outdir=None,
        no_plot=True
    )
    go_mf_df = go_mf_results.results
    if go_mf_df is not None and len(go_mf_df) > 0:
        go_mf_sig = go_mf_df[go_mf_df["Adjusted P-value"] < 0.05]
        print(f"Significant GO MF terms (p.adj < 0.05): {len(go_mf_sig)}")
        
        splits = go_mf_df["Overlap"].str.split("/")
        overlap_count = splits.str[0].astype(int)
        gene_set_size = splits.str[1].astype(int)
        gene_ratio = overlap_count / N_INPUT
        gene_ratio_str = overlap_count.astype(str) + "/" + gene_set_size.astype(str)
        
        go_mf_out = pd.DataFrame({
            "ID": go_mf_df["Term"].str.extract(r"\((GO:\d+)\)")[0].tolist(),
            "Name": go_mf_df["Term"].str.replace(r"\(GO:\d+\)", "", regex=True).str.strip().tolist(),
            "Gene_Set_Size": gene_set_size.tolist(),
            "Overlap": overlap_count.tolist(),
            "Gene_Ratio": gene_ratio.round(4).tolist(),
            "Gene_Ratio_Str": gene_ratio_str.tolist(),
            "p_value": go_mf_df["P-value"].tolist(),
            "p_adjusted": go_mf_df["Adjusted P-value"].tolist(),
            "Significant": ["Yes" if p < 0.05 else "No" for p in go_mf_df["Adjusted P-value"]],
            "Genes": go_mf_df["Genes"].tolist()
        })
        go_mf_out = go_mf_out[["ID", "Name", "Gene_Set_Size", "Overlap", "Gene_Ratio", "Gene_Ratio_Str",
                               "p_value", "p_adjusted", "Significant", "Genes"]]
        go_mf_out.to_csv(os.path.join(script_dir, "go_mf_results.csv"), index=False)
        go_mf_sig_out = go_mf_out[go_mf_out["Significant"] == "Yes"]
        go_mf_sig_out.to_csv(os.path.join(script_dir, "go_mf_results_statistical.csv"), index=False)
        print(go_mf_sig_out[["Name", "Overlap", "Gene_Ratio_Str", "p_adjusted"]].head(10).to_string())
    else:
        print("No significant GO MF results.")
except Exception as e:
    print(f"GO MF enrichment error: {e}")

# ========== GO 细胞组分富集 ==========
print("\n" + "="*60)
print("GO Cellular Component Enrichment (clusterProfiler equivalent: enrichGO, ont='CC')")
print("="*60)

try:
    go_cc_results = gp.enrichr(
        gene_list=gene_list,
        gene_sets="GO_Cellular_Component_2023",
        organism="human",
        cutoff=0.05,
        outdir=None,
        no_plot=True
    )
    go_cc_df = go_cc_results.results
    if go_cc_df is not None and len(go_cc_df) > 0:
        go_cc_sig = go_cc_df[go_cc_df["Adjusted P-value"] < 0.05]
        print(f"Significant GO CC terms (p.adj < 0.05): {len(go_cc_sig)}")
        
        splits = go_cc_df["Overlap"].str.split("/")
        overlap_count = splits.str[0].astype(int)
        gene_set_size = splits.str[1].astype(int)
        gene_ratio = overlap_count / N_INPUT
        gene_ratio_str = overlap_count.astype(str) + "/" + gene_set_size.astype(str)
        
        go_cc_out = pd.DataFrame({
            "ID": go_cc_df["Term"].str.extract(r"\((GO:\d+)\)")[0].tolist(),
            "Name": go_cc_df["Term"].str.replace(r"\(GO:\d+\)", "", regex=True).str.strip().tolist(),
            "Gene_Set_Size": gene_set_size.tolist(),
            "Overlap": overlap_count.tolist(),
            "Gene_Ratio": gene_ratio.round(4).tolist(),
            "Gene_Ratio_Str": gene_ratio_str.tolist(),
            "p_value": go_cc_df["P-value"].tolist(),
            "p_adjusted": go_cc_df["Adjusted P-value"].tolist(),
            "Significant": ["Yes" if p < 0.05 else "No" for p in go_cc_df["Adjusted P-value"]],
            "Genes": go_cc_df["Genes"].tolist()
        })
        go_cc_out = go_cc_out[["ID", "Name", "Gene_Set_Size", "Overlap", "Gene_Ratio", "Gene_Ratio_Str",
                               "p_value", "p_adjusted", "Significant", "Genes"]]
        go_cc_out.to_csv(os.path.join(script_dir, "go_cc_results.csv"), index=False)
        go_cc_sig_out = go_cc_out[go_cc_out["Significant"] == "Yes"]
        go_cc_sig_out.to_csv(os.path.join(script_dir, "go_cc_results_statistical.csv"), index=False)
        print(go_cc_sig_out[["Name", "Overlap", "Gene_Ratio_Str", "p_adjusted"]].head(10).to_string())
    else:
        print("No significant GO CC results.")
except Exception as e:
    print(f"GO CC enrichment error: {e}")

# ========== DisGeNET 疾病关联富集 (替代 DO/Disease Ontology) ==========
print("\n" + "="*60)
print("DisGeNET Disease Association Enrichment (replaces DO for better coverage)")
print("DisGeNET: comprehensive gene-disease association database")
print("="*60)

try:
    do_results = gp.enrichr(
        gene_list=gene_list,
        gene_sets="DisGeNET",
        organism="human",
        cutoff=0.05,
        outdir=None,
        no_plot=True
    )
    do_df = do_results.results
    if do_df is not None and len(do_df) > 0:
        do_sig = do_df[do_df["Adjusted P-value"] < 0.05]
        print(f"Significant DisGeNET diseases (p.adj < 0.05): {len(do_sig)}")
        
        splits = do_df["Overlap"].str.split("/")
        overlap_count = splits.str[0].astype(int)
        gene_set_size = splits.str[1].astype(int)
        gene_ratio = overlap_count / N_INPUT
        gene_ratio_str = overlap_count.astype(str) + "/" + gene_set_size.astype(str)
        
        do_out = pd.DataFrame({
            "ID": [f"DisGeNET_{i}" for i in range(len(do_df))],
            "Name": do_df["Term"].tolist(),
            "Gene_Set_Size": gene_set_size.tolist(),
            "Overlap": overlap_count.tolist(),
            "Gene_Ratio": gene_ratio.round(4).tolist(),
            "Gene_Ratio_Str": gene_ratio_str.tolist(),
            "p_value": do_df["P-value"].tolist(),
            "p_adjusted": do_df["Adjusted P-value"].tolist(),
            "Significant": ["Yes" if p < 0.05 else "No" for p in do_df["Adjusted P-value"]],
            "Genes": do_df["Genes"].tolist()
        })
        do_out = do_out[["ID", "Name", "Gene_Set_Size", "Overlap", "Gene_Ratio", "Gene_Ratio_Str",
                         "p_value", "p_adjusted", "Significant", "Genes"]]
        do_out.to_csv(os.path.join(script_dir, "disease_associations.csv"), index=False)
        do_sig_out = do_out[do_out["Significant"] == "Yes"]
        do_sig_out.to_csv(os.path.join(script_dir, "disease_associations_statistical.csv"), index=False)
        print(f"Top 10 liver/metabolic diseases (by p.adj):")
        keywords = ['steatosis', 'steatohepatitis', 'NAFLD', 'MASLD', 'NASH', 'obesity', 'diabetes', 'atherosclerosis', 'fatty', 'hepatocellular', 'cirrhosis', 'metabolic', 'lipid', 'liver']
        top = do_sig_out.head(30)
        print("Name".ljust(60) + "Overlap  Ratio          p.adj")
        for _, row in top.iterrows():
            if any(k in row['Name'].lower() for k in keywords):
                print(f"{row['Name']:<60s} {row['Overlap']:>3d}  {row['Gene_Ratio_Str']:<10s} {row['p_adjusted']:.2e}")
    else:
        print("No significant DisGeNET results.")
except Exception as e:
    print(f"DisGeNET enrichment error: {e}")

# ========== WikiPathways 富集 (补充通路分析) ==========
print("\n" + "="*60)
print("WikiPathways Enrichment (supplementary pathway analysis)")
print("="*60)

try:
    wp_results = gp.enrichr(
        gene_list=gene_list,
        gene_sets="WikiPathway_2023_Human",
        organism="human",
        cutoff=0.05,
        outdir=None,
        no_plot=True
    )
    wp_df = wp_results.results
    if wp_df is not None and len(wp_df) > 0:
        wp_sig = wp_df[wp_df["Adjusted P-value"] < 0.05]
        print(f"Significant WikiPathways (p.adj < 0.05): {len(wp_sig)}")
        print(f"  Top 10 by p-adj: {wp_sig['Term'].head(10).tolist()}")
except Exception as e:
    print(f"WikiPathways enrichment error: {e}")

# ========== 结果摘要 ==========
print("\n" + "="*60)
print("FINAL SUMMARY")
print("="*60)
print(f"Input genes: {len(gene_list)}")
print(f"Output files generated in: {script_dir}")
print("  - kegg_results.csv / kegg_results_statistical.csv")
print("  - go_bp_results.csv / go_bp_results_statistical.csv")
print("  - go_mf_results.csv / go_mf_results_statistical.csv")
print("  - go_cc_results.csv / go_cc_results_statistical.csv")
print("  - disease_associations.csv / disease_associations_statistical.csv (DisGeNET)")
print("\nDone.")