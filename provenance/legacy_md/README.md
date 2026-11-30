# Legacy MD material (not part of the reported results)

These files come from the abandoned first MD attempt, which ran a 100 ps NVT trajectory of the
BPA-PPARG complex and a 3.077 ns NPT trajectory of apo PPARG with GROMACS 2021.4, before the 50 ns
production run reported in the paper. They are kept here for provenance only.

**Do not read their numbers as results of this study.** They disagree with the paper by
construction:

| Quantity | legacy files here | the paper (50 ns run) |
|---|---|---|
| Backbone RMSD | 8.61 +/- 1.46 A (apo, 3.07 ns) / 8.45 A (complex, 100 ps) | 2.26 +/- 0.31 A |
| RMSF mean | 5.38 A | 1.08 A |
| Rg | 22.14 A | 19.28 +/- 0.15 A |
| MM-PBSA dG | about 0.00 kcal/mol (80 frames of a 100 ps trajectory) | not calculated |

Why the paper reports none of these: a 100 ps trajectory cannot support an MM-PBSA estimate, the
value it produces (about zero) has no thermodynamic meaning, and the dry-trajectory run left the
ligand 62-68 A from the pocket. The manuscript therefore reports no free-energy calculation at all.

What this folder maps to in the deposit:

| moved here | was at |
|---|---|

The current analysis of the 50 ns run lives in `../../data/md50/`, and the PBC-corrected time series
in `../../data/md_simulation/pbc_corrected/`. Scripts from the legacy stage remain in
`../../scripts/md_gromacs/` and `../../scripts/md_openmm/` but are superseded by
`../../scripts/md50/` and `../../scripts/pipeline/`.
