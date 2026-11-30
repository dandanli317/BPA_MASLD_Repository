# MD Simulation Analysis — BPA-PPARG Binding Study

## 项目概述

本目录包含 BPA-PPARG 分子动力学模拟的**后处理分析脚本**。实际 MD 模拟在 `md_5ns_openmm/` 目录中完成，本目录的 `md_analysis.py` 从真实轨迹数据文件读取并生成可视化图表和摘要。

### 实际模拟参数

| 参数 | 值 | 说明 |
|------|-----|------|
| 软件 | OpenMM 8.x | CPU 平台 |
| 辅助软件 | GROMACS 2021.4 | MDTraj 轨迹处理 |
| 蛋白力场 | Amber14SB | `amber14-all.xml` |
| 配体力场 | GAFF / SMIRNOFF (openff-2.0.0) | BPA 小分子 |
| 水模型 | TIP3P | `amber14/tip3p.xml` |
| Apo 生产模拟 | **3.07 ns NPT** | 50,000 步 × 2 fs |
| Complex 模拟 | **100 ps NVT** | 50,000 步 × 2 fs |
| 温度 | 300 K | LangevinMiddleIntegrator |
| 压力 | 1.0 bar | MonteCarloBarostat (NPT) |
| 时间步长 | 2.0 fs | HBonds 约束 |
| 非键截断 | 1.0 nm | PME |
| 溶剂化 | 1.0 nm padding | 0.15 M NaCl, 中和电荷 |
| 蛋白 PDB | 2PRG | PPARG ligand-binding domain |
| 配体 | BPA (SMILES: CC(C)(c1ccc(O)cc1)c1ccc(O)cc1) | |

> **注意**: 本 README 早期版本描述的是 100 ns GROMACS 标准工作流模板（CHARMM36 力场、GROMACS 命令），与实际运行不符。实际模拟使用 OpenMM + Amber14SB/GAFF，时长为 3.07 ns (apo) + 100 ps (complex)。README 已于 2026-07-23 修正为反映真实状态。

---

## 目录结构

```
md_50ns_package/
|-- md_analysis.py              # Python 后处理分析脚本（读取真实轨迹数据）
|-- README.md                   # 本文档
|-- analysis_output/            # 分析结果输出目录（运行后生成）
|   |-- rmsd_real.png           # RMSD 时间序列（MDTraj vs MDAnalysis 对比）
|   |-- rmsf_real.png           # 逐残基 RMSF
|   |-- rg_real.png             # 回转半径时间序列
|   +-- md_real_summary.txt     # 数据完整性摘要
```

### 数据源文件（位于 `md_5ns_openmm/` 和 `results/md_simulation/`）

| 文件 | 路径 | 说明 |
|------|------|------|
| `rmsd_analysis.csv` | `md_5ns_openmm/` | MDTraj RMSD 时间序列（无 Cα 对齐） |
| `rmsf_per_residue.csv` | `md_5ns_openmm/` | MDTraj 逐残基 Cα RMSF |
| `rg_analysis.csv` | `md_5ns_openmm/` | MDTraj 回转半径（全系统，含溶剂） |
| `md_analysis_results.json` | `results/md_simulation/` | ⚠️ PBC 修正**前**的 MDAnalysis 输出，含成像伪影，**非权威值**；权威值见 `pbc_corrected/md_summary_pbc_corrected.json` |
| `md_integration_summary.json` | `md_5ns_openmm/` | 手稿使用的整合摘要值 |

---

## MDTraj vs MDAnalysis 两套分析流程

本项目使用了两套独立的轨迹分析工具，产生不同数值：

| 指标 | MDTraj (无 Cα 对齐) | MDAnalysis (Cα 对齐) | 手稿采用 |
|------|:------------------:|:-------------------:|:--------:|
| RMSD (backbone) | 16.11 Å | **1.67 Å** | MDAnalysis |
| Rg | 38.58 Å (全系统) | **19.22 Å** (蛋白-only) | MDAnalysis |
| RMSF (core mean) | 5.38 Å | 0.81 Å | MDAnalysis |

