#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Update downstream files with PBC-corrected COMPLEX (100 ps NVT) values."""
import json, os

BASE = r"D:\DSH Desktop\BPA与MASLD"

# 1. JSON summary files (both copies)
for p in [
    os.path.join(BASE, "md_5ns_openmm", "md_integration_summary.json"),
    os.path.join(BASE, "CBI_submission", "supplementary", "md_integration_summary.json"),
]:
    with open(p, encoding="utf-8") as f:
        d = json.load(f)
    d["complex_bpa_pparg"] = {
        "backbone_rmsd_mean": 1.12,
        "backbone_rmsd_std": 0.19,
        "ligand_rmsd_mean": 1.06,
        "ligand_rmsd_std": 0.25,
        "rg_mean": 19.40,
        "rg_std": 0.05,
    }
    d["_pbc_correction_note"] += (" Complex (100 ps NVT) values also PBC-corrected: "
        "backbone RMSD 8.45 -> 1.12 A, ligand RMSD 2.21 -> 1.06 A, Rg 24.02 -> 19.40 A.")
    with open(p, "w", encoding="utf-8") as f:
        json.dump(d, f, indent=2, ensure_ascii=False)
    print(f"Updated JSON: {p}")

# 2. report.txt
rp = os.path.join(BASE, "md_5ns_openmm", "md_integration_report.txt")
with open(rp, encoding="utf-8") as f:
    s = f.read()
s = s.replace("Backbone RMSD:  8.45 Å", "Backbone RMSD:  1.12 Å  (PBC-corrected)")
s = s.replace("Ligand RMSD:    2.21 Å", "Ligand RMSD:    1.06 Å  (PBC-corrected)")
s = s.replace("Rg:             24.02 Å", "Rg:             19.40 Å  (PBC-corrected)")
# remove the old "not PBC-corrected" note (now corrected)
s = s.replace(
    "\nNOTE: Complex-phase values above (RMSD 8.45 Å, Rg 24.02 Å) are from the 100 ps\n"
    "NVT trajectory and have NOT been PBC-corrected; they may contain the same\n"
    "periodic-boundary artifact as the previously-reported apo values.\n", "")
with open(rp, "w", encoding="utf-8") as f:
    f.write(s)
print(f"Updated: {rp}")

# 3. md_real_summary.txt
ms = os.path.join(BASE, "md_50ns_package", "md_real_summary.txt")
with open(ms, encoding="utf-8") as f:
    s = f.read()
s = s.replace("Backbone RMSD: 8.45 Å", "Backbone RMSD: 1.12 Å")
s = s.replace("Ligand RMSD: 2.21 Å", "Ligand RMSD: 1.06 Å")
s = s.replace("Rg: 24.02 Å", "Rg: 19.40 Å")
with open(ms, "w", encoding="utf-8") as f:
    f.write(s)
print(f"Updated: {ms}")

# 4. README.md
rd = os.path.join(BASE, "md_50ns_package", "README.md")
with open(rd, encoding="utf-8") as f:
    s = f.read()
s = s.replace("| Backbone RMSD (mean) | 8.45 | Å |", "| Backbone RMSD (mean) | 1.12 | Å |")
s = s.replace("| BPA ligand RMSD (mean) | 2.21 | Å |", "| BPA ligand RMSD (mean) | 1.06 | Å |")
s = s.replace("| Rg (mean) | 24.02 | Å |", "| Rg (mean) | 19.40 | Å |")
with open(rd, "w", encoding="utf-8") as f:
    f.write(s)
print(f"Updated: {rd}")

print("\nDone.")
