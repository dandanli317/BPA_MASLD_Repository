#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""71_image_format_audit.py -- is the image set actually format-consistent?

Checks, for all 12 delivered figure pairs (PNG + TIFF, in both submission
folders):

  * pixel size and physical print width
  * colour mode / bit depth
  * TIFF compression
  * stored dpi metadata (PNG pHYs and TIFF XResolution)
  * PNG/TIFF byte identity between the CBI and TAP copies
  * whether a sibling PDF exists in the submission folders

Read-only: writes nothing except the printed report.
"""

import os
import sys
import zipfile

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.abspath(os.path.join(HERE, "..", "..", ".."))


def R(*p):
    return os.path.join(BASE, *p)


NAMES = [
    "Figure_1_Dual_Pathway_Model",
    "Figure_2_PPI_Network",
    "Figure_3_Enrichment",
    "Figure_4_Docking",
    "Figure_5_MD_Simulation",
    "Figure_6_Transcriptomic",
    "Figure_S1_Workflow",
    "Figure_S2_Virtual_Screening",
    "Figure_S3_GSE130970_Stratified",
    "Figure_S4_MD_50ns_overview",
    "Figure_S5_MD_apo_control",
    "Graphical_Abstract",
]

CBI = R("CBI_submission", "figures")
TAP = R("TAP_submission", "figures")


def dpi_png(path):
    with Image.open(path) as im:
        d = im.info.get("dpi")
    return None if d is None else tuple(round(float(v), 1) for v in d)


def tiff_info(path):
    with Image.open(path) as im:
        comp = im.tag_v2.get(259)          # 259 = Compression
        d = im.info.get("dpi")
        d = None if d is None else tuple(round(float(v), 1) for v in d)
        return im.mode, comp, d, im.size


COMP = {1: "none", 5: "LZW", 7: "JPEG", 8: "deflate", 32946: "deflate"}

print("=" * 118)
print("%-32s %-12s %-5s %-9s %-11s %-12s %-7s %-9s %-6s"
      % ("figure", "png px", "mode", "png dpi", "tiff mode/cmp", "tiff px",
         "tiff dpi", "width cm", "same"))
print("=" * 118)
rows = []
for n in NAMES:
    png = os.path.join(CBI, n + ".png")
    tif = os.path.join(CBI, n + ".tiff")
    with Image.open(png) as im:
        png_px, png_mode = im.size, im.mode
    mode, comp, tdpi, tpx = tiff_info(tif)
    pdpi = dpi_png(png)
    # physical width from the TIFF resolution metadata
    wcm = tpx[0] / (tdpi[0] if tdpi else 300) * 2.54
    same = open(png, "rb").read() == open(os.path.join(TAP, n + ".png"), "rb").read() and \
        open(tif, "rb").read() == open(os.path.join(TAP, n + ".tiff"), "rb").read()
    rows.append((n, png_px, png_mode, pdpi, mode, comp, tpx, tdpi, wcm, same))
    print("%-32s %-12s %-5s %-9s %-11s %-12s %-7s %-9s %-6s"
          % (n, "%dx%d" % png_px, png_mode,
             "%g" % pdpi[0] if pdpi else "-",
             "%s/%s" % (mode, COMP.get(comp, comp)),
             "%dx%d" % tpx,
             "%g" % tdpi[0] if tdpi else "-",
             "%.1f" % wcm, same))
print("=" * 118)

print("\nsummary")
print("  png colour modes  :", sorted({r[2] for r in rows}))
print("  tiff colour modes :", sorted({r[4] for r in rows}))
print("  tiff compression  :", sorted({COMP.get(r[5], r[5]) for r in rows}))
print("  png dpi values    :", sorted({round(r[3][0]) for r in rows if r[3]}))
print("  tiff dpi range    : %.0f - %.0f"
      % (min(r[7][0] for r in rows if r[7]), max(r[7][0] for r in rows if r[7])))
print("  print width range : %.1f - %.1f cm"
      % (min(r[8] for r in rows), max(r[8] for r in rows)))
print("  CBI == TAP        :", all(r[9] for r in rows))

# aspect ratios, to show which figures are portrait vs landscape
print("\naspect ratio (w/h)")
for n in NAMES:
    with Image.open(os.path.join(CBI, n + ".png")) as im:
        w, h = im.size
    print("  %-32s %.2f" % (n, w / h))

# are the figures also shipped as PDF inside the TAP archives?
print("\nPDF siblings inside the TAP archives")
for z in sorted(f for f in os.listdir(BASE) if f.startswith("TAP_") and f.endswith(".zip")):
    with zipfile.ZipFile(os.path.join(BASE, z)) as zf:
        pdfs = [n for n in zf.namelist() if n.lower().endswith(".pdf")]
    if pdfs:
        print("  %-36s %d pdf: %s" % (z, len(pdfs), pdfs[:3]))
