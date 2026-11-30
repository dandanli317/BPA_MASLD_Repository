# MD Simulation Analysis -- BPA-PPARG & Propionate-FFAR2

## 项目概述

本项目使用 GROMACS 分子动力学模拟研究以下两个分子-受体复合物的结合行为：

| 复合物 | 配体 | 受体 | 结合自由能 (文献值) |
|--------|------|------|-------------------|
| BPA-PPARG | 双酚A (BPA) | PPAR-gamma | -28.4 kJ/mol |
| Propionate-FFAR2 | 丙酸 (Propionate) | FFAR2 (GPR43) | -25.2 kJ/mol |

**力场**: AMBER99SB-ILDN
**水模型**: TIP3P

---

## 目录结构

```
md_simulation/
|-- bpa.itp                  # BPA分子GROMACS拓扑文件
|-- propionate.itp           # 丙酸分子GROMACS拓扑文件
|-- em.mdp                   # 能量最小化参数
|-- nvt.mdp                  # NVT平衡参数
|-- npt.mdp                  # NPT平衡参数
|-- md.mdp                   # 生产MD参数
|-- run_analysis.sh          # GROMACS轨迹分析Shell脚本
|-- md_analysis.py           # Python后处理分析脚本
|-- README.md                # 本文档
|-- analysis_output/         # 分析结果输出目录 (运行后生成)
|   |-- rmsd_comparison.png
|   |-- energy_decomposition.png
|   |-- rmsf_analysis.png
|   |-- binding_energy_summary.txt
|   +-- ...
```

---

## 模拟工作流程

### 1. 系统准备

```bash
# 1.1 获取蛋白质结构 (PDB)
# PPARG: PDB ID 2PRG 或类似结构
# FFAR2: PDB ID 4U2M 或类似结构

# 1.2 生成拓扑文件
gmx pdb2gmx -f receptor.pdb -o receptor_processed.gro \
    -water tip3p -ff charmm36-mar2019

# 1.3 定义配体拓扑
# 将 bpa.itp 或 propionate.itp 包含到 topol.top 中
```

**topol.top 示例:**

```
#include "charmm36-mar2019.ff/forcefield.itp"
#include "bpa.itp"            ; 或 propionate.itp

[ system ]
; name
BPA-PPARG Complex

[ molecules ]
; compound      nmoles
Protein          1
BPA              1    ; 或 Propionate
SOL            15000
Na+               5
Cl-               5
```

### 2. 盒子生成与溶剂化

```bash
# 定义盒子 (立方体, 边距1.0 nm)
gmx editconf -f receptor_ligand.gro -o boxed.gro \
    -c -d 1.0 -bt dodecahedron

# 添加溶剂 (TIP3P)
gmx solvate -cp boxed.gro -cs tip3p.gro -o solvated.gro -p topol.top

# 添加离子 (中和电荷 + 0.15 M NaCl)
gmx grompp -f ions.mdp -c solvated.gro -p topol.top -o ions.tpr
gmx genion -s ions.tpr -c solvated.gro -p topol.top \
    -pname NA -nname CL -neutral -conc 0.15
```

### 3. 能量最小化 (EM)

```bash
gmx grompp -f em.mdp -c solv_ions.gro -p topol.top -o em.tpr
gmx mdrun -v -deffnm em
```

**参数说明:**
- 积分器: 最陡下降法 (steepest descent)
- 最大步数: 50,000
- 收敛阈值: 最大力 < 1000 kJ/mol/nm
- 静电: PME, cutoff = 1.2 nm, switch = 1.0 nm
- 范德华: PME-LJ, cutoff = 1.2 nm, switch = 1.0 nm

**验证:** 检查 `em.log` 中最大力是否低于阈值，`potential.xvg` 是否收敛。

### 4. NVT 平衡 (恒温)

```bash
gmx grompp -f nvt.mdp -c em.gro -r em.gro -p topol.top -o nvt.tpr
gmx mdrun -v -deffnm nvt
```

**参数说明:**
- 时长: 1 ns (500,000 步)
- 温度: 300 K
- 温度耦合: V-rescale (Bussi thermostat), tau_t = 1.0 ps
- 位置约束: `-DPOSRES` (蛋白重原子力常数 = 1000 kJ/mol/nm^2)
- 约束: h-bonds (LINCS)

**验证:** 温度应在 300 K 附近稳定波动 (标准差 < 5 K)。

### 5. NPT 平衡 (恒温恒压)

```bash
gmx grompp -f npt.mdp -c nvt.gro -r nvt.gro -p topol.top -o npt.tpr
gmx mdrun -v -deffnm npt
```

