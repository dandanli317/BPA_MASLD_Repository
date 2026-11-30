#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""108_patch_tap_section35.py -- give the TAP edition the corrected section 3.5 text.

The TAP copy described H11 rigidity as "RMSF < 3.0 A" and carried the same obsolete
100 ps passage, so its anchor differs from the CBI copy.
"""

import io
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

PATH = r"D:\DSH Desktop\BPA与MASLD\TAP_submission\manuscript\TAP_manuscript_trimmed.html"

OLD = ("Preliminary MD simulation of the apo PPARG system (3.077 ns, NPT ensemble, "
       "GROMACS/AMBER99SB-ILDN) showed that the H11 helix core (residues 434\u2013448) "
       "remained structurally rigid (RMSF &lt; 3.0 \u00c5). For the BPA-PPARG complex, only a "
       "100 ps NVT trajectory was available (see Section 2.4 for caveats); the BPA ligand "
       "remained in the vicinity of the docked pose during this brief relaxation period "
       "(ligand RMSD: 1.06 \u00b1 0.25 \u00c5; BPA-protein minimum atom distance: 2.20 \u00b1 "
       "0.29 \u00c5).")

NEW = ("The BPA\u2013PPARG complex was simulated for 50 ns (Section 3.8). The H11 helix core "
       "(residues 434\u2013448) remained structurally rigid (mean C\u03b1 RMSF 0.86 \u00c5), and "
       "BPA began the run in the docked site, where it reproduced the Thr447/Glu448 "
       "hydrogen bonds predicted by docking. It left that site after about 4 ns and "
       "thereafter occupied a second surface region on the H3/\u03a9-loop face, with complete "
       "dissociation for 24.7 % of the run; the docked pose is therefore a locally "
       "favourable but non-exclusive binding mode rather than a stable one. In the apo "
       "control (3.077 ns, NPT ensemble, GROMACS/AMBER99SB-ILDN; Supplementary Figure S5) "
       "the same helix is also rigid (mean RMSF 0.79 \u00c5); that run serves as an apo "
       "reference and is not compared quantitatively with the complex.")

s = open(PATH, encoding="utf-8").read()
assert s.count(OLD) == 1, "anchor not unique: %d" % s.count(OLD)
s = s.replace(OLD, NEW)
open(PATH, "w", encoding="utf-8", newline="").write(s)
print("TAP section 3.5 rewritten")
print("remaining '100 ps NVT trajectory': %d" % s.count("100 ps NVT trajectory"))
