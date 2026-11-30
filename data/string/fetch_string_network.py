#!/usr/bin/env python3
"""
STRING PPI 网络自动化获取脚本
===============================
通过 STRING v12.0 REST API 实时获取 19 个共享基因的蛋白质-蛋白质相互作用网络，
计算拓扑指标和 hub 基因识别。

API 端点（STRING v12.0）：
  - ID 映射:    POST https://version-12-0.string-db.org/api/tsv/get_string_ids
  - 网络获取:   POST https://version-12-0.string-db.org/api/tsv/network
  - PPI 富集:   POST https://version-12-0.string-db.org/api/tsv/ppi_enrichment

工作流程：
  1. 读取 shared_genes.txt（19 个 curated 共享基因）
  2. 通过 STRING API 实时映射基因符号到 STRING ID（例如 NRF2 → NFE2L2）
  3. 通过 STRING API 实时获取 PPI 网络（combined_score >= 0.4）
  4. 计算拓扑指标（度、聚类系数、betweenness、closeness、直径）
  5. 识别 hub 基因（degree >= 10）
  6. PPI 富集检验
  7. 保存所有结果

输出文件：
  - string_network_nodes.csv: 网络节点
  - string_network_edges.csv: 网络边（含真实 STRING confidence score）
  - topology_metrics.csv: 拓扑指标
  - hub_genes.txt: Hub 基因列表
  - string_fetch_metadata.json: 运行元数据

数据来源：
  STRING v12.0 (https://string-db.org/)
  Szklarczyk D et al., Nucleic Acids Res. 2023; 51(D1):D638-D646

作者: BPA-MASLD Project
日期: 2026-07-20
"""

import os, sys, csv, json, time, math
from pathlib import Path
from datetime import datetime
from collections import defaultdict

# ============================================================
# 配置
# ============================================================
CTD_DIR = Path("/workspace/results/ctd")
OUTDIR = Path(__file__).parent.resolve()
CACHE_DIR = OUTDIR / "cache"
CACHE_DIR.mkdir(exist_ok=True)

STRING_API = "https://version-12-0.string-db.org/api"
SPECIES = 9606
REQUIRED_SCORE = 400
CALLER_IDENTITY = "bpa_masld_ppi_analysis"

SHARED_GENES_FILE = CTD_DIR / "shared_genes.txt"
NODES_FILE = OUTDIR / "string_network_nodes.csv"
EDGES_FILE = OUTDIR / "string_network_edges.csv"
TOPOLOGY_FILE = OUTDIR / "topology_metrics.csv"
HUB_GENES_FILE = OUTDIR / "hub_genes.txt"
METADATA_FILE = OUTDIR / "string_fetch_metadata.json"


# ============================================================
# 第1步：读取共享基因
# ============================================================
def load_shared_genes():
    print("[1/7] Loading shared genes...")
    if SHARED_GENES_FILE.exists():
        with open(SHARED_GENES_FILE) as f:
            genes = [line.strip() for line in f if line.strip()]
        print(f"  Loaded {len(genes)} genes from {SHARED_GENES_FILE}")
    else:
        genes = [
            "ACACA", "ADIPOQ", "AKT1", "BCL2", "CASP3", "CRP", "FASN", "GCK",
            "IL1B", "IL6", "LDLR", "NFE2L2", "PPARA", "PPARG", "SCD", "SOD2",
            "SREBF1", "TNF", "TP53"
        ]
        print(f"  Using default 19 genes (shared_genes.txt not found)")
    print(f"  Genes: {', '.join(genes)}")
    return genes


# ============================================================
# 第2步：通过 STRING API 映射基因 ID
# ============================================================
def map_to_string_ids(genes):
    """
    通过 STRING API 实时映射基因符号到 STRING ID。
    注：基因列表已使用官方 STRING 符号（如 NFE2L2 而非 NRF2）。
    """
    print("\n[2/7] Mapping gene symbols to STRING IDs via API...")

    import requests

    try:
        params = {
            "identifiers": "\r".join(genes),
            "species": SPECIES,
            "echo_query": 1,
            "caller_identity": CALLER_IDENTITY
        }
        url = f"{STRING_API}/tsv/get_string_ids"
        resp = requests.post(url, data=params, timeout=10)
        resp.raise_for_status()

        id_map = {}
        lines = resp.text.strip().split("\n")
        for line in lines[1:]:  # skip header
            parts = line.split("\t")
            if len(parts) >= 3 and parts[2].strip().startswith("9606."):
                query_name = parts[0].strip()
                string_id = parts[2].strip()
                id_map[query_name] = string_id

        print(f"  API mapped {len(id_map)}/{len(genes)} genes")
        not_mapped = [g for g in genes if g not in id_map]
        if not_mapped:
            print(f"  Not mapped: {not_mapped}")
        return id_map
    except Exception as e:
        print(f"  [!] API error: {e}")
        print(f"  [!] Cannot proceed without STRING API access.")
        sys.exit(1)


