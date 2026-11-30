#!/usr/bin/env python3
"""
PPI Null Model — Edge-Switching MCMC
=====================================
基于 STRING v12.0 PPI 网络 (16 nodes, 71 edges) 的度保持随机网络零模型。

方法：
  边交换 MCMC (edge-switching Markov Chain Monte Carlo)
  - 每次迭代随机选择两条边 (a,b) 和 (c,d)
  - 交换为 (a,d) 和 (c,b)（若新边不存在且不产生自环）
  - 重复 n_switches 次，使其充分混合
  - 共 n_iterations 次独立迭代，生成零模型分布

输入：string_network_edges.csv (71 edges)
输出：ppi_null_model_results.json
"""

import csv, json, random
import numpy as np
from pathlib import Path
from collections import defaultdict
from datetime import datetime

# 设置随机种子以确保可复现
random.seed(42)
np.random.seed(42)

# ============================================================
# 配置
# ============================================================
EDGES_FILE = Path("/workspace/results/string/string_network_edges.csv")
OUTPUT_FILE = Path("/workspace/manuscript/ppi_null_model_results.json")
N_ITERATIONS = 10000
N_SWITCHES_PER_ITERATION = 500

# ============================================================
# 读取网络
# ============================================================
def load_network():
    """从 CSV 读取 PPI 网络"""
    edges = []
    nodes_set = set()
    with open(EDGES_FILE) as f:
        reader = csv.DictReader(f)
        for row in reader:
            a, b = row["preferredName_A"], row["preferredName_B"]
            edges.append((a, b))
            nodes_set.add(a)
            nodes_set.add(b)
    nodes = sorted(nodes_set)
    print(f"Loaded network: {len(nodes)} nodes, {len(edges)} edges")
    return nodes, edges


# ============================================================
# 拓扑指标计算
# ============================================================
def compute_clustering(nodes, edges):
    """计算全局平均聚类系数"""
    adj = defaultdict(set)
    for a, b in edges:
        adj[a].add(b)
        adj[b].add(a)

    clusts = []
    for n in nodes:
        nb = list(adj[n])
        k = len(nb)
        if k < 2:
            clusts.append(0.0)
        else:
            actual = sum(1 for i in range(k) for j in range(i + 1, k)
                        if nb[j] in adj[nb[i]])
            clusts.append(actual / (k * (k - 1) / 2))
    return np.mean(clusts)


def compute_assortativity(nodes, edges):
    """计算度-度 assortativity 系数"""
    adj = defaultdict(set)
    for a, b in edges:
        adj[a].add(b)
        adj[b].add(a)

    degrees = {n: len(adj[n]) for n in nodes}

    # 通过边列表计算
    if len(edges) == 0:
        return 0.0

    sum_ki, sum_kj = 0.0, 0.0
    sum_ki2, sum_kj2 = 0.0, 0.0
    sum_kikj = 0.0

    for a, b in edges:
        ki, kj = degrees[a], degrees[b]
        sum_ki += ki
        sum_kj += kj
        sum_ki2 += ki * ki
        sum_kj2 += kj * kj
        sum_kikj += ki * kj

    m = len(edges)
    num = sum_kikj - (sum_ki * sum_kj) / m
    den = np.sqrt(sum_ki2 - sum_ki * sum_ki / m) * np.sqrt(sum_kj2 - sum_kj * sum_kj / m)
    return num / den if den > 1e-10 else 0.0


# ============================================================
# Edge-Switching MCMC
# ============================================================
def edge_switch_one_iteration(nodes, edges, n_switches):
    """
    执行一次边交换 MCMC。
    返回：交换后的边列表（保持度分布不变）
    """
    # 构建邻接表
    adj = defaultdict(set)
    for a, b in edges:
        adj[a].add(b)
        adj[b].add(a)

    curr_edges = list(edges)  # 当前边列表

    successful = 0
    for _ in range(n_switches):
        if len(curr_edges) < 2:
            break

        # 随机选择两条不同的边
        idx = random.sample(range(len(curr_edges)), 2)
        (a, b) = curr_edges[idx[0]]
        (c, d) = curr_edges[idx[1]]

        # 确保四个节点不同，避免自环
        if len({a, b, c, d}) < 4:
            continue

        # 尝试交换：(a,b) + (c,d) → (a,d) + (c,b) 或 (a,c) + (b,d)
        # 随机选择一种交换方式
        if random.random() < 0.5:
            new_e1, new_e2 = (a, d), (c, b)
        else:
            new_e1, new_e2 = (a, c), (b, d)

        # 检查新边是否已存在
        if (new_e1[1] in adj[new_e1[0]]) or (new_e2[1] in adj[new_e2[0]]):
            continue

        # 执行交换
        # 从邻接表中移除旧边
        adj[a].remove(b)
        adj[b].remove(a)
        adj[c].remove(d)
        adj[d].remove(c)

        # 添加新边
        adj[new_e1[0]].add(new_e1[1])
        adj[new_e1[1]].add(new_e1[0])
        adj[new_e2[0]].add(new_e2[1])
        adj[new_e2[1]].add(new_e2[0])

        # 更新边列表
        curr_edges[idx[0]] = (new_e1[0], new_e1[1])
        curr_edges[idx[1]] = (new_e2[0], new_e2[1])
        successful += 1

    return curr_edges


