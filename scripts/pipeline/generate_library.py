#!/usr/bin/env python3
# =============================================================================
# BPA 类似物库生成 + 虚拟筛选管道
# =============================================================================
# Date: 2026-07-17
# Purpose: 生成BPA结构类似物，进行PPARG Vina对接筛选，建立SAR关系
# =============================================================================

import os, sys, json, csv
import numpy as np
from rdkit import Chem
from rdkit.Chem import AllChem, Draw, Descriptors, rdMolDescriptors, DataStructs
from rdkit.Chem.Draw import IPythonConsole
from rdkit.Chem import rdFMCS

# ─── 0. 设置 ────────────────────────────────────────────────────────────────
WORKDIR = "/workspace/results/virtual_screening"
os.makedirs(WORKDIR, exist_ok=True)

# BPA SMILES: 4,4'-(propane-2,2-diyl)diphenol
BPA_SMILES = "CC(C)(C1=CC=C(C=C1)O)C2=CC=C(C=C2)O"
bpa_mol = Chem.MolFromSmiles(BPA_SMILES)
bpa_mol = Chem.AddHs(bpa_mol)
AllChem.EmbedMolecule(bpa_mol, randomSeed=42)
AllChem.MMFFOptimizeMolecule(bpa_mol)

# ─── 1. 生成BPA类似物库 ─────────────────────────────────────────────────────
# 策略: 基于已知BPA衍生物文献 + 系统结构修饰
# 包括: 卤代、烷基取代、羟基修饰、苯环替换、桥碳修饰等

analogs = {
    # ── 已知BPA类似物 (文献报道的PPARG配体) ──
    "BPA": "CC(C)(C1=CC=C(C=C1)O)C2=CC=C(C=C2)O",           # 双酚A (parent)
    "BPF": "C1=CC(=CC=C1CC2=CC=C(C=C2)O)O",                 # 双酚F (CH2桥)
    "BPS": "O=S(=O)(C1=CC=C(C=C1)O)C2=CC=C(C=C2)O",         # 双酚S (SO2桥)
    "BPB": "CCC(CC)(C1=CC=C(C=C1)O)C2=CC=C(C=C2)O",         # 双酚B (ethyl+propyl)
    "BPAF": "FC(F)(F)C(C1=CC=C(C=C1)O)(C2=CC=C(C=C2)O)C(F)(F)F",  # 双酚AF (CF3)
    "BPZ": "C1CC1C(C2=CC=C(C=C2)O)(C3=CC=C(C=C3)O)C4CC4",   # 双酚Z (cyclohexyl)
    "BPE": "CC(C1=CC=C(C=C1)O)C2=CC=C(C=C2)O",              # 双酚E (不对称)
    "BPP": "CCCC(C1=CC=C(C=C1)O)C2=CC=C(C=C2)O",            # 双酚P (pentyl)
    
    # ── 卤代BPA衍生物 ──
    "TBBPA": "CC(C)(C1=CC(=C(C(=C1)Br)O)Br)C2=CC(=C(C(=C2)Br)O)Br",  # 四溴双酚A
    "TCBPA": "CC(C)(C1=CC(=C(C(=C1)Cl)O)Cl)C2=CC(=C(C(=C2)Cl)O)Cl",  # 四氯双酚A
    "3-Br-BPA": "CC(C)(C1=CC=C(C=C1)O)C2=CC(=C(C=C2)Br)O",           # 3-溴BPA
    "3-Cl-BPA": "CC(C)(C1=CC=C(C=C1)O)C2=CC(=C(C=C2)Cl)O",           # 3-氯BPA
    "3,5-diBr-BPA": "CC(C)(C1=CC=C(C=C1)O)C2=CC(=C(C(=C2)Br)O)Br",   # 3,5-二溴BPA
    "3,5-diCl-BPA": "CC(C)(C1=CC=C(C=C1)O)C2=CC(=C(C(=C2)Cl)O)Cl",   # 3,5-二氯BPA
    
    # ── 烷基修饰BPA ──
    "TMBPA": "CC(C)(C1=CC(=C(C(=C1)C)O)C)C2=CC(=C(C(=C2)C)O)C",      # 四甲基BPA
    "3-Me-BPA": "CC(C)(C1=CC=C(C=C1)O)C2=CC(=C(C=C2)C)O",            # 3-甲基BPA
    "3-Et-BPA": "CC(C)(C1=CC=C(C=C1)O)C2=CC(=C(C=C2)CC)O",           # 3-乙基BPA
    
    # ── 不对称桥碳修饰 ──
    "BPA-CH3": "CC(C)(C1=CC=C(C=C1)O)C2=CC=C(C=C2)OC",              # 单甲氧基BPA
    "BPA-OCH3-2": "COC1=CC=C(C=C1)C(C)(C)C2=CC=C(C=C2)OC",          # 二甲氧基BPA
    "BPA-NH2": "CC(C)(C1=CC=C(C=C1)O)C2=CC=C(C=C2)N",               # 单氨基BPA
    "BPA-COOH": "CC(C)(C1=CC=C(C=C1)O)C2=CC=C(C=C2)C(=O)O",         # 羧基BPA
    
    # ── 苯环替换 ──
    "BPA-thiophene": "CC(C)(C1=CC=C(C=C1)O)C2=CC=C(S2)O",            # 噻吩替换
    "BPA-pyridine": "CC(C)(C1=CC=C(C=C1)O)C2=CC=NC=C2",              # 吡啶替换
    
    # ── 桥碳修饰 ──
    "BPA-ether": "CC(C)(OC1=CC=C(C=C1)O)C2=CC=C(C=C2)O",             # 醚桥
    "BPA-ketone": "CC(=O)(C1=CC=C(C=C1)O)C2=CC=C(C=C2)O",            # 酮桥
    "BPA-sulfone": "CC(S(=O)(=O)C)(C1=CC=C(C=C1)O)C2=CC=C(C=C2)O",   # 砜桥
    
    # ── 单酚类似物 (对照) ──
    "4-tert-butylphenol": "CC(C)(C)C1=CC=C(C=C1)O",                  # 4-叔丁基苯酚
    "4-nonylphenol": "CCCCCCCCCC1=CC=C(C=C1)O",                      # 4-壬基苯酚
    "4-octylphenol": "CCCCCCCCC1=CC=C(C=C1)O",                       # 4-辛基苯酚
}

