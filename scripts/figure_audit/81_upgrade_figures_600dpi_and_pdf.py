#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""81_upgrade_figures_600dpi_and_pdf.py -- submit-quality artwork.

Why
---
Elsevier's artwork instructions (which govern Chemico-Biological Interactions)
set resolution at FINAL PRINT SIZE:

    halftone (photos, colour images)              300 dpi
    combination art (line art together with text) 500 dpi
    pure bitmapped line art                      1000 dpi
    accepted formats  EPS / PDF / TIFF / JPEG (TIFF for bitmaps, EPS or PDF for
                      line art), column widths 90 / 140 / 190 mm

Every figure in this manuscript is combination art (axes, curves and text).  At
the 190 mm double-column width, 8 of the 12 figures fell below the 500 dpi tier
(272-459 dpi) because they were rendered for a 170 mm width at 300-380 dpi.

What this script does
---------------------
1. patches every figure generator to render at 600 dpi and to also write a
   vector PDF next to the PNG/TIFF (PDF/EPS is what Elsevier prefers for line
   and combination art, and it is resolution independent);
2. regenerates all 12 figures;
3. normalises the raster metadata: RGB, LZW TIFF, and the dpi value recomputed
   for a 190 mm print width, so the stored figure is what the production office
   will see after reduction to column width.

The Graphical Abstract is treated separately: Elsevier specifies a minimum of
1328 x 531 px for graphical abstracts, so its raster stays at that size and
300 dpi (it is additionally delivered as a vector PDF).