# ============================================================
# 第3步：通过 STRING API 获取 PPI 网络
# ============================================================
def fetch_ppi_network(string_ids):
    """
    通过 STRING API 实时获取 PPI 网络。
    返回 (nodes, edges) 其中 edges 包含真实 STRING confidence score。
    """
    print("\n[3/7] Fetching PPI network from STRING API...")

    import requests

    valid_ids = [i for i in string_ids.values() if i and i.startswith("9606.")]

    try:
        params = {
            "identifiers": "\r".join(valid_ids),
            "species": SPECIES,
            "required_score": REQUIRED_SCORE,
            "caller_identity": CALLER_IDENTITY
        }
        url = f"{STRING_API}/tsv/network"
        resp = requests.post(url, data=params, timeout=15)
        resp.raise_for_status()

        lines = resp.text.strip().split("\n")
        node_names = set()
        edges_raw = []

        for line in lines[1:]:  # skip header
            parts = line.split("\t")
            if len(parts) >= 6:
                a = parts[2].strip()
                b = parts[3].strip()
                try:
                    score = float(parts[5])
                except ValueError:
                    score = float(parts[4])
                node_names.add(a)
                node_names.add(b)
                pair = tuple(sorted([a, b]))
                edges_raw.append((pair[0], pair[1], score))

        # 去重（保留最高 score）
        edge_dict = {}
        for a, b, s in edges_raw:
            key = (a, b)
            if key not in edge_dict or s > edge_dict[key]:
                edge_dict[key] = s

        edges_unique = [
            {"preferredName_A": a, "preferredName_B": b, "score": round(s, 3)}
            for (a, b), s in sorted(edge_dict.items())
        ]

        nodes = [{"preferredName": n} for n in sorted(node_names)]

        print(f"  API returned: {len(nodes)} nodes, {len(edges_unique)} edges")
        print(f"  Score range: {min(e['score'] for e in edges_unique):.0f} - {max(e['score'] for e in edges_unique):.0f}")

        return nodes, edges_unique
    except Exception as e:
        print(f"  [!] API error: {e}")
        print(f"  [!] Cannot proceed without STRING API access.")
        sys.exit(1)


# ============================================================
# 第4步：保存网络
# ============================================================
def save_network(nodes, edges):
    print("\n[4/7] Saving network data...")
    with open(NODES_FILE, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["preferredName"])
        w.writeheader()
        w.writerows(nodes)
    print(f"  {NODES_FILE.name}: {len(nodes)} nodes")

    with open(EDGES_FILE, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["preferredName_A", "preferredName_B", "score"])
        w.writeheader()
        w.writerows(edges)
    print(f"  {EDGES_FILE.name}: {len(edges)} edges (with real STRING scores)")


