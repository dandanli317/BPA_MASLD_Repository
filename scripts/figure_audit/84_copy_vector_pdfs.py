# -*- coding: utf-8 -*-
"""84_copy_vector_pdfs.py -- finish the PDF deliverables.

Script 81 added vector PDF output to every generator, but four generators copy
only the raster files into the submission folders, so the PDFs stayed behind in
their temporary build directories:

  Figure 4  (04_gen_figure4_docking.py)   pdf written to _tmp_fig4/, then deleted
  Figure S1 (09_fix_figureS1_workflow.py) pdf left in the generator's OUTDIR
  Figure 5 / S4 / S5 (69_panel_letter_with_title.py) pdf left in results_md50/

This script teaches those three scripts to publish the PDF alongside the
PNG/TIFF, so a rerun of the pipeline reproduces the complete artwork set.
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


def patch(rel, old, new):
    p = R(*rel.split("/"))
    s = open(p, encoding="utf-8").read()
    if new in s:
        print("  already  %s" % rel)
        return True
    n = s.count(old)
    if n != 1:
        print("  WARN %d match(es) -> %s" % (n, rel))
        return False
    open(p, "w", encoding="utf-8", newline="").write(s.replace(old, new))
    print("  patched  %s" % rel)
    return True


print("1. Figure 4 publishes its PDF before the temp dir is removed")
patch("CBI_submission/scripts/figure_audit/04_gen_figure4_docking.py",
      "    shutil.copy2(os.path.join(tmp, \"Figure4_Docking_Pose.tiff\"),\n"
      "                 os.path.join(d, \"Figure_4_Docking.tiff\"))\n"
      "    print(f\"Updated: {d}\\\\Figure_4_Docking.png/.tiff\")",
      "    shutil.copy2(os.path.join(tmp, \"Figure4_Docking_Pose.tiff\"),\n"
      "                 os.path.join(d, \"Figure_4_Docking.tiff\"))\n"
      "    pdf = os.path.join(tmp, \"Figure4_Docking_Pose.pdf\")\n"
      "    if os.path.isfile(pdf):\n"
      "        shutil.copy2(pdf, os.path.join(d, \"Figure_4_Docking.pdf\"))\n"
      "    print(f\"Updated: {d}\\\\Figure_4_Docking.png/.tiff/.pdf\")")

print("2. Figure S1 publishes its PDF")
patch("CBI_submission/scripts/figure_audit/09_fix_figureS1_workflow.py",
      "        img.save(os.path.join(d, \"Figure_S1_Workflow.tiff\"), compression=\"tiff_lzw\")\n"
      "        print(\"  wrote %s\" % os.path.join(d, \"Figure_S1_Workflow.png/.tiff\"))",
      "        img.save(os.path.join(d, \"Figure_S1_Workflow.tiff\"), compression=\"tiff_lzw\")\n"
      "        pdf_src = os.path.join(gf.OUTDIR, \"Figure1_Workflow.pdf\")\n"
      "        if os.path.isfile(pdf_src):\n"
      "            shutil.copy2(pdf_src, os.path.join(d, \"Figure_S1_Workflow.pdf\"))\n"
      "        print(\"  wrote %s\" % os.path.join(d, \"Figure_S1_Workflow.png/.tiff/.pdf\"))")

print("3. Figure 5 / S4 / S5 publish their PDFs")
patch("CBI_submission/scripts/figure_audit/69_panel_letter_with_title.py",
      "        make_tiff(src, os.path.join(dstdir, name + \".tiff\"), max(300, round(w / 6.7)))\n"
      "        print(\"  %-26s -> %s\" % (name, os.path.relpath(dstdir, BASE)))",
      "        make_tiff(src, os.path.join(dstdir, name + \".tiff\"), max(300, round(w / 6.7)))\n"
      "        pdf_src = os.path.splitext(src)[0] + \".pdf\"\n"
      "        if os.path.isfile(pdf_src):\n"
      "            shutil.copy2(pdf_src, os.path.join(dstdir, name + \".pdf\"))\n"
      "        print(\"  %-26s -> %s\" % (name, os.path.relpath(dstdir, BASE)))")
print("done")
