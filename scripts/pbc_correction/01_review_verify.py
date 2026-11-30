#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Independent re-verification of key offline-reproducible results."""
import csv, json
from pathlib import Path

ROOT = Path(r"D:\DSH Desktop\BPA与MASLD")
print("=" * 70)
print("1) CTD intersection (BPA ∩ MASLD)")
print("=" * 70)
bpa = set(l.strip() for l in (ROOT/"results/ctd/bpa_genes.txt").read_text().splitlines() if l.strip())
masld = set(l.strip() for l in (ROOT/"results/ctd/masld_genes.txt").read_text().splitlines() if l.strip())
inter = bpa & masld
print(f"bpa_genes={len(bpa)}, masld_genes={len(masld)}, intersection={len(inter)}")
print(f"Intersection == 81? {len(inter)==81}")

# curated 19
cur = [l.strip() for l in (ROOT/"results/ctd/shared_genes.txt").read_text().splitlines() if l.strip()]
in_inter = [g for g in cur if g in inter]
print(f"curated 19: {len(cur)} genes; {len(in_inter)} of them in CTD intersection: {sorted(in_inter)}")
not_in_inter = [g for g in cur if g not in inter]
print(f"11 NOT in CTD intersection: {sorted(not_in_inter)}")

print()
print("=" * 70)
print("2) STRING network topology")
print("=" * 70)
edges = list(csv.DictReader(open(ROOT/"results/string/string_network_edges.csv", encoding="utf-8")))
nodes = list(csv.DictReader(open(ROOT/"results/string/string_network_nodes.csv", encoding="utf-8")))
node_set = set()
for e in edges:
    node_set.add(e["preferredName_A"]); node_set.add(e["preferredName_B"])
deg = {}
for e in edges:
    deg[e["preferredName_A"]] = deg.get(e["preferredName_A"],0)+1
    deg[e["preferredName_B"]] = deg.get(e["preferredName_B"],0)+1
print(f"nodes in edges file={len(node_set)}, nodes file rows={len(nodes)}, edges={len(edges)}")
print(f"degrees: {dict(sorted(deg.items(), key=lambda x:-x[1]))}")
hub = [g for g,d in deg.items() if d>=10]
print(f"hub genes (deg>=10) = {len(hub)}: {sorted(hub)}")
print(f"LDLR present in edges? {'LDLR' in node_set}")

print()
print("=" * 70)
print("3) Virtual screening SAR — multi-seed energy spread")
print("=" * 70)
rows = list(csv.DictReader(open(ROOT/"results/virtual_screening/vina_results_multi_seed.csv", encoding="utf-8")))
means = [(r["Name"], float(r["Mean_Energy_kcal_mol"]), float(r["SD_kcal_mol"])) for r in rows]
means_sorted = sorted(means, key=lambda x: x[1])
print(f"{'Name':<20s}{'Mean':>8s}{'SD':>8s}")
for n,m,s in means_sorted:
    flag = "  <-- large SD" if s > 1.0 else ""
    print(f"{n:<20s}{m:>8.2f}{s:>8.2f}{flag}")
best = means_sorted[0]; worst = means_sorted[-1]
print(f"\nBest={best[0]} {best[1]:.2f}, Worst={worst[0]} {worst[1]:.2f}, range={best[1]-worst[1]:.2f} kcal/mol")
# exclude compounds with SD > 1.0 (failed poses)
stable = [m for m in means_sorted if m[2] <= 1.0]
print(f"Excluding SD>1 compounds (n={len(stable)}): best={stable[0][0]} {stable[0][1]:.2f}, worst={stable[-1][0]} {stable[-1][1]:.2f}, range={stable[0][1]-stable[-1][1]:.2f} kcal/mol")

print()
print("=" * 70)
print("4) Single-seed vina_results.csv outlier check")
print("=" * 70)
rows1 = list(csv.DictReader(open(ROOT/"results/virtual_screening/vina_results.csv", encoding="utf-8")))
for r in rows1:
    e = float(r["Vina_Energy_kcal_mol"])
    if e > 0:
        print(f"POSITIVE energy (failed docking): {r['Name']} = {e} kcal/mol")
print("(done)")

print()
print("=" * 70)
print("5) MM-PBSA delta energy reconciliation")
print("=" * 70)
s = json.load(open(ROOT/"md_5ns_openmm/md_integration_summary.json", encoding="utf-8"))
print(f"md_integration_summary.json: GB={s['binding_energy']['delta_g_gb_kcal_mol']}, PB={s['binding_energy']['delta_g_pb_kcal_mol']}")
rep = (ROOT/"md_5ns_openmm/md_integration_report.txt").read_text(encoding="utf-8")
import re
for line in rep.splitlines():
    if "ΔG" in line or "dG" in line:
        print("report.txt line:", line.strip())