# ============================================================
# 第5步：计算拓扑指标
# ============================================================
def compute_topology(nodes, edges):
    print("\n[5/7] Computing topology metrics...")

    n_nodes = len(nodes)
    n_edges = len(edges)
    node_list = sorted([n["preferredName"] for n in nodes])
    node_idx = {n: i for i, n in enumerate(node_list)}

    # 构建邻接表
    adj = [set() for _ in range(n_nodes)]
    for e in edges:
        a = node_idx.get(e["preferredName_A"])
        b = node_idx.get(e["preferredName_B"])
        if a is not None and b is not None:
            adj[a].add(b)
            adj[b].add(a)

    # 度
    degrees = [len(adj[i]) for i in range(n_nodes)]
    avg_degree = sum(degrees) / n_nodes if n_nodes > 0 else 0
    max_degree = max(degrees) if degrees else 0
    min_degree = min(degrees) if degrees else 0
    density = 2 * n_edges / (n_nodes * (n_nodes - 1)) if n_nodes > 1 else 0

    # 聚类系数
    clusts = []
    for i in range(n_nodes):
        nb = list(adj[i])
        k = len(nb)
        if k < 2:
            clusts.append(0.0)
        else:
            actual = sum(1 for p in range(k) for q in range(p + 1, k) if nb[q] in adj[nb[p]])
            clusts.append(actual / (k * (k - 1) / 2))
    avg_clustering = sum(clusts) / len(clusts) if clusts else 0.0

    # Betweenness centrality (Brandes 算法)
    betweenness = {n: 0.0 for n in node_list}
    for s in range(n_nodes):
        dist = [-1] * n_nodes
        dist[s] = 0
        sigma = [0] * n_nodes
        sigma[s] = 1
        queue = [s]
        pred = [[] for _ in range(n_nodes)]
        for v in queue:
            for w in adj[v]:
                if dist[w] < 0:
                    dist[w] = dist[v] + 1
                    queue.append(w)
                if dist[w] == dist[v] + 1:
                    sigma[w] += sigma[v]
                    pred[w].append(v)
        delta = [0.0] * n_nodes
        for v in reversed(queue):
            for p in pred[v]:
                delta[p] += sigma[p] / sigma[v] * (1 + delta[v])
            if v != s:
                betweenness[node_list[v]] += delta[v]
    for n in betweenness:
        betweenness[n] /= 2

    # Closeness centrality
    closeness = {}
    for s in range(n_nodes):
        dist = [-1] * n_nodes
        dist[s] = 0
        queue = [s]
        for v in queue:
            for w in adj[v]:
                if dist[w] < 0:
                    dist[w] = dist[v] + 1
                    queue.append(w)
        reachable = sum(1 for d in dist if d > 0)
        total_dist = sum(d for d in dist if d > 0)
        closeness[node_list[s]] = reachable / total_dist if total_dist > 0 else 0.0

    # 直径
    diameter = 0
    for s in range(n_nodes):
        dist = [-1] * n_nodes
        dist[s] = 0
        queue = [s]
        for v in queue:
            for w in adj[v]:
                if dist[w] < 0:
                    dist[w] = dist[v] + 1
                    queue.append(w)
        diameter = max(diameter, max(dist))

    # 平均路径长度
    all_paths = []
    for s in range(n_nodes):
        dist = [-1] * n_nodes
        dist[s] = 0
        queue = [s]
        for v in queue:
            for w in adj[v]:
                if dist[w] < 0:
                    dist[w] = dist[v] + 1
                    queue.append(w)
        all_paths.extend([d for d in dist if d > 0])
    avg_path = sum(all_paths) / len(all_paths) if all_paths else 0

    # Hub 基因（degree >= 10）
    hub_genes = [node_list[i] for i in range(n_nodes) if degrees[i] >= 10]

    # 按度排序
    degree_ranked = sorted(
        zip(node_list, degrees, [betweenness[n] for n in node_list], [closeness[n] for n in node_list]),
        key=lambda x: x[1], reverse=True
    )

    print(f"  Nodes: {n_nodes}, Edges: {n_edges}")
    print(f"  Avg degree: {avg_degree:.2f}, Max: {max_degree}, Min: {min_degree}")
    print(f"  Density: {density:.4f}, Clustering: {avg_clustering:.6f}")
    print(f"  Diameter: {diameter}, Avg path: {avg_path:.4f}")
    print(f"  Hub genes (deg >= 10): {len(hub_genes)} — {', '.join(sorted(hub_genes))}")

    # 保存
    with open(TOPOLOGY_FILE, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Metric", "Value"])
        w.writerow(["Number_of_Nodes", n_nodes])
        w.writerow(["Number_of_Edges", n_edges])
        w.writerow(["Average_Degree", round(avg_degree, 2)])
        w.writerow(["Network_Density", round(density, 4)])
        w.writerow(["Average_Clustering_Coefficient", round(avg_clustering, 6)])
        w.writerow(["Network_Diameter", diameter])
        w.writerow(["Average_Path_Length", round(avg_path, 4)])
        w.writerow(["Number_of_Hub_Genes_Degree_ge_10", len(hub_genes)])
        w.writerow(["Max_Degree", max_degree])
        w.writerow(["Min_Degree", min_degree])
    print(f"  {TOPOLOGY_FILE.name}")

    with open(HUB_GENES_FILE, "w") as f:
        f.write("# Hub genes ranked by degree (STRING PPI network, combined_score >= 0.4)\n")
        f.write(f"# Total nodes: {n_nodes}, Total edges: {n_edges}\n")
        f.write(f"# Generated from STRING v12.0 API (real-time)\n\n")
        for rank, (name, deg, betw, clos) in enumerate(degree_ranked, 1):
            f.write(f"{rank}\t{name}\tdegree={deg}\tbetweenness={betw:.6f}\tcloseness={clos:.6f}\n")
    print(f"  {HUB_GENES_FILE.name}")

    return {
        "nodes": n_nodes, "edges": n_edges, "avg_degree": avg_degree,
        "density": density, "clustering": avg_clustering, "diameter": diameter,
        "avg_path": avg_path, "hub_genes": sorted(hub_genes),
        "degree_ranked": degree_ranked
    }


# ============================================================
# 第6步：PPI 富集检验
# ============================================================
def ppi_enrichment_test(string_ids, genes):
    print("\n[6/7] PPI enrichment test via STRING API...")

    import requests

    query_ids = []
    for g in genes:
        sid = string_ids.get(g, "")
        if sid and sid.startswith("9606."):
            query_ids.append(sid)

    try:
        params = {
            "identifiers": "\r".join(query_ids),
            "species": SPECIES,
            "caller_identity": CALLER_IDENTITY
        }
        url = f"{STRING_API}/tsv/ppi_enrichment"
        resp = requests.post(url, data=params, timeout=10)
        resp.raise_for_status()

        lines = resp.text.strip().split("\n")
        if len(lines) > 1:
            parts = lines[1].split("\t")
            if len(parts) >= 6:
                print(f"  Input nodes: {parts[0]}")
                print(f"  Observed edges: {parts[1]}")
                print(f"  Expected edges: {parts[2]}")
                print(f"  PPI enrichment p-value: {parts[5]}")
                return parts[5]
    except Exception as e:
        print(f"  [!] API error: {e}")
    return "N/A"


# ============================================================
# 第7步：保存元数据
# ============================================================
def save_metadata(topology, ppi_p, genes, string_ids):
    print("\n[7/7] Saving metadata...")
    metadata = {
        "date": datetime.now().isoformat(),
        "string_version": "12.0",
        "api_base": STRING_API,
        "species": "Homo sapiens (9606)",
        "required_score": REQUIRED_SCORE / 1000,
        "input_genes": genes,
        "input_genes_count": len(genes),
        "network_nodes": topology["nodes"],
        "network_edges": topology["edges"],
        "avg_degree": round(topology["avg_degree"], 2),
        "density": round(topology["density"], 4),
        "clustering": round(topology["clustering"], 6),
        "diameter": topology["diameter"],
        "avg_path_length": round(topology["avg_path"], 4),
        "hub_genes": topology["hub_genes"],
        "ppi_enrichment_p_value": ppi_p,
        "gene_to_string_id": {g: string_ids.get(g, "") for g in genes},
        "data_source": "STRING v12.0 REST API (real-time)"
    }
    with open(METADATA_FILE, "w") as f:
        json.dump(metadata, f, indent=2)
    print(f"  {METADATA_FILE.name}")


# ============================================================
# 主流程
# ============================================================
def main():
    print("=" * 60)
    print("STRING PPI Network Analysis Pipeline")
    print(f"  API: {STRING_API}")
    print(f"  Species: Homo sapiens | Score >= {REQUIRED_SCORE/1000}")
    print("=" * 60)

    genes = load_shared_genes()
    string_ids = map_to_string_ids(genes)
    time.sleep(1)
    nodes, edges = fetch_ppi_network(string_ids)
    save_network(nodes, edges)
    topology = compute_topology(nodes, edges)
    ppi_p = ppi_enrichment_test(string_ids, genes)
    save_metadata(topology, ppi_p, genes, string_ids)

    print(f"\n{'=' * 60}")
    print("Pipeline complete. All data obtained via real-time STRING API.")
    print(f"  Network: {topology['nodes']} nodes, {topology['edges']} edges")
    print(f"  Hub genes: {', '.join(topology['hub_genes'])}")
    print(f"  PPI enrichment: p {ppi_p}")


if __name__ == "__main__":
    main()