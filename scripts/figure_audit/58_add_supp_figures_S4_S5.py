#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""58_add_supp_figures_S4_S5.py — append Supplementary Figures S4 and S5."""
import os
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                    "..", "..", ".."))
SUPP = [os.path.join(BASE, "CBI_submission", "supplementary", "supplementary_materials.html"),
        os.path.join(BASE, "TAP_submission", "supplementary", "supplementary_materials.html")]

BLOCK = """<!-- ===== Figure S4 ===== -->
<h2>Figure S4. Extended Analysis of the 50 ns BPA-PPARG Trajectory</h2>
<div class="figure">
  <img src="../figures/Figure_S4_MD_50ns_overview.png" alt="Extended MD analysis">
  <p class="fig-cap"><strong>Figure S4.</strong> Full analysis of the 50 ns NPT trajectory of the BPA-PPARG complex. (A) Protein backbone RMSD; the bold line is the running average. (B) Minimum BPA-protein heavy-atom distance; the background marks the ligand state (orange, the docked H11 pose, 0-4.1 ns; blue, the second site on the H3/\u03a9-loop face; unshaded, no contact). (C) BPA RMSD to the docked pose after superposition on the protein backbone. (D) Radius of gyration. (E) Solvent-accessible surface area. (F) Per-residue C\u03b1 RMSF with helices H3, H5, H11 and H12 marked. (G) DSSP secondary-structure fractions. (H) Per-residue contact occupancy split between the docked H11 pose and the second site. (I) Free-energy landscape on the first two principal components (37.1 % and 8.3 % of the variance). Per-residue numeric values are given in Table S7C; the full time series are provided in the supplementary data deposit (<em>derived.npz</em>, <em>site_timeline.npz</em>, <em>contacts.csv</em>, <em>site_contacts.csv</em>, <em>site_hbonds.csv</em>).</p>
</div>

<!-- ===== Figure S5 ===== -->
<h2>Figure S5. Apo PPARG Control Simulation</h2>
<div class="figure">
  <img src="../figures/Figure_S5_MD_apo_control.png" alt="Apo control MD">
  <p class="fig-cap"><strong>Figure S5.</strong> Control simulation of the apo PPARG ligand-binding domain. (A) Backbone RMSD over a 3.077 ns NPT run (GROMACS 2021.4, AMBER99SB-ILDN, Reaction-Field electrostatics). (B) Per-residue C\u03b1 RMSF; the H11 sub-pocket (residues 434-448) is shaded. (C) Radius of gyration. All values are PBC-corrected (MDTraj <em>image_molecules</em> before C\u03b1 superposition). This run predates the 50 ns complex simulation and differs from it in engine version, electrostatic scheme and trajectory length; it is reported only to document the apo state and must not be compared quantitatively with Figure 5 or Table S7A.</p>
</div>

"""

for p in SUPP:
    h = open(p, encoding="utf-8").read()
    if "<h2>Figure S4." in h:
        print("already present:", os.path.relpath(p, BASE))
        continue
    n = h.count("<h2>Data Availability</h2>")
    assert n == 1, n
    h = h.replace("<h2>Data Availability</h2>", BLOCK + "<h2>Data Availability</h2>")
    open(p, "w", encoding="utf-8", newline="").write(h)
    print("appended S4 + S5 to", os.path.relpath(p, BASE))