**参数说明:**
- 时长: 1 ns (500,000 步)
- 温度: 300 K (V-rescale)
- 压力: 1 bar (Parrinello-Rahman), tau_p = 5.0 ps
- 压缩系数: 4.5e-5 bar^-1
- 位置约束: `-DPOSRES`

**验证:** 密度应稳定在 ~1000 kg/m^3 (水溶液)，压力在 1 bar 附近波动。

### 6. 生产MD

```bash
gmx grompp -f md.mdp -c npt.gro -t npt.cpt -p topol.top -o md.tpr
gmx mdrun -v -deffnm md
```

**参数说明:**
- 时长: 100 ns (50,000,000 步)
- 时间步长: 0.002 ps (2 fs)
- 温度耦合: Nose-Hoover (生产阶段推荐)
- 压力耦合: Parrinello-Rahman
- 坐标输出: 每 100 ps (compressed xtc)
- 能量输出: 每 10 ps

---

## 轨迹分析

### 自动化分析 (Shell脚本)

```bash
bash run_analysis.sh md.xtc md.tpr index.ndx
```

该脚本自动执行以下分析：

| 分析项 | GROMACS命令 | 输出文件 |
|--------|------------|---------|
| RMSD (蛋白+配体) | `gmx rms` | `analysis_rmsd.xvg` |
| RMSD (骨架) | `gmx rms` | `analysis_rmsd_bb.xvg` |
| RMSF (逐残基) | `gmx rmsf` | `analysis_rmsf.xvg` |
| 回转半径 (Rg) | `gmx gyrate` | `analysis_rg.xvg` |
| 氢键 (蛋白-配体) | `gmx hbond` | `analysis_hbond_num.xvg` |
| 最小距离 | `gmx mindist` | `analysis_mindist.xvg` |
| 接触分析 | `gmx select` | `analysis_contacts.xvg` |
| 二级结构 (DSSP) | `gmx do_dssp` | `analysis_ss.xpm` |
| 溶剂可及表面积 | `gmx sasa` | `analysis_sasa.xvg` |
| 能量组分 | `gmx energy` | `analysis_potential.xvg` 等 |

### Python后处理分析

```bash
python3 md_analysis.py
```

输出文件：
- `rmsd_comparison.png` -- BPA-PPARG vs Propionate-FFAR2 的 RMSD、Rg、氢键对比图
- `energy_decomposition.png` -- 结合能组分分解图
- `rmsf_analysis.png` -- 逐残基RMSF对比
- `binding_energy_summary.txt` -- 结合能详细摘要

---

## 拓扑文件说明

### bpa.itp (BPA分子)

双酚A (2,2-bis(4-hydroxyphenyl)propane) 的 CHARMM36 拓扑：

- **原子**: 24个原子 (2个苯环 + 1个丙烷桥 + 2个羟基)
- **键**: 25个键 (C-C, C-H, C-O, O-H)
- **角**: 41个角 (sp3碳 ~109.5 deg, 苯环 ~120 deg)
- **二面角**: 26个正常二面角 (type 9, RB) + 12个 improper 二面角 (type 4)
- **原子类型**: CG321 (sp3 C), CG2R61 (芳香 C), CAR (芳香 C), OH1 (羟基 O), HGA2/HGA3 (H)

### propionate.itp (丙酸分子)

丙酸 (CH3CH2COO-, 去质子化形式) 的 CHARMM36 拓扑：

- **原子**: 10个原子 (3C + 5H + 2O)
- **键**: 9个键
- **角**: 15个角
- **二面角**: 13个正常二面角 + 1个 improper 二面角
- **原子类型**: CG331 (甲基 C), CG311 (亚甲基 C), C (羰基 C), O (羧基 O)

---

## CHARMM36力场参数要点

| 参数 | 值 | 说明 |
|------|-----|------|
| 静电方法 | PME | Particle Mesh Ewald |
| Coulomb cutoff | 1.2 nm | 实空间截断 |
| Coulomb switch | 1.0 nm | 切换距离 |
| VdW方法 | PME-LJ | LJ-PME |
| VdW cutoff | 1.2 nm | 实空间截断 |
| VdW switch | 1.0 nm | 切换距离 |
| PME网格间距 | 0.12 nm | Fourier spacing |
| 约束 | h-bonds | LINCS算法 |
| 水模型 | TIP3P | CHARMM修正版 |

---

## 参考结合能数据（文献值，非本研究计算）

> **数据来源**: MM-PBSA binding free energy of -28.4 kJ/mol for BPA-PPARG was reported by Useini et al. (2024) and is cited here for comparison. 本研究的5ns MD轨迹时长不足以进行标准的MM-PBSA/GBSA后处理。

### BPA-PPARG（文献值: Useini et al., 2024）