**原因**: MDTraj 计算 RMSD 时未进行 Cα 对齐，导致刚体运动叠加到 RMSD 中，数值偏高；Rg 计算在全系统（含溶剂+离子）上执行，而非仅蛋白质原子。MDAnalysis 使用正确的 Cα 对齐和蛋白-only 选择，数值更合理，被手稿采纳为权威值。

> 手稿中明确标注了这一差异，并在 `md_integration_summary.json` 和 `run_md.py` 中添加了说明字段。

---

## 手稿中报告的关键值（MDAnalysis 权威值）

### Apo PPARG (3.07 ns NPT)

| 指标 | 值 | 单位 |
|------|-----|------|
| Backbone RMSD (mean ± std) | 1.67 ± 0.23 | Å |
| Rg (mean ± std) | 19.22 ± 0.08 | Å |
| RMSF (core mean) | 0.81 | Å |
| RMSF (max) | 2.77 (residue 207) | Å |

### BPA-PPARG Complex (100 ps NVT)

| 指标 | 值 | 单位 |
|------|-----|------|
| Backbone RMSD (mean) | 1.12 | Å |
| BPA ligand RMSD (mean) | 1.06 | Å |
| Rg (mean) | 19.40 | Å |
| BPA-protein distance (mean ± std) | 2.2 ± 0.29 | Å |

### 结合自由能 (MM-PBSA, 100 ps 单轨迹)

| 方法 | ΔG (kcal/mol) | ΔG (kJ/mol) | 说明 |
|------|:------------:|:----------:|------|
| MM-GBSA | 0.00 | 0.00 | 接近零，轨迹过短 |
| MM-PBSA | -0.09 | -0.38 | 接近零，轨迹过短 |
| 文献参考值 | -6.79 | -28.4 | Useini et al. (2024), 100 ns 模拟 |

> **局限性声明**: 100 ps complex 轨迹远短于 MM-PBSA 标准要求（通常 ≥ 10 ns），ΔG 接近零不具热力学意义。手稿中明确标注此值为"preliminary structural characterization"，而非定量结合自由能预测。文献值来自 Useini et al. (2024) 的 100 ns 模拟 [$TRAE_REF](https://doi.org/10.3390/biomolecules14080980)。

---

## 运行分析

```bash
cd md_50ns_package
python3 md_analysis.py
```

输出文件（生成于 `analysis_output/`）：
- `rmsd_real.png` — MDTraj vs MDAnalysis RMSD 对比图
- `rmsf_real.png` — 逐残基 RMSF（结合口袋螺旋高亮）
- `rg_real.png` — 回转半径时间序列
- `md_real_summary.txt` — 数据完整性摘要

---

## 数据完整性声明

本目录中的 `md_analysis.py` 已于 2026-07-23 完全重写：
- 移除了所有 `np.random` 模拟数据生成函数
- 移除了 Propionate-FFAR2 系统（不在手稿范围内）
- 所有数据均从真实轨迹文件读取
- 无任何模拟数据、虚拟数据或替代数据

---

## 参考文献

1. Eastman, P., et al. (2023). OpenMM 8: Molecular dynamics for everyone. *Journal of Chemical Theory and Computation*, 19(20), 7218-7227.
2. McGibbon, R. T., et al. (2015). MDTraj: A modern open library for the analysis of molecular dynamics trajectories. *Biophysical Journal*, 109(8), 1528-1532.
3. Michaud-Agrawal, N., et al. (2011). MDAnalysis: A toolkit for the analysis of molecular dynamics simulations. *Journal of Computational Chemistry*, 32(10), 2319-2327.
4. Useini, L., et al. (2024). Molecular dynamics and docking investigation of bisphenol A binding to PPARγ. *Biomolecules*, 14(8), 980.
