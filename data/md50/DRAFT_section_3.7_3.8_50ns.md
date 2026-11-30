# Draft v2 — §2.4 / §3.7 / §3.8 rewritten around the 50 ns BPA–PPARG trajectory

Status: **draft for review, not applied to the manuscript.**
v2 supersedes v1: the production `.mdp` was found at `BPA_GROMACS/run/md.mdp`, so the
protocol below is now read from the files rather than inferred.

---

## 0. The 50 ns run, verified from the input files

| Item | Value | Evidence |
|---|---|---|
| System | PPARG LBD chain A (271 res, 207–477) + BPA + 44 Na⁺ + 39 Cl⁻ + 12 788 TIP3P, 42 902 atoms | `complex.top` `[ molecules ]` |
| Engine | **GROMACS 2026.3** (Windows build) | `complex.top` header |
| Protein force field | **AMBER99SB-ILDN** (`gmx pdb2gmx … -ff amber99sb-ildn -water tip3p -ignh`) | `complex.top` header |
| Ligand | `bpa.itp`, ACPYPE-style per-atom GAFF types, 33 atoms, net charge 0.0 | `run/bpa.itp` |
| Minimisation | steepest descent, 50 000 steps, `emtol` 1000 kJ mol⁻¹ nm⁻¹ | `em.mdp` |
| NVT equilibration | **100 ps**, position restraints (`-DPOSRES`), V-rescale, `gen-vel` 300 K seed 42 | `nvt.mdp` |
| NPT equilibration | **100 ps**, restraints retained, C-rescale barostat | `npt.mdp` |
| Production | **50 ns**, `integrator = md`, dt 2 fs, LINCS on h-bonds | `md.mdp` |
| Electrostatics | **PME**, `rcoulomb = rvdw = 1.0 nm`, `DispCorr = EnerPres` | `md.mdp`; `Coul. recip.` term present in `md.edr` |
| Thermostat | **V-rescale**, `tc-grps = Protein Non-Protein`, `tau_t = 0.1 ps`, 300 K | `md.mdp` |
| Barostat | **C-rescale**, isotropic, `tau_p = 2.0 ps`, 1 bar | `md.mdp` |
| Frames | 5001 × 10 ps (`nstxout-compressed = 5000`) | `md.xtc` |
| Equilibration quality | T 299.99 ± 1.61 K, P 0.53 ± 135 bar, ρ 1023.1 ± 2.4 kg m⁻³, V 428.4 ± 1.0 nm³ | `edr_summary.json` |

**Consequence for the manuscript.** The complex now uses the *same* protein force field
as the apo system (AMBER99SB-ILDN), so the "two different parameter sets" caveat in §2.4
must go, and the ff19SB reference (Tian 2020) becomes uncited → **35 → 34 references**.
Everything else in §2.4 (GROMACS version, cut-offs, thermostat, barostat, equilibrium
lengths) changes too, because it currently describes the 2021.4 apo run.

### Two defects found in `BPA_GROMACS/run/md.mdp`

1. **`nstenergy` is silently commented out.** The line reads

   ```
   nstxout-compressed  = 5000     ; <mojibake>10 ps ... <mojibake>nstenergy           = 5000
   ```

   i.e. the `nstenergy = 5000` directive has been swallowed by the preceding `;`
   comment. GROMACS therefore used its default (every 1000 steps = 2 ps), which is why
   `md.edr` contains 25 001 rows rather than 5001. **This changes nothing
   thermodynamically** — only the energy write frequency — but the file is not what it
   looks like, and it should be fixed before the `.mdp` is deposited.
2. The Chinese comments are GBK-encoded and display as mojibake when read as UTF-8.
   Cosmetic, but the deposited input files should be clean UTF-8 or ASCII.

Also worth recording: `analyze_md.bat` states that **BPA is index group 13 in `md.tpr`**,
which is exactly the group pair (`1 13`) an MM/GBSA run on this system would need.

---

## 1. §2.4 — replacement for the MD methods paragraphs

> All-atom molecular dynamics simulations were run with GROMACS 2026.3 [19]. The
> BPA–PPARG complex was built from the docked structure (PDB: 2PRG, chain A, residues
> 207–477) and described with the AMBER99SB-ILDN force field [21] and the TIP3P water
> model [22]; BPA was parameterised with ACPYPE [25] using the general Amber force field
> [24] with AM1-BCC charges. The system was placed in a rhombic dodecahedron box with
> 1.0 nm padding and neutralised with Na⁺/Cl⁻ ions to a nominal 0.15 M ionic strength.
> Long-range electrostatics were treated with the Particle Mesh Ewald method [20]
> (`rcoulomb = rvdw = 1.0 nm`) with long-range dispersion corrections applied to energy
> and pressure, and bonds to hydrogen were constrained with LINCS, allowing a 2 fs
> timestep. The protocol comprised: (i) energy minimisation (steepest descent, 50 000
> steps); (ii) 100 ps NVT equilibration at 300 K under position restraints on the protein
> (V-rescale thermostat, `tau_t = 0.1 ps`); (iii) 100 ps NPT equilibration at 300 K and
> 1 bar with the restraints retained (C-rescale barostat, `tau_p = 2.0 ps`); and (iv) a
> 50 ns NPT production run at 300 K and 1 bar with frames written every 10 ps. The
> production and equilibration input files are provided in the supplementary materials
> (`em.mdp`, `nvt.mdp`, `npt.mdp`, `md.mdp`, `bpa.itp`, `complex.top`).

