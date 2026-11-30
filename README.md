# BPA–MASLD project repository

This is the **project repository** referred to in the Data Availability statement of the
manuscript:

> *Bisphenol A Docks at the PPARG Cys285/Ω Pocket in a Ligand-Centred Search Box; the H11
> Sub-Pocket Pose Arises Only from a Mis-Centred Box*

It contains every computational script, the data-processing pipelines, the cached source data and
the analysis results behind Figures 1–6, Figures S1–S5 and Supplementary Tables S1–S10.

**Deposit as released:** 1003 files, 1097.2 MB, built 2026-11-26 from the live workspace.
`MANIFEST.csv` lists every file with its byte size and SHA-256 hash (1001 rows plus itself),
so a reader can verify exactly which files were analysed.

---

## 1. Layout

```
BPA_MASLD_Repository/
├── README.md                  this file
├── MANIFEST.csv               every file: repository_path, bytes, sha256
├── LICENSE                    MIT for code, CC BY 4.0 for data and derived results
├── CITATION.cff               machine-readable citation for this deposit
├── inputs/                    the files that actually ran
│   ├── md/                    em.mdp, nvt.mdp, npt.mdp, md.mdp, bpa.itp, complex.top, posre.itp,
│   │                          mdout_gromacs_used.mdp (GROMACS echo of the parameters),
│   │                          md_50ns_apo_legacy.mdp (the 3.077 ns apo protocol),
│   │                          tleap_complex.in, run_md.bat, analyze_md.bat
│   └── docking/               complex_with_BPA.pdb, BPA_docked_pose.pdb, BPA_gaff.mol2, BPA.frcmod
├── raw/                       primary data as downloaded or computed (unmodified where possible)
│   ├── md/                    complex_50ns.xtc (748.9 MB), complex_50ns.edr, complex_nvt.xtc,
│   │                          apo_md_50ns.xtc
│   └── transcriptomic/        GSE135251 (55.7 MB) and GSE130970 (13.0 MB) expression matrices
├── data/                      analysis results behind every figure and table
│   ├── ctd/                   cached CTD query results
│   ├── string/                PPI network, nodes, edges, degree-preserving null model
│   ├── enrichment/            KEGG/GO results (170 terms, 919 terms, full tables)
│   ├── docking/               Vina outputs, receptor and ligand PDBQT, protocol sweep
│   ├── docking_analysis/      PLIP output, contact distances, ligand RMSD
│   ├── md50/                  trajectory-derived tables, derived.npz (RMSF, contacts, timeline)
│   ├── md_simulation/         GROMACS run inputs/outputs; pbc_corrected/ holds the corrected
│   │                          time series behind Figure 5
│   ├── transcriptomic/        per-cohort differential expression (both methods)
│   ├── transcriptomic_reanalysis/  the post-hoc re-analysis with label vectors and statistics
│   ├── virtual_screening/     28 analogues × 5 seeds (381 files)
│   ├── supplementary_tables/  the CSV behind every supplementary table
│   └── figures_source/        the PNG/TIFF/PDF actually embedded in the manuscript
├── scripts/                   all code, 255 files
│   ├── pipeline/              canonical run order (start here)
│   ├── md_gromacs/, md_openmm/, md50/, pbc_correction/
│   ├── ctd/, string/, transcriptomic/, figures/
│   └── figure_audit/          the audit and verification scripts used while preparing the paper
└── provenance/                software versions, environment capture, query records
```

---

## 2. Where each Data Availability sentence is satisfied

| Statement sentence | Location |
|---|---|
| "All computational scripts" | `scripts/` |
| "data-processing pipelines" | `scripts/pipeline/` (canonical; run order in section 4) |
| "analysis results" | `data/` |
| "MANIFEST.csv listing every file with its size and SHA-256 hash" | `MANIFEST.csv` |
| "CTD gene data … obtained via the CTD batchQuery REST API and are cached in the repository" | `data/ctd/` |
| "STRING PPI network data … obtained via the STRING v12.0 REST API" | `data/string/` |
| "Transcriptomic datasets … publicly available from GEO (GSE135251, GSE130970)" | matrices in `raw/transcriptomic/`, derived tables in `data/transcriptomic/` |
| "The BPA–PPARG docking output" | `data/docking/`, `inputs/docking/` |
| "the 50 ns trajectory with its energy file" | `raw/md/complex_50ns.xtc`, `raw/md/complex_50ns.edr` |
| "the GROMACS input files actually used (em.mdp, nvt.mdp, npt.mdp, md.mdp, bpa.itp, complex.top)" | `inputs/md/` |
| "the label vectors" | `data/transcriptomic_reanalysis/` |
| "the corrected GSE135251 count matrix" | `data/transcriptomic_reanalysis/GSE135251_counts_corrected.csv` |
| "the per-gene statistics behind Tables S3, S9 and S10" | `data/supplementary_tables/Table_S3.csv`, `Table_S9.csv`, `Table_S10.csv` |

---

## 3. Third-party data and their licences

The deposit redistributes only material that may be redistributed; nothing is re-licensed.

| Source | What is included | Terms |
|---|---|---|
| NCBI GEO (GSE135251, GSE130970) | processed expression matrices as downloaded | GEO series are public; processed data are redistributed here for reproducibility with the source series cited in the manuscript |
| CTD (Comparative Toxicogenomics Database) | cached batchQuery result set | public, free for research use; CTD requires citation |
| STRING v12.0 | network, nodes, edges, null model | STRING is released under CC BY 4.0; cite Szklarczyk et al. |
| RCSB PDB (2PRG, 9F7W) | receptor structures as used | public domain |
| PubChem (CID 6623) | BPA structure | public domain |

---

## 4. Reproducing the analysis

