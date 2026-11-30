# What the 50 ns run supports, and what it does not

Data: `BPA-md-50ns/` - BPA-PPARG LBD complex (271 residues, 207-477, + BPA),
5001 frames x 10 ps = 50.0 ns, 42 902 atoms.

## 1. The protein is stable and the analysis is converged enough to be quotable

| Observable | Value |
|---|---|
| Backbone RMSD | 2.26 +/- 0.31 A; plateau after ~3 ns; 10 ns blocks 2.12 / 2.59 / 2.29 / 2.13 / 2.19 A |
| Radius of gyration | 19.28 +/- 0.15 A |
| SASA | 144.2 +/- 2.8 nm2 |
| C-alpha RMSF | mean 1.08 A, maximum 4.14 A (residue 243) |
| Helix / sheet / coil | 59.5 % / 4.6 % / 35.5 %, constant over 50 ns |
| Temperature | 299.99 +/- 1.61 K (protein 300.07 +/- 3.93 K) |
| Pressure | 0.53 +/- 135 bar |
| Density | 1023.1 +/- 2.4 kg m-3 |
| Box volume | 428.4 +/- 1.0 nm3 |
| PCA | PC1 37.1 %, PC2 8.3 % |

The thermostat, barostat, density and box all behave correctly, so the
trajectory is production-grade.

## 2. The H11 sub-pocket is rigid - this part of the manuscript is confirmed

C-alpha RMSF by region: H3 (281-305) 0.82 A, H5 (340-352) 0.82 A,
**H11 (434-448) 0.86 A**, H12 (462-476) 1.60 A.  The pocket that the docking
pose occupies does not breathe appreciably over 50 ns.

## 3. The docked H11 pose itself is NOT maintained - this part is not confirmed

| State | Fraction of the run |
|---|---|
| H11 pose (any of 444-451 within 3.5 A) | **8.6 %** - only 0-4.1 ns |
| Secondary site | 66.6 % |
| No contact with the protein | 24.7 % |

Contacts in the docked pose: Gln444 (96.5 % of those frames), Thr447 (83.6 %),
Arg443 (75.7 %), Thr440 (60.6 %), Glu448 (42.6 %) - i.e. exactly the Thr447 /
Glu448 hydrogen-bond pair that docking predicted.

After ~4 ns BPA leaves and is never seen in the H11 pose again.  It associates
instead with a region lined by Met252, Met256, Leu255, Val277, Glu259, Arg280
and Asn253, with a persistent hydrogen bond to **Glu259** (44 % of those
frames), Arg280 (19 %) and Asn253 (18 %).

That secondary region sits on the Omega-loop / H3 face - the same face where the
bisphenol crystal structures place the ligand, adjacent to Cys285.  So the 50 ns
run does not contradict the crystallography: it shows the ligand sampling both
the docking-predicted H11 site and the crystallographic H3/C285 region, with the
latter dominating after the first 4 ns.

Note that the secondary population is heterogeneous: the average minimum
distance to its own contact residues is 18-21 A, i.e. the ligand is not sitting
in one well-defined pocket for the whole of it.  A sub-clustering step would be
needed before that site is described as a single binding mode.

## 4. Binding free energy: not calculated here

MM/GBSA needs GROMACS + gmx_MMPBSA, which are not installed in this workspace.
A ready-to-run input and command are in `mmpbsa/`.  Until that is run, no
binding free energy can be quoted from the 50 ns data, and the -6.79 kcal/mol
figure must not be used (it came from the citation that was retracted and
replaced; the real paper reports about -20 to -31 kcal/mol).

## 5. Answer to "does BPA bind PPARgamma stably?"

On this trajectory: **partly.**  BPA binds, and it stays in contact with the
protein for three quarters of the 50 ns, but it does **not** stay in the single
pose that docking predicted.  It keeps one hydrogen-bonded anchor point in the
docking site and a much longer-lived alternative site on the H3 face, and it
spends about a quarter of the run fully dissociated.

That is the behaviour of a **weak, non-specific, multi-site** ligand, which is
consistent with the docking score (-6.04 kcal/mol, not a free energy) and with
the absence of any structure-activity trend among the 28 analogues.  It is not
consistent with a statement that the docked pose is stable, and any manuscript
text that says so has to be rewritten before this trajectory is mentioned.