**Delete** from the current §2.4:
* the paragraph "Important caveats regarding actual simulation data" in its entirety
  (3.077 ns, 25 h wall clock, one-month workflow, the three limitations (a)/(b)/(c));
* the sentence "Because the two systems were built through separate preparation
  pipelines, they carry different protein parameter sets…";
* every mention of Reaction-Field, and of the 5.0 ns / 50 ns configuration history.

If the apo 3.077 ns run is retained (see §3.8 Option B), it needs its own short Methods
paragraph and the PME-versus-Reaction-Field limitation must stay.

---

## 2. §3.7 — one appended paragraph

Keep the existing text up to and including "Which peripheral site is populated in cells
remains to be established experimentally." **Replace that last sentence** and append:

> **Reconciliation with the crystallographic site.** The 50 ns trajectory resolves much of
> the discrepancy between the docked H11 pose and the crystallographic bisphenol site. BPA
> begins in the H11 sub-pocket with exactly the Thr447/Glu448 hydrogen bonds predicted by
> docking, but after approximately 4 ns it migrates to a second surface region lined by
> Met252, Met256, Leu255, Val277, Glu259, Arg280 and Asn253, where a hydrogen bond to
> Glu259 becomes the dominant interaction (Section 3.8). That second region lies on the
> Ω-loop/H3 face — the same face as the C285-adjacent site occupied by BPA and bisphenol B
> in the co-crystal structures [26]. The two descriptions are therefore not mutually
> exclusive: a single trajectory samples both the docking-predicted H11 site and the
> crystallographic H3/C285 region, with the latter dominating on this timescale. Which
> site is populated in cells, and whether occupancy of either is sufficient to alter
> co-activator recruitment, has to be settled experimentally.

**Consistency fix this exposes:** §3.7 calls the H11 sub-pocket "residues 438–458", while
§3.8 and the RMSF analysis use "434–448". Standardise on **434–448**.

---

## 3. §3.8 — full replacement

### Option A (recommended): 50 ns complex only; apo run → Supplementary Figure S4

**Heading:** `3.8 Molecular Dynamics of the BPA–PPARG Complex`

> The BPA–PPARG complex was simulated for 50 ns in explicit TIP3P solvent at 300 K and
> 1 bar after 100 ps NVT and 100 ps NPT equilibration (GROMACS 2026.3, AMBER99SB-ILDN;
> 5001 frames at 10 ps intervals; Supplementary Table S7). The system was stable
> throughout: the backbone RMSD reached a plateau of 2.26 ± 0.31 Å within approximately
> 3 ns and remained flat across five consecutive 10-ns blocks (2.12, 2.59, 2.29, 2.13 and
> 2.19 Å), the radius of gyration stayed at 19.28 ± 0.15 Å, the solvent-accessible surface
> area at 144.2 ± 2.8 nm², and the secondary-structure content (59.5 % helix, 4.6 % sheet,
> 35.5 % coil) did not change over the run. Temperature (299.99 ± 1.61 K), pressure
> (0.53 ± 135 bar) and density (1023.1 ± 2.4 kg m⁻³) behaved as expected (Figure 5A, C;
> Supplementary Table S7).
>
> Per-residue Cα RMSF averaged 1.08 Å across the ligand-binding domain, the highest value
> (4.14 Å) being at the N-terminus. The ligand-binding helices were uniformly rigid:
> H3 (281–305) 0.82 Å, H5 (340–352) 0.82 Å and H11 (434–448) 0.86 Å, with appreciable
> motion confined to H12 (462–476; 1.60 Å) (Figure 5B). The H11 sub-pocket occupied by the
> docked pose is therefore a structurally well-defined and rigid surface on the 50 ns
> timescale, not a transient feature of a static receptor.
>
> BPA remained in contact with the protein (any heavy-atom pair < 3.5 Å) for 75.3 % of the
> trajectory, with a minimum BPA–protein distance of 2.14 ± 0.30 Å over those frames. The
> trajectory resolves into two distinct contact populations. During the first 4.1 ns the
> ligand occupies the docked H11 site, contacting Gln444 (96.5 % of those frames), Thr447
> (83.6 %), Arg443 (75.7 %), Thr440 (60.6 %) and Glu448 (42.6 %) — reproducing the
> Thr447/Glu448 hydrogen-bond pair predicted by docking. After approximately 4 ns it
> leaves this site and does not return to it. It then associates with a second region
> lined by Met252, Met256, Leu255, Val277, Glu259, Arg280 and Asn253, which accounts for
> 66.6 % of the run; there the persistent interaction is a hydrogen bond to Glu259 (44.2 %
> of frames), followed by Arg280 (19.3 %) and Asn253 (17.6 %). For 24.7 % of the
> trajectory the ligand is fully detached from the protein, chiefly between 4 and 14 ns
> (Figure 5D; Supplementary Figure S4).
>
> Three conclusions follow. First, the receptor is dynamically well behaved and the pocket
> is rigid, so the docking pose is not an artefact of a frozen receptor. Second, the H11
> pose is a genuine locally favourable binding mode — it is reproduced with the predicted
> hydrogen bonds and persists for several nanoseconds — but it is not the dominant state on
> this surface, since the H3/Ω-loop region retains the ligand for most of the remainder of
> the trajectory. Third, repeated complete dissociation implies low affinity, consistent
> with the docking score, with the absence of any structure–activity trend among the 28
> analogues (Section 3.9) and with the micromolar cellular potencies reported for BPA at
> PPARγ. We therefore describe BPA as a weak, multi-site peripheral ligand of PPARG rather
> than as a stable occupant of a single sub-pocket.
>
> Two limitations apply. No binding free energy is derived from this trajectory: a single
> 50 ns run in which the ligand exchanges between two sites and fully dissociates cannot
> support a converged end-state free-energy estimate, so only geometric and occupancy
> quantities are reported. The 100 ns multi-replica MD/MM-GBSA study of experimental
> PPARG–bisphenol complexes [26], which reports total binding free energies of about −20
> to −31 kcal/mol, therefore remains the appropriate thermodynamic reference for bisphenol
> binding to PPARG.

