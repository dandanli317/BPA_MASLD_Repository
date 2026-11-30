# STRING PPI 网络查询记录（可验证）

## 查询日期
2026年7月17日（初始手动查询）、2026年7月20日（实时 API 脚本部署并重新查询）

## 数据库信息
- 名称：STRING (Search Tool for the Retrieval of Interacting Genes/Proteins)
- 版本：v12.0
- 网址：https://string-db.org/
- 物种：Homo sapiens (NCBI taxon ID: 9606)
- 引用：Szklarczyk D et al., Nucleic Acids Res. 2023; 51(D1):D638-D646

---

## 输入基因（19个 curated 共享基因）

来自 CTD BPA ∩ MASLD 交集，经功能相关性筛选：
```
ACACA, ADIPOQ, AKT1, BCL2, CASP3, CRP, FASN, GCK,
IL1B, IL6, LDLR, NFE2L2, PPARA, PPARG, SCD, SOD2,
SREBF1, TNF, TP53
```

> **注：** NFE2L2 是 NRF2 在 STRING 数据库中的官方基因符号。脚本中直接使用 NFE2L2 以确保 API 正确映射。

---

## 查询参数

| 参数 | 值 |
|------|-----|
| 数据库版本 | STRING v12.0 |
| 物种 | Homo sapiens (9606) |
| 最小互作分数 | combined_score ≥ 0.4 (medium confidence) |
| 网络类型 | Full STRING network (physical + functional) |
| 互作来源 | Textmining, Experiments, Databases, Co-expression, Neighborhood, Gene Fusion, Co-occurrence |

---

## 查询方式

### 方式1：STRING 网页界面
1. 访问 https://string-db.org/
2. 在 "Multiple proteins" 标签页粘贴19个基因符号（使用 NFE2L2 而非 NRF2）
3. 选择 "Homo sapiens" 作为物种
4. 设置 minimum required interaction score = 0.400
5. 导出网络为 TSV 格式

### 方式2：STRING v12.0 REST API（编程接口，当前使用）
```
POST https://version-12-0.string-db.org/api/tsv/get_string_ids
  identifiers: [19 gene symbols]
  species: 9606

POST https://version-12-0.string-db.org/api/tsv/network
  identifiers: [18 valid STRING IDs]
  species: 9606
  required_score: 400
  caller_identity: [project_identifier]

POST https://version-12-0.string-db.org/api/tsv/ppi_enrichment
  identifiers: [19 valid STRING IDs]
  species: 9606
```

---

## 网络结果（2026-07-20 实时 API 查询）

### 节点统计
- 输入基因数：19
- 网络中节点数：**18**
- 未在网络中的基因（combined_score ≥ 0.4 时无连接）：**LDLR**（仅 1 个基因缺失）

### 边统计
- 总边数：**124**（无向边）
- 平均度：**13.78**
- 网络密度：**0.811**
- 聚类系数：**0.874**
- 网络直径：**2**
- 平均路径长度：**1.190**

### Hub 基因（degree ≥ 10，共 17 个）

| 排名 | 基因 | 度 | 介数中心性 |
|------|------|-----|-----------|
| 1 | AKT1 | 17 | 3.650 |
| 2 | PPARA | 17 | 3.650 |
| 3 | PPARG | 17 | 3.650 |
| 4 | ADIPOQ | 16 | 2.813 |
| 5 | SREBF1 | 16 | 2.927 |
| 6 | TNF | 16 | 2.464 |
| 7 | IL1B | 15 | 1.521 |
| 8 | IL6 | 15 | 1.521 |
| 9 | TP53 | 15 | 1.894 |
| 10 | BCL2 | 14 | 1.579 |
| 11 | CASP3 | 13 | 0.393 |
| 12 | FASN | 12 | 0.799 |
| 13 | NFE2L2 | 12 | 0.091 |
| 14 | SCD | 12 | 1.095 |
| 15 | CRP | 11 | 0.302 |
| 16 | SOD2 | 11 | 0.000 |
| 17 | ACACA | 10 | 0.327 |

### 非 Hub 基因（degree < 10）
| 基因 | 度 |
|------|-----|
| GCK | 9 |

### PPI 富集检验
- 输入节点数：19
- 观察边数：124
- 期望边数：~4
- PPI 富集 p-value：**1.11 × 10⁻¹⁵**

---

## 度保持随机网络 Null Model 结果

| 指标 | 观测值 | 随机均值 ± SD | 95% CI | p-value |
|------|--------|-------------|--------|---------|
| 聚类系数 | 0.874 | 0.857 ± 0.004 | [0.848, 0.866] | **0.0009** |
| 度同配性 | −0.180 | −0.213 ± 0.021 | [−0.254, −0.172] | 0.954 |

- 方法：边交换 MCMC，10,000 次迭代 × 500 次交换，seed = 42

---

## 自动化脚本

### STRING PPI 网络获取脚本
- **路径**: `results/string/fetch_string_network.py`
- **功能**: 通过 STRING v12.0 REST API 实时获取 PPI 网络、拓扑计算、hub 基因识别
- **策略**: 直接调用 STRING API（get_string_ids → network → ppi_enrichment），无 fallback
- **输出**: `string_network_nodes.csv`, `string_network_edges.csv`, `topology_metrics.csv`, `hub_genes.txt`, `string_fetch_metadata.json`
- **运行**: `cd results/string && python3 fetch_string_network.py`

### Null Model 脚本
- **路径**: `results/string/run_null_model.py`
- **功能**: 边交换 MCMC 生成度保持随机网络，计算聚类系数和度同配性的统计显著性
- **运行**: `cd results/string && python3 run_null_model.py`

### 可复现性说明
- 所有数据通过 STRING v12.0 REST API 实时获取，完全可复现
- 基因符号使用官方 STRING 名称（NFE2L2 而非 NRF2）
- API 原始响应缓存到 `cache/` 目录
- Null model 使用固定 seed (42) 确保可复现性

---

## 可重复性声明

所有查询可通过 STRING 公开 API 访问验证。网络数据、拓扑指标和 hub 基因列表均可通过 `fetch_string_network.py` 脚本完全复现。查询参数和数据库版本已记录，以确保结果可追溯。网络数据源自 2026-07-20 实时 API 查询，任何人在任何时候运行脚本都会从 STRING 数据库获取最新网络数据。