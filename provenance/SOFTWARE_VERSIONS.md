# Software and versions used for the analyses in this deposit

## Simulation and docking engines

| Tool | Version | Where used |
|---|---|---|
| GROMACS | 2026.3 | 50 ns NPT production of the BPA-PPARG complex (`inputs/md/md.mdp`) |
| GROMACS | 2021.4 | earlier 3.077 ns apo PPARG control (`inputs/md/md_50ns_apo_legacy.mdp`); engine version and integration settings differ, so the two runs are not quantitatively comparable |
| AutoDock Vina | 1.2.7 | BPA-PPARG docking, 28-analogue virtual screening (5 seeds: 42, 123, 456, 789, 1011) |
| AutoDockTools | 1.5.7 | receptor preparation, Gasteiger charges |
| ACPYPE | 2023.10.27 | BPA parameterisation (GAFF2, AM1-BCC charges; `inputs/md/bpa.itp`) |
| AmberTools | tleap / antechamber / sqm | ligand parameterisation and complex assembly |

## Force fields and models

AMBER99SB-ILDN (protein), GAFF2 (BPA), TIP3P (water), AM1-BCC charges, PME
electrostatics (r_coulomb = r_vdw = 1.0 nm), V-rescale thermostat, C-rescale
barostat (50 ns run); Reaction-Field electrostatics for the earlier apo control.

## Analysis environment (Python 3.14.3)

| Package | Version |
|---|---|
| numpy | 2.4.2 |
| pandas | 3.0.1 |
| scipy | 1.17.1 |
| matplotlib | 3.10.8 |
| MDTraj | 1.11.1 (trajectory analysis; `image_molecules()` before C-alpha superposition) |
| MDAnalysis | 2.9.0 |
| panedr | 0.8.0 (reads `md.edr`) |
| RDKit | 2026.3.3 (ligand library, MMFF94 optimisation, descriptors) |
| networkx | 3.6.1 (PPI network, spring layout seed 42) |
| Pillow | 12.1.1 (PNG/TIFF assembly) |
| openpyxl | 3.1.5 (supplementary workbook) |
| gseapy | 1.3.1 (independent validation of the enrichment calls) |

R: enrichR 3.4 and clusterProfiler were used for the KEGG/GO enrichment calls
(`scripts/pipeline/enrichment_analysis.R`,
`scripts/pipeline/enrichment_analysis_clusterProfiler.R`).

Document build: pandoc 3.12.1 (manuscript, supplementary materials, DOCX).

## Web services

CTD batchQuery REST API (BPA C006780 / MASLD MESH:D065626), STRING v12.0 REST API,
Enrichr (maayanlab.cloud), NCBI GEO (GSE135251, GSE130970), RCSB PDB (2PRG).

## Deliberately not deposited

* MM-PBSA / gmx_MMPBSA output: the manuscript reports no free-energy calculation;
  the earlier dry-trajectory run was unusable (BPA 62-68 A from the protein in all
  101 frames) and has been removed from the deposit rather than shipped as a
  misleading result.  It is retained in the working workspace under
  `_archive/deposit_excluded_mmpbsa/`.
* The OpenMM attempt under `scripts/md_openmm/` is kept only for traceability and
  is not the source of any reported number.