print(f"Generated {len(analogs)} BPA analogs")
print(f"Known BPA derivatives: BPA, BPF, BPS, BPB, BPAF, BPZ, BPE, BPP, TBBPA, TCBPA, TMBPA")
print(f"Halogenated: 3-Br-BPA, 3-Cl-BPA, 3,5-diBr-BPA, 3,5-diCl-BPA, TBBPA, TCBPA")
print(f"Alkyl: 3-Me-BPA, 3-Et-BPA")
print(f"Functional: BPA-CH3, BPA-OCH3-2, BPA-NH2, BPA-COOH")
print(f"Ring: BPA-thiophene, BPA-pyridine")
print(f"Bridge: BPA-ether, BPA-ketone, BPA-sulfone")
print(f"Controls: 4-tert-butylphenol, 4-nonylphenol, 4-octylphenol")

# ─── 2. 生成3D构象 + 计算分子描述符 ──────────────────────────────────────────
print("\n[*] Generating 3D conformers and computing descriptors...")

results = {}
for name, smiles in analogs.items():
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        print(f"  [!] {name}: SMILES parse failed")
        continue
    
    mol = Chem.AddHs(mol)
    status = AllChem.EmbedMolecule(mol, randomSeed=42)
    if status != 0:
        print(f"  [!] {name}: embedding failed")
        continue
    
    AllChem.MMFFOptimizeMolecule(mol)
    
    # 计算描述符
    mw = Descriptors.ExactMolWt(mol)
    logp = Descriptors.MolLogP(mol)
    tpsa = rdMolDescriptors.CalcTPSA(mol)
    hbd = rdMolDescriptors.CalcNumHBD(mol)
    hba = rdMolDescriptors.CalcNumHBA(mol)
    rot_bonds = rdMolDescriptors.CalcNumRotatableBonds(mol)
    aromatic_rings = rdMolDescriptors.CalcNumAromaticRings(mol)
    
    # 与BPA的Tanimoto相似度
    fp_bpa = AllChem.GetMorganFingerprintAsBitVect(bpa_mol, 2, nBits=2048)
    fp_analog = AllChem.GetMorganFingerprintAsBitVect(mol, 2, nBits=2048)
    tanimoto = DataStructs.TanimotoSimilarity(fp_bpa, fp_analog)
    
    # 保存SDF
    sdf_path = os.path.join(WORKDIR, f"{name}.sdf")
    writer = Chem.SDWriter(sdf_path)
    writer.write(mol)
    writer.close()
    
    results[name] = {
        "smiles": smiles,
        "mw": round(mw, 2),
        "logp": round(logp, 2),
        "tpsa": round(tpsa, 2),
        "hbd": hbd,
        "hba": hba,
        "rot_bonds": rot_bonds,
        "aromatic_rings": aromatic_rings,
        "tanimoto": round(tanimoto, 3),
        "sdf": sdf_path
    }
    print(f"  [{name}] MW={mw:.1f} logP={logp:.2f} TPSA={tpsa:.1f} Tanimoto={tanimoto:.3f}")

# Save library info
with open(os.path.join(WORKDIR, "library.json"), "w") as f:
    json.dump(results, f, indent=2)

# Save SMILES list
with open(os.path.join(WORKDIR, "library.smi"), "w") as f:
    for name, info in results.items():
        f.write(f"{info['smiles']} {name}\n")

print(f"\n[*] Library saved: {len(results)} compounds")
print(f"    SDF files: {WORKDIR}/*.sdf")
print(f"    Metadata: {WORKDIR}/library.json")
print(f"    SMILES: {WORKDIR}/library.smi")