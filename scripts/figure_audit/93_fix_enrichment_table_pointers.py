# -*- coding: utf-8 -*-
"""93_fix_enrichment_table_pointers.py -- two dangling supplementary-table pointers.

§3.3 says the Benjamini-Hochberg adjusted KEGG values "are tabulated in
Supplementary Table S4", and §3.4 says the adjusted GO values "are given in
Supplementary Table S6".  Neither table holds enrichment output:

    Supplementary Table S4 = Virtual Screening Results - 28 BPA Structural Analogs
    Supplementary Table S6 = Differential Expression of 19 Curated Genes - GSE135251

Both pointers are leftovers from an earlier supplementary numbering.  The 19-gene
enrichment output is plotted in Figure 3A/3B and deposited in full with the
analysis output (already stated in §3.3 for the 81-gene control comparison), so
the two sentences are reworded to point there instead of at the wrong table.
No supplementary table is added or renumbered.
"""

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


FILES = [("CBI", R("CBI_submission", "manuscript", "CBI_manuscript.html")),
         ("TAP", R("TAP_submission", "manuscript", "TAP_manuscript_trimmed.html"))]

EDITS = [
    # §3.3 -- KEGG
    ("the Benjamini–Hochberg adjusted values, which are those plotted in Figure 3A, "
     "are tabulated in Supplementary Table S4.",
     "the Benjamini–Hochberg adjusted values, which are those plotted in Figure 3A, "
     "are provided in full with the deposited analysis output (Data Availability)."),
    # §3.4 -- GO BP
    ("the p-values quoted here are unadjusted and the adjusted values are given in "
     "Supplementary Table S6.",
     "the p-values quoted here are unadjusted; the adjusted values are those plotted "
     "in Figure 3B and are provided in full with the deposited analysis output "
     "(Data Availability)."),
]

ok = True
for label, path in FILES:
    s = open(path, encoding="utf-8").read()
    changed = 0
    for old, new in EDITS:
        if new in s:
            continue
        n = s.count(old)
        if n != 1:
            print("%s: WARN %d match(es) for %r" % (label, n, old[:60]))
            ok = False
            continue
        s = s.replace(old, new)
        changed += 1
    if changed:
        open(path, "w", encoding="utf-8", newline="").write(s)
    print("%s: %d sentence(s) reworded" % (label, changed))

# Chinese translation mirrors the same two sentences
ZH = R("CBI_submission", "manuscript", "CBI_manuscript_zh.md")
z = open(ZH, encoding="utf-8").read()
ZH_EDITS = [
    ("Benjamini–Hochberg 校正值（即图 3A 中所绘制的值）列于补充表 S4。",
     "Benjamini–Hochberg 校正值（即图 3A 中所绘制的值）随分析结果一并完整存档（见数据可用性）。"),
    ("此处所引 p 值为未校正值，校正值见补充表 S6。",
     "此处所引 p 值为未校正值；校正值即图 3B 中所绘制者，并随分析结果一并完整存档（见数据可用性）。"),
]
changed = 0
for old, new in ZH_EDITS:
    if new in z:
        continue
    n = z.count(old)
    if n != 1:
        print("ZH: WARN %d match(es) for %r" % (n, old[:40]))
        ok = False
        continue
    z = z.replace(old, new)
    changed += 1
if changed:
    open(ZH, "w", encoding="utf-8", newline="\n").write(z)
print("ZH: %d sentence(s) reworded" % changed)

print("\nverification: any remaining pointer from §3.3/§3.4 to S4/S6 for p-values?")
s = open(FILES[0][1], encoding="utf-8").read()
for bad in ("are tabulated in Supplementary Table S4",
            "the adjusted values are given in Supplementary Table S6"):
    print("  %-62s present: %s" % (bad[:62], bad in s))
    ok = ok and bad not in s
print("  %-62s present: %s" % ("deposited analysis output (Data Availability)",
                               "deposited analysis output (Data Availability)" in s))
print("\n%s" % ("done" if ok else "INCOMPLETE"))
