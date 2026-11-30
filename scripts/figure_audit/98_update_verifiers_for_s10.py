# -*- coding: utf-8 -*-
"""98_update_verifiers_for_s10.py -- refresh the two verification expectations
that still assume the old supplementary numbering (Tables S1-S8)."""

import io
import os
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))))


def R(*p):
    return os.path.join(BASE, *p)


def patch(rel, old, new):
    p = R(*rel.split("/"))
    s = open(p, encoding="utf-8").read()
    if new in s and old not in s:
        print("  already  %s" % os.path.basename(rel))
        return
    n = s.count(old)
    if n != 1:
        print("  WARN %d match(es) in %s: %r" % (n, os.path.basename(rel), old[:60]))
        return
    open(p, "w", encoding="utf-8", newline="").write(s.replace(old, new))
    print("  patched  %s" % os.path.basename(rel))


patch("CBI_submission/scripts/figure_audit/35_verify_final_state.py",
      'check("%s: tables in order S1..S8" % lbl, tabs == ["S%d" % i for i in range(1, 9)], tabs)',
      'check("%s: tables in order S1..S10" % lbl, tabs == ["S%d" % i for i in range(1, 11)], tabs)')

patch("CBI_submission/scripts/figure_audit/35_verify_final_state.py",
      'check("TAP_09 holds 29 files", len(t9) == 29, len(t9))',
      'check("TAP_09 holds 28 files", len(t9) == 28, len(t9))')

patch("CBI_submission/scripts/figure_audit/12_verify_tap_zips.py",
      '"Supplementary Tables S3, S6 and S8"',
      '"Supplementary Tables S3, S9 and S10"')

patch("CBI_submission/scripts/figure_audit/12_verify_tap_zips.py",
      '"Table S8. Cross-Dataset Concordance"',
      '"Table S10. Cross-Dataset Concordance"')
print("done")
