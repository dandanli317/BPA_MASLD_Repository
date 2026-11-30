# 50 ns BPA-PPARG complex — figure notes

Data: `BPA-md-50ns/` (md.gro + md.xtc + md.edr + md.tpr + complex.top).
5001 frames x 10 ps = 50.0 ns; 42 902 atoms = protein (271 residues, 207-477)
+ BPA (33 atoms) + 44 Na+ + 39 Cl- + 12 788 waters.
Periodic images removed with `Trajectory.image_molecules()` **before**
superposition (without it the backbone RMSD is 32.6 Å — the protein is split
across the boundary).

Figure_MD50_complex_panels (9 panels)
  A. Backbone RMSD against the first frame: 2.26 ± 0.31 Å, plateau after ~3 ns,
      five consecutive 10 ns blocks 2.12 / 2.59 / 2.29 / 2.13 / 2.19 Å.
  B. Minimum BPA-protein heavy-atom distance. Background shading marks the
      ligand state: orange = the docked H11 pose (site A), blue = the secondary
      association site (site B), white = no contact.
  C. BPA RMSD to the docked pose after protein superposition.
  D. Radius of gyration: 19.28 ± 0.15 Å.
  E. Solvent-accessible surface area: 144.2 ± 2.8 nm².
  F. Per-residue C-alpha RMSF. Helices H3 (281-305), H5 (340-352), H11 (434-448)
      and H12 (462-476) are shaded. H11 mean 0.86 Å, H3 0.82 Å, H5 0.82 Å,
      H12 1.60 Å: the ligand-binding pocket is rigid.
  G. DSSP secondary-structure fractions (helix 59.5 %, sheet 4.6 %, coil 35.5 %),
      stable throughout.
  H. Per-residue contact occupancy, split between the docked pose (site A) and
      the secondary site (site B).
  I. Free-energy landscape on PC1/PC2 (37.1 % / 8.3 % of the variance).

Figure_MD50_manuscript_layout (4 panels) mirrors the layout of the manuscript's
current Figure 5 (A backbone RMSD, B C-alpha RMSF, C Rg, D ligand-protein minimum
distance) and can replace it directly.

Key result: the protein is stable, but the docked H11 pose is **not** maintained.
Site occupancy over 50 ns: H11 pose 8.6 % (0-4.1 ns only), secondary site 66.6 %,
no contact 24.7 %.
