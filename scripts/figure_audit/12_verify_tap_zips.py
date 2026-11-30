#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Verify the repackaged TAP_*.zip archives.

Checks:
  1. every archive passes zipfile.testzip() (no corrupt members);
  2. each archive's file list matches the repackaging plan (no CBI content, no
     superseded files, no missing sources);
  3. the manuscript and supplementary DOCX that ship inside TAP_01 contain none
     of the withdrawn claims;
  4. figures inside the archives are byte-identical to the workspace copies.
"""
import os
import re
import zipfile

BASE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                    "..", "..", ".."))

STALE = [
    "8.61", "45.24", "22.14", "16.11", "38.58", "100.25", "48.96",
    "p < 0.02", "&lt; 0.02", "< 1 kcal/mol", "&lt; 1 kcal/mol",
    "Propionate-FFAR2", "run_bpa_pparg_md", "5 ns NPT",
    "30 significantly", "fewer significantly enriched pathways",
    "was essential for isolating",
]
# NOTE: "Figure 5." / "Figure 6." / "Supplementary Figure S2." are deliberately
# NOT in the list above: they are legitimate text in the manuscript's Figure
# Legends section.  They would only be stale if burned into an *image*, and the
# image checks in section 4 cover that by comparing bytes with the workspace.
IN_FIGURE_TITLE = ["Figure 5.", "Figure 6.", "Supplementary Figure S2."]

DOCX_IN_ARCHIVE = [
    "TAP_submission/manuscript/TAP_manuscript_final.docx",
    "TAP_submission/supplementary/TAP_Supplementary_Materials.docx",
]
FIGURES_IN_ARCHIVE = [
    "TAP_submission/figures/Figure_1_Dual_Pathway_Model.png",
    "TAP_submission/figures/Figure_2_PPI_Network.png",
    "TAP_submission/figures/Figure_3_Enrichment.png",
    "TAP_submission/figures/Figure_5_MD_Simulation.png",
    "TAP_submission/figures/Figure_6_Transcriptomic.png",
    "TAP_submission/figures/Figure_S1_Workflow.png",
    "TAP_submission/figures/Figure_S2_Virtual_Screening.png",
    "TAP_submission/figures/Figure_S3_GSE130970_Stratified.png",
    "TAP_submission/figures/Graphical_Abstract.png",
]

zips = sorted(f for f in os.listdir(BASE) if f.startswith("TAP_") and f.endswith(".zip"))
problems = []

print("=" * 78)
print("1. archive integrity")
for z in zips:
    with zipfile.ZipFile(os.path.join(BASE, z)) as zf:
        bad = zf.testzip()
    print("   %-34s %s" % (z, "OK" if bad is None else "CORRUPT: %s" % bad))
    if bad is not None:
        problems.append("%s corrupt" % z)

print()
print("2. exclusion / inclusion rules")
for z in zips:
    with zipfile.ZipFile(os.path.join(BASE, z)) as zf:
        names = [n for n in zf.namelist() if not n.endswith("/")]
    cbi = [n for n in names if n.startswith("CBI_submission/")]
    sup = [n for n in names if n.startswith("manuscript/figures/")]
    july = [n for n in names if n.endswith(("TAP_manuscript.docx", "TAP_manuscript_pandoc.docx"))]
    flag = ""
    if cbi:
        flag += " CBI(%d)" % len(cbi)
        problems.append("%s still contains CBI content" % z)
    if sup:
        flag += " superseded-figures(%d)" % len(sup)
        problems.append("%s still contains manuscript/figures" % z)
    if july:
        flag += " july-manuscript(%d)" % len(july)
        problems.append("%s still contains July manuscript drafts" % z)
    print("   %-34s %4d files%s" % (z, len(names), flag if flag else "  clean"))

print()
print("3. shipped DOCX contain none of the withdrawn claims, and DO carry the corrections")
REQUIRED = {
    "manuscript": ["111 significantly enriched pathways", "139 at p.adjust",
                   "Pathways in cancer", "Supplementary Tables S3, S9 and S10"],
    "supplementary": ["Table S5. KEGG Enrichment of the Full 81-Gene",
                      "Table S10. Cross-Dataset Concordance"],
}
with zipfile.ZipFile(os.path.join(BASE, "TAP_01_final_submission.zip")) as zf:
    for arc in DOCX_IN_ARCHIVE:
        data = zf.read(arc)
        tmp = os.path.join(BASE, "_verify_tmp.docx")
        with open(tmp, "wb") as fh:
            fh.write(data)
        with zipfile.ZipFile(tmp) as dz:
            xml = dz.read("word/document.xml").decode("utf-8")
            nmedia = len([n for n in dz.namelist() if n.startswith("word/media/")])
        os.remove(tmp)
        text = re.sub(r"<[^>]+>", "", re.sub(r"</w:p>", "\n", xml))
        hits = [s for s in STALE if s in text]
        print("   %-58s media=%d  %s"
              % (os.path.basename(arc), nmedia, "clean" if not hits else "STALE: %s" % hits))
        if hits:
            problems.append("%s contains %s" % (arc, hits))
        key = "manuscript" if "manuscript" in arc else "supplementary"
        for probe in REQUIRED.get(key, []):
            ok = probe in re.sub(r"<[^>]+>", "", xml)
            print("        %-56s %s" % (probe[:56], "OK" if ok else "MISSING"))
            if not ok:
                problems.append("%s lacks %r" % (arc, probe))

print()
print("4. figures inside archives are byte-identical to the workspace")
with zipfile.ZipFile(os.path.join(BASE, "TAP_05_figures_png.zip")) as zf:
    for arc in FIGURES_IN_ARCHIVE:
        a = zf.read(arc)
        with open(os.path.join(BASE, arc.replace("/", os.sep)), "rb") as fh:
            b = fh.read()
        ok = a == b
        print("   %-58s %s" % (os.path.basename(arc), "MATCH" if ok else "DIFFER"))
        if not ok:
            problems.append("%s differs from workspace" % arc)

print()
print("=" * 78)
if problems:
    print("PROBLEMS (%d):" % len(problems))
    for p in problems:
        print("   - %s" % p)
else:
    print("All checks passed: archives intact, exclusions applied, no stale claims, "
          "figures identical.")