`scripts/pipeline/` holds the canonical run order. In outline:

1. `ctd/` — CTD batchQuery → gene intersection → 81-gene pool → curation to 19 genes (Table S1A)
2. `string/` — STRING network, degree-preserving null model, hypergeometric test
3. `enrichment` — KEGG and GO over-representation with Benjamini–Hochberg control
4. `docking` — receptor/ligand preparation, the four protocol settings of Table 1, the BPA docking
5. `md50/` — trajectory analysis: RMSD, RMSF, contacts, hydrogen bonds, site timeline, Table S7C
6. `transcriptomic/` — GEO download, label recovery, Mann–Whitney U with 10,000 permutations
7. `figures/` — every main and supplementary figure at 600 dpi, plus vector PDF

Each script records the software version it expects; `provenance/` captures the environment.

---

## 5. Releasing this deposit

The manuscript's Data Availability statement names this deposit and reserves three fields that are
filled in at acceptance:

- `[Repository DOI to be inserted on acceptance]`
- `[Archive URL to be inserted on acceptance]`
- `[Licence to be inserted on acceptance]`

Release route (decided): a **single Zenodo record** of the complete `BPA_MASLD_Repository_v1.0.0.zip`
(912.3 MB zipped, 1002 entries), which yields one DOI covering every file and keeps the
statement true as written. Zenodo allows 50 GB per record, so the 748.9 MB trajectory needs no
splitting. A GitHub mirror is not used: GitHub rejects individual files above 100 MB, and its
free Git LFS quota (1 GB storage, 1 GB bandwidth per month) would be exhausted by the trajectory
alone; GitHub also issues no DOI.

---

## 6. Versioning

| Version | Date | Files | Size | Note |
|---|---|---|---|---|
| v1.0.0 | 2026-11-26 | 1003 | 1097.2 MB | Deposit accompanying the submitted manuscript |

## Re-analysis added in revision (B-class fixes)

The transcriptomic and virtual-screening analyses were redone in revision. What changed and
where the supporting files live:

- `data/transcriptomic_reanalysis/` holds the Control/NAFLD label vectors recovered from the GEO
  series matrices (`GSE130970_sample_labels.csv`, `GSE135251_sample_labels.csv`), the corrected
  GSE135251 count matrix (`GSE135251_counts_corrected.csv`, 60,011 x 216) in which the ACACA,
  TNF and SOD2 rows were rebuilt from the raw per-sample counts because the deposited matrix had
  taken a sibling or patch Ensembl entry, the per-gene statistics
  (`differential_expression_reanalysis.csv`), the concordance table and the analysis metadata.
- `data/enrichment/curation_sensitivity_kegg.{csv,json}` is the nested-set enrichment (81, 45,
  44, 19 genes) behind Supplementary Table S1E, showing that the lipid and inflammatory themes
  are already present before functional curation.
- `data/virtual_screening/vs_sensitivity.{csv,json}` is the seed-convergence analysis behind
  Supplementary Table S8: 22 of 28 compounds have a seed range <= 1.0 kcal/mol, the converged
  set spans 1.73 kcal/mol, and the TPSA association quoted in Section 3.9 is computed there.
- `data/transcriptomic/GSE130970_NAS_kruskal_BH.csv` adds Benjamini-Hochberg control across the
  19 genes to the NAS-stratified Kruskal-Wallis tests.
- `data/geo_cache/` keeps the two GEO series matrices and the Ensembl mapping used to rebuild the
  three genes, so the label recovery can be reproduced offline.
- `scripts/figure_audit/113-136` are the scripts that produce all of the above.

---

## 7. Two notes on interpretation

**The -6.79 kcal/mol docking score is a docking score.** The validated protocol places BPA at
-6.79 kcal/mol (five seeds: -6.75, -6.79, -6.74, -6.79, -6.79; mean -6.77 +/- 0.02; range -6.74 to
-6.79), read directly from `data/docking_analysis/bpa_validated_protocol.csv`. The literature
MM-PBSA value for BPA-PPARG is -28.4 kJ/mol, which happens to equal -6.79 kcal/mol; the identity is
a coincidence of units and of a weak binder sitting near its free-energy value, not a copied
number. The manuscript cites the MM-PBSA literature range separately and states that no
free-energy calculation was attempted here.

**Legacy MD material is not part of the results.** `provenance/legacy_md/` holds reports from the
abandoned 100 ps / 3.077 ns first attempt. Their numbers (backbone RMSD 8.61 A, RMSF 5.38 A,
MM-PBSA dG about 0.00) disagree with the paper by construction; see the README in that folder for
the mapping and the reasons.

## 8. Trajectory integrity

| File | Bytes | Frames | SHA-256 |
|---|---|---|---|
| `raw/md/complex_50ns.xtc` | 785234688 | 5001 | `010AC2A5D81BC91703E69C260CEC4EB664FE38E4A195065C6C532D69DCEB3778` |
| `raw/md/complex_50ns.edr` | — | — | `4993CFDF817B69222D9CE0FC28FAC75E9955226E6E381218F6D8B99A6E7A5AC3` |

## 9. GitHub mirror

A browsable mirror of this deposit is available on GitHub at
`https://github.com/[account]/[repository]`. It contains every file except
`raw/md/complex_50ns.xtc`: that file is 748.9 MB (785,234,688 bytes, 5001 frames, SHA-256
`010AC2A5D81BC91703E69C260CEC4EB664FE38E4A195065C6C532D69DCEB3778`) and GitHub refuses any single
file above 100 MB, so it ships only in the Zenodo record, which is the authoritative version and the
one cited in the manuscript. `MANIFEST.csv` in both places lists it with that hash; the mirror simply
does not contain the bytes.

If you need the trajectory, take it from the Zenodo record rather than from the mirror.
