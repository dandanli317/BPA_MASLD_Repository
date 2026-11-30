#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Update upstream MD data files with PBC-corrected values."""
import json, os

BASE = r"D:\DSH Desktop\BPA与MASLD"

# ---------------------------------------------------------------------------
# 1. JSON summary files (both copies)
# ---------------------------------------------------------------------------
PBC_NOTE = ("PBC-corrected values: backbone RMSD/Rg/RMSF recomputed with MDTraj "
            "image_molecules (equivalent to gmx trjconv -pbc mol) before C-alpha "
            "superposition. Previous values (RMSD 8.61 A, Rg 22.14 A, RMSF max 45.24 A) "
            "were periodic-boundary imaging artifacts.")

json_paths = [
    os.path.join(BASE, "md_5ns_openmm", "md_integration_summary.json"),
    os.path.join(BASE, "CBI_submission", "supplementary", "md_integration_summary.json"),
]
for p in json_paths:
    with open(p, encoding="utf-8") as f:
        d = json.load(f)
    d["production_apo"] = {
        "backbone_rmsd_mean": 1.67,
        "backbone_rmsd_std": 0.23,
        "rg_mean": 19.22,
        "rg_std": 0.08,
        "rmsf_mean": 0.84,
        "rmsf_core_mean": 0.81,
        "rmsf_core_std": 0.37,
        "rmsf_max": 2.77,
        "rmsf_max_residue": 207,
    }
    # key_pocket_residues_rmsf was a PBC artifact; replace with explanation
    d["key_pocket_residues_rmsf"] = {
        "_note": ("Removed: previous per-residue values (up to 45.24 A) were PBC "
                  "imaging artifacts. After PBC correction no residue exceeds 2.77 A.")
    }
    d["_pbc_correction_note"] = PBC_NOTE
    with open(p, "w", encoding="utf-8") as f:
        json.dump(d, f, indent=2, ensure_ascii=False)
    print(f"Updated JSON: {p}")

# ---------------------------------------------------------------------------
# 2. Text reports (targeted replacements)
# ---------------------------------------------------------------------------
def patch(path, pairs, enc="utf-8"):
    with open(path, encoding=enc) as f:
        s = f.read()
    for old, new in pairs:
        if old not in s:
            print(f"  [WARN] not found in {os.path.basename(path)}: {old[:60]!r}")
        s = s.replace(old, new)
    with open(path, "w", encoding=enc) as f:
        f.write(s)
    print(f"Updated: {path}")

report = os.path.join(BASE, "md_5ns_openmm", "md_integration_report.txt")
patch(report, [
    ("Backbone RMSD:  8.61 ± 1.46 Å", "Backbone RMSD:  1.67 ± 0.23 Å  (PBC-corrected)"),
    ("Rg:             22.14 ± 1.13 Å", "Rg:             19.22 ± 0.08 Å  (PBC-corrected)"),
    ("Core RMSF:      2.31 ± 1.29 Å", "Core RMSF:      0.81 ± 0.37 Å  (PBC-corrected)"),
    ("Max RMSF:       45.24 Å (flexible termini)", "Max RMSF:       2.77 Å (N-terminus, PBC-corrected)"),
])

real = os.path.join(BASE, "md_50ns_package", "md_real_summary.txt")
patch(real, [
    ("Backbone RMSD (Cα-aligned): 8.61 ± 1.46 Å", "Backbone RMSD (Cα-aligned): 1.67 ± 0.23 Å"),
    ("Rg (protein-only): 22.14 ± 1.13 Å", "Rg (protein-only): 19.22 ± 0.08 Å"),
    ("RMSF mean: 5.38 Å", "RMSF mean: 0.84 Å"),
    ("RMSF core mean: 2.31 ± 1.29 Å", "RMSF core mean: 0.81 ± 0.37 Å"),
    ("RMSF max: 45.24 Å", "RMSF max: 2.77 Å"),
])

readme = os.path.join(BASE, "md_50ns_package", "README.md")
patch(readme, [
    ("| RMSD (backbone) | 16.11 Å | **8.61 Å** | MDAnalysis |",
     "| RMSD (backbone) | 16.11 Å | **1.67 Å** | MDAnalysis |"),
    ("| Rg | 38.58 Å (全系统) | **22.14 Å** (蛋白-only) | MDAnalysis |",
     "| Rg | 38.58 Å (全系统) | **19.22 Å** (蛋白-only) | MDAnalysis |"),
    ("| RMSF (core mean) | 5.38 Å | 2.31 Å | MDAnalysis |",
     "| RMSF (core mean) | 5.38 Å | 0.81 Å | MDAnalysis |"),
    ("| Backbone RMSD (mean ± std) | 8.61 ± 1.46 | Å |",
     "| Backbone RMSD (mean ± std) | 1.67 ± 0.23 | Å |"),
    ("| Rg (mean ± std) | 22.14 ± 1.13 | Å |",
     "| Rg (mean ± std) | 19.22 ± 0.08 | Å |"),
    ("| RMSF (core mean) | 2.31 | Å |",
     "| RMSF (core mean) | 0.81 | Å |"),
    ("| RMSF (max) | 45.24 (residue 207) | Å |",
     "| RMSF (max) | 2.77 (residue 207) | Å |"),
])

runmd = os.path.join(BASE, "md_5ns_openmm", "run_md.py")
patch(runmd, [
    ('"rmsd_protein_mean__MDAnalysis_manuscript": 8.61,',
     '"rmsd_protein_mean__MDAnalysis_manuscript": 1.67,  # PBC-corrected'),
    ('"rg_mean__MDAnalysis_manuscript": 22.14,',
     '"rg_mean__MDAnalysis_manuscript": 19.22,  # PBC-corrected'),
])

print("\nAll upstream files updated.")
