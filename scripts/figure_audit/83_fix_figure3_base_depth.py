# -*- coding: utf-8 -*-
"""83_fix_figure3_base_depth.py -- point script 02 back at the workspace root.

02_fix_figure3_enrichment.py was written when it lived in the workspace root, so
`BASE = dirname(__file__)` resolved correctly.  It now lives in
CBI_submission/scripts/figure_audit/, where the same expression stops at
CBI_submission and every data path breaks (it looked for
CBI_submission/manuscript/supplemental/Table_S2_Full_KEGG.csv).
"""

import io
import os
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))))
P = os.path.join(BASE, "CBI_submission", "scripts", "figure_audit",
                 "02_fix_figure3_enrichment.py")

OLD = ("BASE = os.path.dirname(os.path.abspath(__file__))\n"
       "SUPP_DIR = os.path.join(BASE, 'manuscript', 'supplemental')")
NEW = ("# This generator used to live in the workspace root; it was later moved into\n"
       "# CBI_submission/scripts/figure_audit/, so BASE must walk up four levels to\n"
       "# reach the workspace root again (three would stop at CBI_submission) and the\n"
       "# enrichment tables are also resolved against the July archive, where they\n"
       "# moved when the supplementary tables were renumbered.\n"
       "BASE = os.path.dirname(os.path.dirname(os.path.dirname(\n"
       "    os.path.dirname(os.path.abspath(__file__)))))\n"
       "SUPP_DIR = os.path.join(BASE, 'manuscript', 'supplemental')")

s = open(P, encoding="utf-8").read()
if NEW in s:
    print("already patched")
else:
    n = s.count(OLD)
    if n != 1:
        sys.exit("expected 1 match, found %d" % n)
    open(P, "w", encoding="utf-8", newline="").write(s.replace(OLD, NEW))
    print("patched BASE depth in 02_fix_figure3_enrichment.py")

# show the resulting lines for the record
for i, line in enumerate(open(P, encoding="utf-8").read().splitlines(), 1):
    if 40 <= i <= 55:
        print("%4d %s" % (i, line))
