#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""62_add_acpype_version.py — record the ACPYPE version in the supplementary note."""
import os
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                    "..", "..", ".."))
SUPP = [os.path.join(BASE, "CBI_submission", "supplementary", "supplementary_materials.html"),
        os.path.join(BASE, "TAP_submission", "supplementary", "supplementary_materials.html")]

OLD = "with ACPYPE (AnteChamber PYthon Parser interfacE) using the GAFF2 parameter set"
NEW = ("with ACPYPE v. 2023.10.27 (AnteChamber PYthon Parser interfacE) using the GAFF2 "
       "parameter set")

for p in SUPP:
    h = open(p, encoding="utf-8").read()
    n = h.count(OLD)
    print("%-34s occurrences: %d" % (os.path.basename(os.path.dirname(p)), n))
    assert n == 1, os.path.relpath(p, BASE)
    open(p, "w", encoding="utf-8", newline="").write(h.replace(OLD, NEW))
    print("   version added")

# verification: the note must carry the version
V = os.path.join(BASE, "CBI_submission", "scripts", "figure_audit",
                 "35_verify_final_state.py")
v = open(V, encoding="utf-8").read()
ANCHOR = 'check("no fabricated -6.79 kcal/mol value", "6.79" not in sp)'
assert v.count(ANCHOR) == 1
v = v.replace(ANCHOR, ANCHOR + '\n'
              'check("ACPYPE version recorded", "ACPYPE v. 2023.10.27" in sp)')
open(V, "w", encoding="utf-8", newline="").write(v)
print("verification check added")
