#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Regenerate Figure 4 (docking) with corrected H-bond distances (D-A: 2.81 / 3.80 A)."""
import os, sys, shutil

BASE = r"D:\DSH Desktop\BPA与MASLD"
sys.path.insert(0, os.path.join(BASE, "manuscript"))
import generate_figures as gf

tmp = os.path.join(BASE, "_tmp_fig4")
os.makedirs(tmp, exist_ok=True)
gf.OUTDIR = tmp
gf.generate_figure4()

for d in [os.path.join(BASE, "CBI_submission", "figures"),
          os.path.join(BASE, "TAP_submission", "figures")]:
    shutil.copy2(os.path.join(tmp, "Figure4_Docking_Pose.png"),
                 os.path.join(d, "Figure_4_Docking.png"))
    shutil.copy2(os.path.join(tmp, "Figure4_Docking_Pose.tiff"),
                 os.path.join(d, "Figure_4_Docking.tiff"))
    pdf = os.path.join(tmp, "Figure4_Docking_Pose.pdf")
    if os.path.isfile(pdf):
        shutil.copy2(pdf, os.path.join(d, "Figure_4_Docking.pdf"))
    print(f"Updated: {d}\\Figure_4_Docking.png/.tiff/.pdf")
shutil.rmtree(tmp, ignore_errors=True)