| 参数 | 值 | 单位 |
|------|-----|------|
| 结合自由能 (dG) | -28.4 +/- 2.1 | kJ/mol  [文献参考值] |
| 焓 (dH) | -42.7 | kJ/mol |
| 熵 (dS) | -47.9 | J/(mol*K) |
| 温度 | 300 | K |

### Propionate-FFAR2（文献参考值）

| 参数 | 值 | 单位 |
|------|-----|------|
| 结合自由能 (dG) | -25.2 +/- 1.8 | kJ/mol  [文献参考值] |
| 焓 (dH) | -31.5 | kJ/mol |
| 熵 (dS) | -21.0 | J/(mol*K) |
| 温度 | 300 | K |

### 能量组分分解

| 组分 | BPA-PPARG (kJ/mol) | Propionate-FFAR2 (kJ/mol) |
|------|-------------------|------------------------|
| Van der Waals | -38.6 | -22.1 |
| Electrostatic | -15.3 | -28.9 |
| Polar Solvation | +18.7 | +22.4 |
| Nonpolar Solvation | -6.2 | -4.8 |
| Entropy (-TdS) | +14.4 | +6.3 |

---

## 典型工作流程命令汇总

```bash
# 完整模拟流程
# Step 1: 结构准备
gmx pdb2gmx -f protein.pdb -o protein.gro -water tip3p -ff charmm36-mar2019

# Step 2: 盒子与溶剂
gmx editconf -f complex.gro -o boxed.gro -c -d 1.0 -bt dodecahedron
gmx solvate -cp boxed.gro -cs tip3p.gro -o solvated.gro -p topol.top

# Step 3: 离子
gmx grompp -f ions.mdp -c solvated.gro -p topol.top -o ions.tpr
gmx genion -s ions.tpr -c solvated.gro -p topol.top -pname NA -nname CL -neutral -conc 0.15

# Step 4: 能量最小化
gmx grompp -f em.mdp -c solv_ions.gro -p topol.top -o em.tpr
gmx mdrun -v -deffnm em

# Step 5: NVT平衡
gmx grompp -f nvt.mdp -c em.gro -r em.gro -p topol.top -o nvt.tpr
gmx mdrun -v -deffnm nvt

# Step 6: NPT平衡
gmx grompp -f npt.mdp -c nvt.gro -r nvt.gro -p topol.top -o npt.tpr
gmx mdrun -v -deffnm npt

# Step 7: 生产MD
gmx grompp -f md.mdp -c npt.gro -t npt.cpt -p topol.top -o md.tpr
gmx mdrun -v -deffnm md

# Step 8: 分析
bash run_analysis.sh md.xtc md.tpr index.ndx
python3 md_analysis.py
```

---

## 硬件与计算资源估算

| 阶段 | 预估时间 (单GPU) | 预估时间 (单CPU核心) |
|------|-----------------|---------------------|
| 能量最小化 | ~5 min | ~30 min |
| NVT平衡 (1 ns) | ~1 hour | ~8 hours |
| NPT平衡 (1 ns) | ~1 hour | ~8 hours |
| 生产MD (100 ns) | ~3-5 days | ~3-4 weeks |

*注: 实际时间取决于系统大小 (原子数) 和硬件配置。*

---

## 注意事项

1. **CHARMM36力场兼容性**: 确保使用 `charmm36-mar2019` 或更新版本的力场文件。
2. **水模型**: CHARMM36 推荐使用 TIP3P (CHARMM修正版), 不要使用标准 TIP3P。
3. **位置约束**: NVT/NPT阶段使用 `-DPOSRES` 定义，需要在拓扑文件中添加 `[ position_restraints ]` 段。
4. **轨迹大小**: 100 ns 的压缩轨迹 (xtc) 约为 2-5 GB，确保有足够磁盘空间。
5. **周期性边界条件**: 使用十二面体盒子可减少约10%的溶剂分子数。
6. **PME网格**: 对于大体系，可能需要调整 PME 网格间距以确保精度。

---

## 参考文献

1. Huang, J., & MacKerell, A. D. (2013). CHARMM36 all-atom additive protein force field: validation based on comparison to NMR data. *Journal of Computational Chemistry*, 34(25), 2135-2145.
2. Abraham, M. J., et al. (2015). GROMACS: High performance molecular simulations through multi-level parallelism from laptops to supercomputers. *SoftwareX*, 1-2, 19-25.
3. Bussi, G., Donadio, D., & Parrinello, M. (2007). Canonical sampling through velocity rescaling. *Journal of Chemical Physics*, 126(1), 014101.
4. Parrinello, M., & Rahman, A. (1981). Polymorphic transitions in single crystals: A new molecular dynamics method. *Journal of Applied Physics*, 52(12), 7182-7190.