Pixel data is rendered afresh at 600 dpi -- nothing is upsampled.
"""

import importlib.util
import io
import os
import re
import shutil
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.figure as mfig
import matplotlib.pyplot as plt
from PIL import Image

# NB: do not wrap sys.stdout here.  Several imported generators wrap it
# themselves at module level; nesting two TextIOWrappers around the same buffer
# closes the buffer when the outer one is collected ("I/O operation on closed
# file").  Reconfiguring the existing stream in place is safe.
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.abspath(os.path.join(HERE, "..", "..", ".."))


def R(*p):
    return os.path.join(BASE, *p)


FIGDIRS = [R("CBI_submission", "figures"), R("TAP_submission", "figures")]
MD50 = R("results_md50")
DPI = 600
PRINT_WIDTH_MM = 190.0

# matplotlib must embed TrueType fonts so the PDF text stays selectable/editable
plt.rcParams["pdf.fonttype"] = 42
plt.rcParams["ps.fonttype"] = 42

PATCHES = [
    # ---- Figure 1 + 2 : generator helper -------------------------------------
    ("CBI_submission/scripts/figure_audit/01_fix_figures_1_2.py",
     "    fig.savefig(tmp, dpi=300, facecolor='white', bbox_inches='tight')",
     "    fig.savefig(tmp, dpi=600, facecolor='white', bbox_inches='tight')"),
    ("CBI_submission/scripts/figure_audit/01_fix_figures_1_2.py",
     "        img.save(os.path.join(d, stem + '.tiff'), compression='tiff_lzw')\n"
     "        print('  wrote %s' % os.path.join(d, stem + '.png/.tiff'))",
     "        img.save(os.path.join(d, stem + '.tiff'), compression='tiff_lzw')\n"
     "        fig.savefig(os.path.join(d, stem + '.pdf'), facecolor='white',\n"
     "                    bbox_inches='tight')\n"
     "        print('  wrote %s' % os.path.join(d, stem + '.png/.tiff/.pdf'))"),
    # ---- Figure 3 ------------------------------------------------------------
    ("CBI_submission/scripts/figure_audit/02_fix_figure3_enrichment.py",
     "    fig.savefig(tmp, dpi=300, facecolor='white')",
     "    fig.savefig(tmp, dpi=600, facecolor='white')"),
    ("CBI_submission/scripts/figure_audit/02_fix_figure3_enrichment.py",
     "        img.save(os.path.join(d, 'Figure_3_Enrichment.tiff'), compression='tiff_lzw')",
     "        img.save(os.path.join(d, 'Figure_3_Enrichment.tiff'), compression='tiff_lzw')\n"
     "        fig.savefig(os.path.join(d, 'Figure_3_Enrichment.pdf'), facecolor='white')"),
    # ---- Figure 6 + Figure S3 (and the stale S2 output name) ------------------
    ("CBI_submission/scripts/figure_audit/07_move_fig6_panelD_to_supplementary.py",
     "    fig.savefig(tmp, dpi=200, bbox_inches='tight', facecolor='white')",
     "    fig.savefig(tmp, dpi=600, bbox_inches='tight', facecolor='white')"),
    ("CBI_submission/scripts/figure_audit/07_move_fig6_panelD_to_supplementary.py",
     "        img.save(os.path.join(d, stem + '.tiff'), compression='tiff_lzw')",
     "        img.save(os.path.join(d, stem + '.tiff'), compression='tiff_lzw')\n"
     "        fig.savefig(os.path.join(d, stem + '.pdf'), facecolor='white',\n"
     "                    bbox_inches='tight')"),
    # ---- Figure S2 (virtual screening): 600 dpi, PDF, current file name ------
    ("CBI_submission/scripts/figure_audit/13_fix_figureS3_virtual_screening.py",
     "    fig.savefig(tmp, dpi=300, bbox_inches='tight', facecolor='white')",
     "    fig.savefig(tmp, dpi=600, bbox_inches='tight', facecolor='white')"),
    ("CBI_submission/scripts/figure_audit/13_fix_figureS3_virtual_screening.py",
     "        img.save(os.path.join(d, 'Figure_S3_Virtual_Screening.png'))\n"
     "        img.save(os.path.join(d, 'Figure_S3_Virtual_Screening.tiff'), compression='tiff_lzw')",
     "        img.save(os.path.join(d, 'Figure_S2_Virtual_Screening.png'))\n"
     "        img.save(os.path.join(d, 'Figure_S2_Virtual_Screening.tiff'), compression='tiff_lzw')\n"
     "        fig.savefig(os.path.join(d, 'Figure_S2_Virtual_Screening.pdf'),\n"
     "                    bbox_inches='tight', facecolor='white')"),
    # ---- Figure S1: the raster comes from manuscript/generate_figures.py -----
    ("manuscript/generate_figures.py",
     "    fig.savefig(os.path.join(OUTDIR, 'Figure1_Workflow.png'), dpi=300, facecolor='white')\n"
     "    fig.savefig(os.path.join(OUTDIR, 'Figure1_Workflow.tiff'), dpi=300, facecolor='white')",
     "    fig.savefig(os.path.join(OUTDIR, 'Figure1_Workflow.png'), dpi=600, facecolor='white')\n"
     "    fig.savefig(os.path.join(OUTDIR, 'Figure1_Workflow.tiff'), dpi=600, facecolor='white')\n"
     "    fig.savefig(os.path.join(OUTDIR, 'Figure1_Workflow.pdf'), facecolor='white')"),
    # ---- Figure 4 ------------------------------------------------------------
    ("manuscript/generate_figures.py",
     "    fig.savefig(os.path.join(OUTDIR, 'Figure4_Docking_Pose.png'), dpi=300, facecolor='white')\n"
     "    fig.savefig(os.path.join(OUTDIR, 'Figure4_Docking_Pose.tiff'), dpi=300, facecolor='white')",
     "    fig.savefig(os.path.join(OUTDIR, 'Figure4_Docking_Pose.png'), dpi=600, facecolor='white')\n"
     "    fig.savefig(os.path.join(OUTDIR, 'Figure4_Docking_Pose.tiff'), dpi=600, facecolor='white')\n"
     "    fig.savefig(os.path.join(OUTDIR, 'Figure4_Docking_Pose.pdf'), facecolor='white')"),
    # ---- Figure 5 + S4 (already writes PNG/PDF/TIFF) -------------------------
    ("CBI_submission/scripts/md50/50_md50_figures.py",
     '        p = os.path.join(OUT, "Figure_MD50_complex_panels." + ext)\n'
     '        fig.savefig(p, dpi=300, bbox_inches="tight", facecolor="white")',
     '        p = os.path.join(OUT, "Figure_MD50_complex_panels." + ext)\n'
     '        fig.savefig(p, dpi=600, bbox_inches="tight", facecolor="white")'),
    ("CBI_submission/scripts/md50/50_md50_figures.py",
     '        p = os.path.join(OUT, "Figure_MD50_manuscript_layout." + ext)\n'
     '        fig.savefig(p, dpi=300, bbox_inches="tight", facecolor="white")',
     '        p = os.path.join(OUT, "Figure_MD50_manuscript_layout." + ext)\n'
     '        fig.savefig(p, dpi=600, bbox_inches="tight", facecolor="white")'),
    # ---- Figure S5 (regenerated by script 69) --------------------------------
    ("CBI_submission/scripts/figure_audit/69_panel_letter_with_title.py",
     'fig.savefig(s5_png, dpi=300, bbox_inches="tight", facecolor="white")',
     'fig.savefig(s5_png, dpi=600, bbox_inches="tight", facecolor="white")\n'
     'fig.savefig(s5_png[:-4] + ".pdf", bbox_inches="tight", facecolor="white")'),
    ("CBI_submission/scripts/figure_audit/69_panel_letter_with_title.py",
     'PLAN = [\n'
     '    (os.path.join(MD50DIR, "Figure_MD50_manuscript_layout.png"), "Figure_5_MD_Simulation"),\n'
     '    (os.path.join(MD50DIR, "Figure_MD50_complex_panels.png"), "Figure_S4_MD_50ns_overview"),\n'
     '    (s5_png, "Figure_S5_MD_apo_control"),\n'
     ']',
     'PLAN = [\n'
     '    (os.path.join(MD50DIR, "Figure_MD50_manuscript_layout.png"), "Figure_5_MD_Simulation"),\n'
     '    (os.path.join(MD50DIR, "Figure_MD50_complex_panels.png"), "Figure_S4_MD_50ns_overview"),\n'
     '    (s5_png, "Figure_S5_MD_apo_control"),\n'
     ']'),
    # ---- Graphical Abstract --------------------------------------------------
    ("CBI_submission/scripts/pbc_correction/13_gen_graphical_abstract.py",
     '    fig.savefig(png, dpi=300, facecolor="white")',
     '    fig.savefig(png, dpi=600, facecolor="white")\n'
     '    fig.savefig(os.path.join(outdir, "Graphical_Abstract.pdf"), facecolor="white")'),
]


def patch(rel, old, new, label=""):
    p = R(*rel.split("/"))
    if not os.path.isfile(p):
        print("  skip (absent) %s" % rel)
        return
    s = open(p, encoding="utf-8").read()
    if new in s and old not in s:
        print("  already  %s" % rel)
        return
    n = s.count(old)
    if n != 1:
        print("  WARN %d match(es) in %s -> not patched" % (n, rel))
        return
    open(p, "w", encoding="utf-8", newline="").write(s.replace(old, new))
    print("  patched  %s" % rel)


print("1. render at %d dpi and add vector PDF output" % DPI)
for rel, old, new in PATCHES:
    patch(rel, old, new)


def run(path, funcs=(), patch_attrs=None):
    spec = importlib.util.spec_from_file_location(
        "gen_" + re.sub(r"\W", "_", os.path.basename(path)), R(*path.split("/")))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    if patch_attrs:
        for k, v in patch_attrs.items():
            setattr(mod, k, v)
    for f in funcs:
        getattr(mod, f)()
    return mod


print("2. regenerate every figure")
# Figures 1 and 2
run("CBI_submission/scripts/figure_audit/01_fix_figures_1_2.py",
    ("generate_figure1", "generate_figure2"),
    {"BASE": BASE, "STRING_DIR": R("results", "string"), "TARGET_DIRS": FIGDIRS})
# Figure 3
run("CBI_submission/scripts/figure_audit/02_fix_figure3_enrichment.py", ("main",))
# Figure 4
run("CBI_submission/scripts/figure_audit/04_gen_figure4_docking.py")
# Figure S1
run("CBI_submission/scripts/figure_audit/09_fix_figureS1_workflow.py", ("main",))
# Figure S2
run("CBI_submission/scripts/figure_audit/13_fix_figureS3_virtual_screening.py", ("main",))
# Figure 6 + S3
run("CBI_submission/scripts/figure_audit/07_move_fig6_panelD_to_supplementary.py",
    ("figure6", "figure_s2"), {"TARGET_DIRS": FIGDIRS})
# Figure 5 + S4 + S5
run("CBI_submission/scripts/figure_audit/69_panel_letter_with_title.py")
# Graphical abstract (writes both figure folders at import)
run("CBI_submission/scripts/pbc_correction/13_gen_graphical_abstract.py")

print("3. normalise raster metadata for a %.0f mm print width" % PRINT_WIDTH_MM)

NAMES = ["Figure_1_Dual_Pathway_Model", "Figure_2_PPI_Network", "Figure_3_Enrichment",
         "Figure_4_Docking", "Figure_5_MD_Simulation", "Figure_6_Transcriptomic",
         "Figure_S1_Workflow", "Figure_S2_Virtual_Screening",
         "Figure_S3_GSE130970_Stratified", "Figure_S4_MD_50ns_overview",
         "Figure_S5_MD_apo_control", "Graphical_Abstract"]


def flatten_rgb(im):
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        bg = Image.new("RGB", im.size, (255, 255, 255))
        bg.paste(im, mask=im.split()[-1])
        return bg
    return im.convert("RGB")


for name in NAMES:
    src = os.path.join(FIGDIRS[0], name + ".png")
    with Image.open(src) as im:
        im.load()
        rgb = flatten_rgb(im)
        w = rgb.width
    if name == "Graphical_Abstract":
        dpi = 300                       # Elsevier GA minimum 1328 x 531 px
    else:
        dpi = max(300, int(round(w / (PRINT_WIDTH_MM / 25.4))))
    for d in FIGDIRS:
        rgb.save(os.path.join(d, name + ".png"), format="PNG",
                 dpi=(dpi, dpi), optimize=True)
        rgb.save(os.path.join(d, name + ".tiff"), format="TIFF",
                 compression="tiff_lzw", dpi=(dpi, dpi))
    rgb.close()
    print("  %-32s %5d px wide -> %4d dpi at %.0f mm" % (name, w, dpi, PRINT_WIDTH_MM))

print("4. verification")
ok = True
need_px = PRINT_WIDTH_MM / 25.4 * 500
for name in NAMES:
    png = os.path.join(FIGDIRS[0], name + ".png")
    tif = os.path.join(FIGDIRS[0], name + ".tiff")
    pdf = os.path.join(FIGDIRS[0], name + ".pdf")
    with Image.open(png) as im:
        w, m, d = im.width, im.mode, im.info.get("dpi")
    with Image.open(tif) as im:
        m2, d2, comp = im.mode, im.info.get("dpi"), im.tag_v2.get(259)
    dpi190 = w / (PRINT_WIDTH_MM / 25.4)
    tier = "GA spec" if name == "Graphical_Abstract" else (
        "OK >=500" if w >= need_px else "BELOW 500")
    pdfs = os.path.isfile(pdf) and os.path.isfile(os.path.join(FIGDIRS[1], name + ".pdf"))
    same = open(png, "rb").read() == open(os.path.join(FIGDIRS[1], name + ".png"), "rb").read()
    print("  %-32s %5d px  %.0f dpi@190mm  %-9s  png/tiff %s/%s  pdf %s  same %s"
          % (name, w, dpi190, tier, m, m2, "yes" if pdfs else "MISSING", same))
    if not (pdfs and same and m == "RGB" and m2 == "RGB" and comp == 5):
        ok = False
    if name != "Graphical_Abstract" and w < need_px:
        ok = False

if not ok:
    sys.exit("artwork upgrade incomplete")
print("\nOK: 600 dpi raster + vector PDF for all 12 figures; >=500 dpi at 190 mm.")