# ============================================================
# 主流程
# ============================================================
def main():
    print("=" * 60)
    print("PPI Null Model — Edge-Switching MCMC")
    print(f"  n_iterations = {N_ITERATIONS}")
    print(f"  n_switches_per_iteration = {N_SWITCHES_PER_ITERATION}")
    print(f"  random seed = 42")
    print("=" * 60)

    # 加载网络
    nodes, edges = load_network()
    degrees = [len(set(e[0] for e in edges if e[0] == n or e[1] == n)) for n in nodes]
    # 正确计算度
    adj_obs = defaultdict(set)
    for a, b in edges:
        adj_obs[a].add(b)
        adj_obs[b].add(a)
    degrees = sorted([len(adj_obs[n]) for n in nodes], reverse=True)
    avg_degree = np.mean(degrees)

    # 计算观测值
    obs_clustering = compute_clustering(nodes, edges)
    obs_assortativity = compute_assortativity(nodes, edges)
    density = 2 * len(edges) / (len(nodes) * (len(nodes) - 1))

    print(f"\nObserved network:")
    print(f"  Nodes: {len(nodes)}")
    print(f"  Edges: {len(edges)}")
    print(f"  Avg degree: {avg_degree:.2f}")
    print(f"  Density: {density:.4f}")
    print(f"  Clustering: {obs_clustering:.6f}")
    print(f"  Assortativity: {obs_assortativity:.6f}")
    print(f"  Degrees: {degrees}")

    # 缺失基因（19个输入基因中不在网络中的）
    all_input = {"ACACA", "ADIPOQ", "AKT1", "BCL2", "CASP3", "CRP", "FASN", "GCK",
                 "IL1B", "IL6", "LDLR", "NFE2L2", "PPARA", "PPARG", "SCD", "SOD2",
                 "SREBF1", "TNF", "TP53"}
    missing = sorted(all_input - set(nodes))
    print(f"  Missing from network: {missing}")

    # MCMC
    print(f"\nRunning edge-switching MCMC ({N_ITERATIONS} iterations × {N_SWITCHES_PER_ITERATION} switches)...")
    clustering_samples = []
    assortativity_samples = []

    for i in range(N_ITERATIONS):
        switched_edges = edge_switch_one_iteration(nodes, edges, N_SWITCHES_PER_ITERATION)
        c = compute_clustering(nodes, switched_edges)
        a = compute_assortativity(nodes, switched_edges)
        clustering_samples.append(c)
        assortativity_samples.append(a)

        if (i + 1) % 1000 == 0:
            print(f"  Progress: {i + 1}/{N_ITERATIONS}")

    clustering_mean = np.mean(clustering_samples)
    clustering_sd = np.std(clustering_samples)
    clustering_95ci_low = np.percentile(clustering_samples, 2.5)
    clustering_95ci_high = np.percentile(clustering_samples, 97.5)
    clustering_p = sum(1 for c in clustering_samples if c >= obs_clustering) / N_ITERATIONS

    assortativity_mean = np.mean(assortativity_samples)
    assortativity_sd = np.std(assortativity_samples)
    assortativity_95ci_low = np.percentile(assortativity_samples, 2.5)
    assortativity_95ci_high = np.percentile(assortativity_samples, 97.5)
    assortativity_p = sum(1 for a in assortativity_samples if a <= obs_assortativity) / N_ITERATIONS

    print(f"\nNull model results:")
    print(f"  Clustering: observed={obs_clustering:.6f}, null_mean={clustering_mean:.6f}±{clustering_sd:.6f}, p={clustering_p:.4f}")
    print(f"  Assortativity: observed={obs_assortativity:.6f}, null_mean={assortativity_mean:.6f}±{assortativity_sd:.6f}, p={assortativity_p:.4f}")

    # 保存结果
    results = {
        "date": datetime.now().isoformat(),
        "method": "edge-switching (MCMC)",
        "n_iterations": N_ITERATIONS,
        "n_switches_per_iteration": N_SWITCHES_PER_ITERATION,
        "random_seed": 42,
        "observed": {
            "nodes": len(nodes),
            "edges": len(edges),
            "avg_degree": round(avg_degree, 2),
            "clustering": round(obs_clustering, 6),
            "density": round(density, 4),
            "assortativity": round(obs_assortativity, 6),
            "degrees": degrees,
            "isolated": [],
            "missing_from_network": missing
        },
        "degree_preserved_random": {
            "n_iterations": N_ITERATIONS,
            "n_switches_per_iteration": N_SWITCHES_PER_ITERATION,
            "method": "edge-switching (MCMC)",
            "clustering_mean": round(clustering_mean, 6),
            "clustering_sd": round(clustering_sd, 6),
            "clustering_95ci_low": round(clustering_95ci_low, 6),
            "clustering_95ci_high": round(clustering_95ci_high, 6),
            "clustering_p_value": round(clustering_p, 4),
            "assortativity_mean": round(assortativity_mean, 6),
            "assortativity_sd": round(assortativity_sd, 6),
            "assortativity_95ci_low": round(assortativity_95ci_low, 6),
            "assortativity_95ci_high": round(assortativity_95ci_high, 6),
            "assortativity_p_value": round(assortativity_p, 4)
        }
    }

    with open(OUTPUT_FILE, "w") as f:
        json.dump(results, f, indent=2)

    print(f"\nResults saved to: {OUTPUT_FILE}")
    print("Done.")


if __name__ == "__main__":
    main()