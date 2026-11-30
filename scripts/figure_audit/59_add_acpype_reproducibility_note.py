#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""59_add_acpype_reproducibility_note.py

Adds a text-only reproducibility record for the ligand parameterisation at the end of
the Table S7 block in the supplementary materials. No structural change to the
manuscript.
"""
import os
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                    "..", "..", ".."))
SUPP = [os.path.join(BASE, "CBI_submission", "supplementary", "supplementary_materials.html"),
        os.path.join(BASE, "TAP_submission", "supplementary", "supplementary_materials.html")]

NOTE = """<h4>Ligand parameterization \u2014 reproducible record</h4>
<p class="note">BPA (C<sub>15</sub>H<sub>16</sub>O<sub>2</sub>, net charge 0) was parameterized from the docked heavy-atom pose with ACPYPE (AnteChamber PYthon Parser interfacE) using the GAFF2 parameter set and AM1-BCC charges. The GROMACS-format topology that was actually used is provided in the supplementary materials as <em>bpa.itp</em>, and is reproduced by</p>
<pre style="background:#f6f8fa; border:1px solid #d0d7de; border-radius:4px; padding:8px 10px; font-size:12px; overflow-x:auto;">acpype -i bpa_clean.pdb -b BPA -n 0 -a gaff2 -c bcc -o gmx</pre>
<p class="note">where <em>-i</em> is the ligand PDB (BPA, 19 heavy atoms), <em>-b</em> the residue name written to the topology, <em>-n</em> the net charge, <em>-a gaff2</em> the force field, <em>-c bcc</em> the AM1-BCC charge model (Antechamber/SQM) and <em>-o gmx</em> the output format. The protein topology was generated in parallel with</p>
<pre style="background:#f6f8fa; border:1px solid #d0d7de; border-radius:4px; padding:8px 10px; font-size:12px; overflow-x:auto;">gmx pdb2gmx -f protein.pdb -o protein_processed.gro -water tip3p -ff amber99sb-ildn -ignh</pre>
<p class="note">Three quantities allow the deposited <em>bpa.itp</em> to be checked independently of its header. (i) It contains 33 atoms (C1\u2013C15, O1, O2, H1\u2013H16), i.e. the fully protonated neutral molecule. (ii) The atomic charges sum to 0.000. (iii) Its Lennard-Jones parameters reproduce the GAFF2 values \u2014 sp<sup>3</sup> carbon \u03c3 = 3.37953 \u00c5, \u03b5 = 0.10884 kcal mol<sup>\u22121</sup>, and aliphatic hydrogen \u03c3 = 2.57258 \u00c5, \u03b5 = 0.015614 kcal mol<sup>\u22121</sup> \u2014 which differ from the original GAFF values (3.39967 / 0.1094 and 2.64953 / 0.0157) and therefore confirm that the GAFF2 set, and not GAFF, was applied.</p>

"""

for p in SUPP:
    h = open(p, encoding="utf-8").read()
    if "Ligand parameterization \u2014 reproducible record" in h:
        print("already present:", os.path.relpath(p, BASE))
        continue
    anchor = "<!-- ===== Table S8 ===== -->"
    n = h.count(anchor)
    assert n == 1, n
    h = h.replace(anchor, NOTE + anchor)
    open(p, "w", encoding="utf-8", newline="").write(h)
    print("note inserted into", os.path.relpath(p, BASE))