**Moves to the supplement:** the apo 3.077 ns run becomes `Supplementary Figure S4`
(caption: "Control simulation of apo PPARG, 3.077 ns NPT, GROMACS 2021.4/AMBER99SB-ILDN,
Reaction-Field electrostatics; backbone RMSD 1.67 ± 0.23 Å, H11 0.79 Å RMSF. Shorter and
run under a different electrostatic scheme than the 50 ns complex; not directly
comparable."), with a two-sentence mention at the end of §3.8.

### Option B (minimal): keep the apo paragraph, replace only the complex paragraph

Delete only the final "BPA-PPARG Complex (100 ps, NVT ensemble)" paragraph and insert
paragraphs 1–5 above in its place. The PME-versus-Reaction-Field limitation must then stay
in §2.4, and §3.8 must open by saying which system each protocol applies to.

---

## 4. Knock-on edits

| Where | Change |
|---|---|
| Title | unchanged |
| Abstract | replace "a brief MD simulation (apo 3.077 ns; complex 100 ps, qualitative only) was consistent with H11 sub-pocket rigidity" → "a 50 ns simulation showed a rigid H11 sub-pocket but a ligand that exchanges between the H11 site and a second H3/Ω-loop site" |
| Highlights bullet 5 | "Molecular dynamics was consistent with PPARG H11 sub-pocket rigidity" → "50 ns MD: rigid H11 pocket, ligand migrates to a second H3 site" (≤85 chars) |
| Figure 5 | replace with `results_md50/Figure_MD50_manuscript_layout.{png,pdf,tiff}` (A RMSD, B RMSF, C Rg, D min distance with site shading); rewrite the caption |
| New Supplementary Figure S4 | `Figure_MD50_complex_panels` (9 panels) or `Figure_MD50_interactions` (H-bonds + contacts) |
| Table S7A | replace the apo/complex rows with the 50 ns numbers (RMSD 2.26 ± 0.31, Rg 19.28 ± 0.15, SASA 144.2 ± 2.8, Cα RMSF 1.08 / max 4.14 at 243) |
| Table S7B | repopulate from `results_md50/contacts.csv` and `site_contacts.csv` |
| References | ff19SB (Tian 2020) becomes uncited → **35 → 34**, renumber CBI / re-alphabetise TAP / reviewer numbers shift again |
| Supplement inputs | ship `em.mdp`, `nvt.mdp`, `npt.mdp`, `md.mdp`, `bpa.itp`, `complex.top` (replacing the 3.077 ns set) |
| TAP package | identical edits |

---

## 5. Open question

Only one thing is still unverified: **how `bpa.itp` was generated** — ACPYPE output is
clear from the atom-type naming (`MOL0_*`), but the GAFF variant (GAFF vs GAFF2) and the
charge method are not recorded in the file. The sentence in §2.4 above assumes ACPYPE +
GAFF + AM1-BCC, matching the earlier preparation; please confirm, or tell me which command
produced `bpa.itp` and I will word it exactly.
