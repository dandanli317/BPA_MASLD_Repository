#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Regenerate Supplementary Figure S1 (workflow) for the submission folders.

Why this exists
---------------
`manuscript/generate_figures.py::generate_figure1()` writes the workflow
schematic to `manuscript/figures/Figure1_Workflow.png`, but the submission
figure is called `Figure_S1_Workflow.png` and lives in the two submission
folders.  This wrapper calls the (now fixed) generator and publishes the result
under both names/locations, so the delivered figure cannot drift from the
generator again.

The arrow-layout defect that was fixed in the generator is documented in its
docstring; in short, `FancyBboxPatch(boxstyle='round,pad=0.1')` expands each box
by 0.1 units and the original arrow coordinates ignored that, which put two
arrows along the boxes' bottom borders, buried one arrowhead inside a box,
started one arrow inside a different box (a long diagonal across it), and left
one arrow as a 0.2-unit stub.
"""

import importlib.util
import os
import shutil

from PIL import Image

BASE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                    "..", "..", ".."))
GEN = os.path.join(BASE, "manuscript", "generate_figures.py")
TARGET_DIRS = [
    os.path.join(BASE, "CBI_submission", "figures"),
    os.path.join(BASE, "TAP_submission", "figures"),
]


def main():
    spec = importlib.util.spec_from_file_location("gf", GEN)
    gf = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(gf)

    gf.generate_figure1()

    src_png = os.path.join(gf.OUTDIR, "Figure1_Workflow.png")
    if not os.path.exists(src_png):
        raise SystemExit("generator did not produce %s" % src_png)

    img = Image.open(src_png).convert("RGB")
    for d in TARGET_DIRS:
        os.makedirs(d, exist_ok=True)
        img.save(os.path.join(d, "Figure_S1_Workflow.png"))
        img.save(os.path.join(d, "Figure_S1_Workflow.tiff"), compression="tiff_lzw")
        pdf_src = os.path.join(gf.OUTDIR, "Figure1_Workflow.pdf")
        if os.path.isfile(pdf_src):
            shutil.copy2(pdf_src, os.path.join(d, "Figure_S1_Workflow.pdf"))
        print("  wrote %s" % os.path.join(d, "Figure_S1_Workflow.png/.tiff/.pdf"))

    print("Supplementary Figure S1 regenerated with orthogonal edge-to-edge arrows.")


if __name__ == "__main__":
    main()
