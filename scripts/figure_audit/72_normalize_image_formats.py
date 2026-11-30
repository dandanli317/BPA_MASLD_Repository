#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""72_normalize_image_formats.py -- make the deliverable image set uniform.

What the audit (script 71) found
--------------------------------
                                    before                          target
  PNG colour mode      RGB (8) / RGBA (5,6,7,S4,S5,GA)          all RGB
  PNG dpi metadata     present on 5 of 12 figures              all present
  TIFF dpi metadata    1 dpi on Figure 1 and Figure S1 (!)     >= 300 dpi
  TIFF compression     LZW everywhere                            kept
  physical width       17.0 cm (10 figures), GA 11.2 cm          see note
  CBI == TAP copies    identical                                 kept

The two "1 dpi" TIFFs are the real defect: those files were written by PIL
without a dpi argument, so any submission system that reads XResolution reports
1 dpi and flags the figure as unusable even though the pixel data is 4218 px /
2529 px wide.

Policy applied here (pixel data is never resampled)
---------------------------------------------------
  * every figure: PNG and TIFF in RGB, LZW-compressed TIFF;
  * dpi = max(300, round(pixel_width / (17.0 cm / 2.54))) so each figure prints
    17.0 cm wide with the highest honest resolution (Figure 1 -> 630 dpi,
    Figure S1 -> 378 dpi, ...);
  * the Graphical Abstract is exempt from the 17.0 cm rule: Elsevier specifies
    1328 x 531 px as its minimum size, so it keeps 300 dpi (11.2 cm) -- changing
    that would break the journal specification, not improve consistency;
  * both submission folders receive byte-identical files.
"""

import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.abspath(os.path.join(HERE, "..", "..", ".."))


def R(*p):
    return os.path.join(BASE, *p)


FIGDIRS = [R("CBI_submission", "figures"), R("TAP_submission", "figures")]
PRINT_WIDTH_CM = 17.0
GA_WIDTH_CM = None          # keep the journal-specified GA size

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


def flatten_rgb(im):
    """RGB copy with any alpha flattened onto white."""
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        bg = Image.new("RGB", im.size, (255, 255, 255))
        bg.paste(im, mask=im.split()[-1])
        return bg
    return im.convert("RGB")


def target_dpi(name, width_px):
    cm = GA_WIDTH_CM if name == "Graphical_Abstract" else PRINT_WIDTH_CM
    if cm is None:
        return 300
    return max(300, int(round(width_px / (cm / 2.54))))


print("%-32s %-10s %-22s %-8s" % ("figure", "px", "mode  before -> after", "dpi"))
changed = 0
stats = []
for name in NAMES:
    src = os.path.join(FIGDIRS[0], name + ".png")
    with Image.open(src) as im:
        im.load()
        px = im.size
        before = im.mode
        rgb = flatten_rgb(im)
    dpi = target_dpi(name, px[0])

    # write PNG (RGB, dpi metadata) and TIFF (LZW) into both folders
    for d in FIGDIRS:
        png = os.path.join(d, name + ".png")
        tif = os.path.join(d, name + ".tiff")
        rgb.save(png, format="PNG", dpi=(dpi, dpi), optimize=True)
        rgb.save(tif, format="TIFF", compression="tiff_lzw", dpi=(dpi, dpi))
    changed += 1
    stats.append((name, px, before, "RGB", dpi))
    print("%-32s %-10s %-22s %-8d" % (name, "%dx%d" % px, before + " -> RGB", dpi))
    rgb.close()

print("\nchanged %d figures x 2 folders (pixel data untouched, no resampling)" % changed)

print("\nverification")
ok = True
for name in NAMES:
    png = os.path.join(FIGDIRS[0], name + ".png")
    tif = os.path.join(FIGDIRS[0], name + ".tiff")
    with Image.open(png) as im:
        pm, pd, ppx = im.mode, im.info.get("dpi"), im.size
    with Image.open(tif) as im:
        tm, td, tpx = im.mode, im.info.get("dpi"), im.size
        comp = im.tag_v2.get(259)
    same = (open(png, "rb").read() == open(os.path.join(FIGDIRS[1], name + ".png"), "rb").read()
            and open(tif, "rb").read() == open(os.path.join(FIGDIRS[1], name + ".tiff"), "rb").read())
    bad = []
    if pm != "RGB" or tm != "RGB":
        bad.append("mode %s/%s" % (pm, tm))
    # PNG stores resolution as pixels per metre, so 300 dpi round-trips as
    # 299.9994 dpi; the tolerance keeps that quantisation from failing the check.
    if not pd or pd[0] < 299.5:
        bad.append("png dpi %s" % (pd,))
    if not td or td[0] < 299.5:
        bad.append("tiff dpi %s" % (td,))
    if comp != 5:
        bad.append("tiff compression %s" % comp)
    if ppx != tpx:
        bad.append("png/tiff size mismatch")
    if not same:
        bad.append("CBI/TAP differ")
    print("  %-32s png %s dpi %g | tiff %s dpi %g | %s"
          % (name, pm, pd[0] if pd else -1, tm, td[0] if td else -1,
             "OK" if not bad else ", ".join(bad)))
    ok = ok and not bad

if not ok:
    sys.exit("image format normalisation incomplete")
print("\nOK: every figure is PNG+TIFF, RGB, LZW, >=300 dpi, byte-identical in both folders.")
