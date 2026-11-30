# -*- coding: utf-8 -*-
"""134_update_cover_letter_after_restoration.py

The cover letter's transcriptomic bullet still says the inflammatory axis is not supported by
the larger cohort. With TNF, ACACA and SOD2 restored, the picture is mixed, so the bullet and
the "what we do not claim" paragraph have to match the manuscript.
"""

import io
import os
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

P = r"D:\DSH Desktop\BPA与MASLD\CBI_submission\CBI_Cover_Letter.md"
s = open(P, encoding="utf-8").read()

OLD = ("- **Transcriptomic validation.** GSE135251 (n = 216) shows upregulation of the lipogenic "
       "module (FASN, SCD, GCK, SREBF1, AKT1). The inflammatory axis is not supported by this "
       "larger cohort; the signal seen in GSE130970 (n = 78; 4 controls vs. 74 cases) is reported "
       "as suggestive only, because that cohort is severely imbalanced.")
NEW = ("- **Transcriptomic validation.** GSE135251 (n = 216) shows upregulation of the lipogenic "
       "module (FASN, SCD, ACACA, GCK, SREBF1, AKT1; eleven of the 19 genes survive Benjamini-"
       "Hochberg control). The inflammatory picture in that cohort is mixed rather than uniform, "
       "with TNF up and IL6, IL1B and SOD2 down, and the TNF signal is much smaller than in "
       "GSE130970 (n = 78; 4 controls vs. 74 cases), which is reported as suggestive only because "
       "that cohort is severely imbalanced. Five genes (ACACA, CASP3, FASN, SCD, TNF) are "
       "concordantly significant in both cohorts, and eleven of the 19 are concordant in "
       "direction.")

if NEW in s:
    print("cover letter already updated")
else:
    if s.count(OLD) != 1:
        print("anchor count %d" % s.count(OLD))
    else:
        s = s.replace(OLD, NEW)
        open(P, "w", encoding="utf-8", newline="").write(s)
        print("cover letter bullet updated")

s = open(P, encoding="utf-8").read()
OLD2 = ("we do not present the inflammatory pathway as validated")
NEW2 = ("we do not present the inflammatory pathway as resolved in either direction")
if NEW2 not in s and OLD2 in s:
    s = s.replace(OLD2, NEW2)
    open(P, "w", encoding="utf-8", newline="").write(s)
    print("declaration of limits updated")
