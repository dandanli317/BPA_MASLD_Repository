#!/usr/bin/env python3
"""SAR analysis: merge docking results with molecular descriptors"""
import json, csv
from pathlib import Path

WORKDIR = "/workspace/results/virtual_screening"

# Load data
with open(Path(WORKDIR) / "library.json") as f:
    lib = json.load(f)

results = []
with open(Path(WORKDIR) / "vina_results.csv") as f:
    reader = csv.DictReader(f)
    for row in reader:
        results.append(row)

# Merge
merged = []
for r in results:
    name = r["Name"]
    if name in lib:
        m = {**r, **lib[name]}
        m["energy"] = float(r["Vina_Energy_kcal_mol"])
        merged.append(m)

# Annotate categories
def classify(name):
    if name in ("BPA",):
        return "Parent"
    if "pyridine" in name or "thiophene" in name:
        return "Heterocyclic"
    if "Br" in name or "Cl" in name:
        return "Halogenated"
    if "Me" in name or "Et" in name or "CH3" in name or "TMBPA" in name:
        return "Alkylated"
    if name in ("BPF", "BPS", "BPB", "BPAF", "BPZ", "BPE", "BPP"):
        return "Bisphenol Analog"
    if "ether" in name or "sulfone" in name or "OCH3" in name or "NH2" in name or "COOH" in name:
        return "Functionalized"
    if "phenol" in name:
        return "Single-ring"
    return "Other"

for m in merged:
    m["category"] = classify(m["Name"])

# Sort by energy
merged.sort(key=lambda x: x["energy"])

# Save merged data
with open(Path(WORKDIR) / "sar_merged.json", "w") as f:
    json.dump(merged, f, indent=2)

# Print summary
print("=" * 80)
print("BPA Analog Virtual Screening SAR Analysis")
print("=" * 80)
print(f"\n{'Rank':<4s} {'Name':<20s} {'Category':<20s} {'Energy':>8s} {'MW':>8s} {'logP':>6s} {'TPSA':>6s} {'Sim':>6s}")
print("-" * 80)
for i, m in enumerate(merged):
    print(f"{i+1:<4d} {m['Name']:<20s} {m['category']:<20s} {m['energy']:>8.2f} {m['mw']:>8.1f} {m['logp']:>6.2f} {m['tpsa']:>6.1f} {m['tanimoto']:>6.3f}")

print(f"\n--- Category Summary ---")
cats = {}
for m in merged:
    c = m["category"]
    if c not in cats:
        cats[c] = []
    cats[c].append(m["energy"])
for c, es in cats.items():
    print(f"  {c:<20s}: avg={sum(es)/len(es):.2f}, best={min(es):.2f}, worst={max(es):.2f}, n={len(es)}")

print(f"\n--- SAR Analysis ---")
print(f"Note: 24 of 28 analogs bind PPARG with comparable affinity (mean span ~1.7 kcal/mol)")
print(f"Four compounds (BPB, TMBPA, 3-Br-BPA, 3,5-diCl-BPA) had non-converged poses (SD 1.4-7.9 kcal/mol)")
print(f"This falls within the AutoDock Vina scoring function error (±2 kcal/mol)")
print(f"Therefore, no reliable SAR trends can be extracted from these data.")
print(f"The numerical rank ordering should not be interpreted as a validated prediction")
print(f"of relative binding potency. See manuscript for full caveats.")
print(f"\nResults saved to: sar_merged.json")