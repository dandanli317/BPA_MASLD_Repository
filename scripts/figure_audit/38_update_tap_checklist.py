# -*- coding: utf-8 -*-
"""Update the TAP checklist's stale reference-count claim and record this pass."""
import sys, io, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

P = r'TAP_submission/SUBMISSION_CHECKLIST.md'
s = open(P, encoding='utf-8').read()

OLD = '- [x] References: Harvard author-year format, 34 refs, alphabetical'
NEW = '- [x] References: Harvard author-year format, 35 refs, alphabetical (re-sorted 2026-10-21)'
assert s.count(OLD) == 1, s.count(OLD)
s = s.replace(OLD, NEW)

NOTE = """
---

## Reference-Repair Note (2026-10-21)

This pass corrected the following in the TAP manuscript. Every item was verified
against the live files afterwards.

1. **21 of 35 reference DOIs were wrong.** Each entry carried a *different*
   reference's DOI — for example the gmx_MMPBSA paper (J Chem Theory Comput
   2021;17(10):6281–6291) carried the ACPYPE DOI 10.1186/1756-0500-5-367, and the
   ACPYPE entry carried the MDTraj DOI. All 35 DOIs now match the verified CBI set,
   and the DOI sets of the two manuscripts are identical.
2. **The reference list was not alphabetical** despite being Harvard author-year.
   It is now sorted Ahmadian → Younossi.
3. **Two stray numeric citations `[9]`** in §3.7 and the Discussion became
   `(Useini et al., 2024)`; the manuscript now contains zero bracketed numeric
   citations.
4. **A missing MM-PBSA methods paragraph** was added to §2.4, citing gmx_MMPBSA
   (Valdés-Tresanco et al., 2021). The results section previously reported MM-PBSA
   values that no method described.
5. **Supplementary Figure S3 is now cited** in §3.10 and in the Discussion.
6. **A wrong supplementary pointer** ("Tables S4 and S5") was replaced: S4 is the
   virtual-screening table, so it now points to Table S5 (81-gene control) and
   Figure 3A (19-gene enrichment).
7. **Spelling unified to American English** (characterisation, characterised,
   localised, behaviour, centred, stabilise, 6 × signalling).
8. **All DOCX files regenerated** from the HTML sources with pandoc 3.12.1.

Archives: all nine `TAP_*.zip` files were rebuilt afterwards; all 907 entries were
hash-verified as byte-identical to the current workspace files.
"""

if 'Reference-Repair Note (2026-10-21)' not in s:
    s = s.rstrip() + '\n' + NOTE
open(P, 'w', encoding='utf-8', newline='').write(s)
print('updated', P)
print('34 refs remaining:', s.count('34 refs'))
print('note present     :', 'Reference-Repair Note (2026-10-21)' in s)
