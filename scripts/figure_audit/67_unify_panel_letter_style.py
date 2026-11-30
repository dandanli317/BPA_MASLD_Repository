#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""67_unify_panel_letter_style.py -- remove the parentheses from panel letters.

Problem
-------
The delivered figures used three different conventions for panel letters:

  Figure 3, 4, 6   "A. Some Title"   (bold letter + period, as a title prefix)
  Figure 5         "(A)" ... "(D)"   bold, top-left of each panel   <-- flagged
  Figure S4        "(a)" ... "(i)"   bold, lowercase, parenthesised
  Figure S5        "(A)" ... "(C)"   bold, parenthesised, bottom-left

Figure 5 was the only MAIN-TEXT figure whose panels were labelled with
parentheses, so the annotation style changed from figure to figure.  This script
removes the parentheses everywhere, and additionally

  * uppercases the S4 letters (they were lowercase while every other figure uses
    capitals),
  * moves the S5 letters from the bottom-left inside the axes -- where "(B)"
    was drawn on top of the RMSF trace -- to the top-left above the axes, the
    position already used by Figure 5 and Figure S4.

What is NOT changed: the "A. Title" prefixes of Figures 3, 4 and 6.  Those are
titles, contain no parentheses, and are already consistent with each other; only
the letter *format* (no parentheses, bold capital) is unified.

Figures are regenerated from the same data and copied, with a 300+ dpi LZW TIFF,
into both submission figure folders.  The generator scripts are patched first so
that the deposited code matches the delivered artwork.
"""

import importlib.util
import io
import os
import re
import shutil
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.abspath(os.path.join(HERE, "..", "..", ".."))


def R(*p):
    return os.path.join(BASE, *p)


FIGDIRS = [R("CBI_submission", "figures"), R("TAP_submission", "figures")]
MD50DIR = R("results_md50")

# ---------------------------------------------------------------- 1. patch code
# Every generator that used "(%s)" for a panel letter.  Patched in place, and
# idempotently: a second run finds the pattern already gone and changes nothing.
LAB_PATCHES = [
    # (relative path, old, new)
    ("CBI_submission/scripts/md50/50_md50_figures.py",
     'ax.text(x, y, "(%s)" % s, transform=ax.transAxes, fontsize=9,',
     'ax.text(x, y, str(s).upper(), transform=ax.transAxes, fontsize=9,'),
    ("CBI_submission/scripts/md50/48_md50_figures.py",
     'ax.text(x, y, "(%s)" % letter, transform=ax.transAxes,',
     'ax.text(x, y, str(letter).upper(), transform=ax.transAxes,'),
    ("CBI_submission/scripts/md50/51_md50_energy_figures.py",
     'ax.text(x, y, "(%s)" % s, transform=ax.transAxes, fontsize=9,',
     'ax.text(x, y, str(s).upper(), transform=ax.transAxes, fontsize=9,'),
    ("CBI_submission/scripts/md50/52_md50_interaction_figures.py",
     'ax.text(x, y, "(%s)" % s, transform=ax.transAxes, fontsize=9,',
     'ax.text(x, y, str(s).upper(), transform=ax.transAxes, fontsize=9,'),
    # the one-off supplement script, so the record matches the shipped figure
    ("CBI_submission/scripts/figure_audit/57_apply_50ns_supplement.py",
     'a.text(0.04, 0.06, "(A)", transform=a.transAxes, fontsize=9, fontweight="bold")',
     'a.text(-0.18, 1.12, "A", transform=a.transAxes, fontsize=9, fontweight="bold",\n           va="top", ha="left")'),
    ("CBI_submission/scripts/figure_audit/57_apply_50ns_supplement.py",
     'a.text(0.04, 0.06, "(B)", transform=a.transAxes, fontsize=9, fontweight="bold")',
     'a.text(-0.18, 1.12, "B", transform=a.transAxes, fontsize=9, fontweight="bold",\n           va="top", ha="left")'),
    ("CBI_submission/scripts/figure_audit/57_apply_50ns_supplement.py",
     'a.text(0.04, 0.06, "(C)", transform=a.transAxes, fontsize=9, fontweight="bold")',
     'a.text(-0.18, 1.12, "C", transform=a.transAxes, fontsize=9, fontweight="bold",\n           va="top", ha="left")'),
]

# The panel list in 50_md50_figures.py NOTES is documentation of the same panels.
NOTES_PATCH = ("CBI_submission/scripts/md50/50_md50_figures.py",
               re.compile(r"(?m)^  \(([a-i])\) "))

# The deposit carries its own copy of the generator scripts (byte-identical to the
# live ones before patching), so they are refreshed from the patched sources.
DEPOSIT_PREFIX = "BPA_MASLD_Repository"

REPO_SCRIPTS = [
    "scripts/md50/50_md50_figures.py",
    "scripts/md50/48_md50_figures.py",
    "scripts/md50/51_md50_energy_figures.py",
    "scripts/md50/52_md50_interaction_figures.py",
]


def patch_file(rel, old, new):
    p = R(rel)
    if not os.path.isfile(p):
        print("  skip (absent) %s" % rel)
        return False
    s = open(p, encoding="utf-8").read()
    if new in s:
        print("  already patched %s" % rel)
        return False
    n = s.count(old)
    if n != 1:
        print("  WARN %d occurrences in %s -- not patched" % (n, rel))
        return False
    open(p, "w", encoding="utf-8", newline="").write(s.replace(old, new))
    print("  patched %s" % rel)
    return True


def patch_notes_list():
    rel, pat = NOTES_PATCH
    p = R(rel)
    s = open(p, encoding="utf-8").read()
    new = pat.sub(lambda m: "  %s. " % m.group(1).upper(), s)
    if new != s:
        open(p, "w", encoding="utf-8", newline="").write(new)
        print("  patched panel list in FIGURE_NOTES text")


print("1. generator scripts")
for rel, old, new in LAB_PATCHES:
    patch_file(rel, old, new)
patch_notes_list()
for rel in REPO_SCRIPTS:
    src = R("CBI_submission", rel)
    dst = R(DEPOSIT_PREFIX, rel)
    if os.path.isfile(src) and os.path.isdir(os.path.dirname(dst)):
        shutil.copy2(src, dst)
        print("  deposit copy refreshed %s" % rel)

# ---------------------------------------------------------------- 2. Figure 5 / S4
print("2. regenerate Figure 5 (4 panels) and Figure S4 (9 panels)")
spec = importlib.util.spec_from_file_location(
    "md50figs", R("CBI_submission/scripts/md50/50_md50_figures.py"))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)      # safe: all work sits behind __main__
mod.fig_manuscript()              # -> Figure_MD50_manuscript_layout (Figure 5)
mod.fig_panels()                  # -> Figure_MD50_complex_panels   (Figure S4)

# ---------------------------------------------------------------- 3. Figure S5
print("3. regenerate Figure S5 (apo control, bare letters above the axes)")
plt.rcParams.update({
    "font.family": "serif", "font.serif": ["Times New Roman", "DejaVu Serif"],
    "mathtext.fontset": "stix", "font.size": 8, "axes.labelsize": 8,
    "xtick.labelsize": 7, "ytick.labelsize": 7, "legend.fontsize": 6.5,
    "axes.linewidth": 0.7, "axes.spines.top": False, "axes.spines.right": False,
    "xtick.direction": "out", "ytick.direction": "out",
    "xtick.major.width": 0.7, "ytick.major.width": 0.7,
    "xtick.major.size": 2.6, "ytick.major.size": 2.6,
    "legend.frameon": False, "savefig.dpi": 300,
    "pdf.fonttype": 42, "ps.fonttype": 42,
})
import csv

d = R("results", "md_simulation", "pbc_corrected")
rmsd = list(csv.DictReader(open(os.path.join(d, "rmsd_pbc_corrected.csv"), encoding="utf-8-sig")))
rg = list(csv.DictReader(open(os.path.join(d, "rg_pbc_corrected.csv"), encoding="utf-8-sig")))
rmsf = list(csv.DictReader(open(os.path.join(d, "rmsf_pbc_corrected.csv"), encoding="utf-8-sig")))
tr = [float(r["Time_ns"]) for r in rmsd]
yr = [float(r["RMSD_Angstrom"]) for r in rmsd]
tg = [float(r["Time_ns"]) for r in rg]
yg = [float(r["Rg_Angstrom"]) for r in rg]
rr = [int(r["Residue"]) for r in rmsf]
yr2 = [float(r["RMSF_Angstrom"]) for r in rmsf]


def lab(ax, letter):
    ax.text(-0.18, 1.12, letter, transform=ax.transAxes, fontsize=9,
            fontweight="bold", va="top", ha="left")


fig, ax = plt.subplots(1, 3, figsize=(180 / 25.4, 55 / 25.4))
a = ax[0]
a.plot(tr, yr, lw=0.7, color="#0072B2")
a.set(xlabel="Time (ns)", ylabel="Backbone RMSD (\u00c5)", xlim=(0, tr[-1]), ylim=(0, None))
a.text(0.04, 0.92, "apo PPARG, 3.077 ns", transform=a.transAxes, fontsize=6.5,
       color="#555555", va="top")
lab(a, "A")
a = ax[1]
a.plot(rr, yr2, lw=0.8, color="#D55E00")
a.axvspan(434, 448, color="#E69F00", alpha=0.25, lw=0)
a.text(441, max(yr2) * 0.92, "H11", ha="center", fontsize=6, color="#555555")
a.set(xlabel="Residue number", ylabel="C\u03b1 RMSF (\u00c5)", xlim=(min(rr), max(rr)))
lab(a, "B")
a = ax[2]
a.plot(tg, yg, lw=0.7, color="#009E73")
a.set(xlabel="Time (ns)", ylabel="Radius of gyration (\u00c5)", xlim=(0, tg[-1]))
lab(a, "C")
fig.tight_layout(w_pad=1.4)
s5_png = os.path.join(MD50DIR, "Figure_S5_MD_apo_control.png")
fig.savefig(s5_png, dpi=300, bbox_inches="tight", facecolor="white")
plt.close(fig)
print("  wrote %s" % os.path.relpath(s5_png, BASE))

# ---------------------------------------------------------------- 4. deliver
print("4. copy into the submission figure folders")


def make_tiff(src_png, dst_tiff, dpi):
    with Image.open(src_png) as im:
        im.load()
        rgb = im.convert("RGB")
    rgb.save(dst_tiff, format="TIFF", compression="tiff_lzw", dpi=(dpi, dpi))
    rgb.close()


PLAN = [
    (os.path.join(MD50DIR, "Figure_MD50_manuscript_layout.png"), "Figure_5_MD_Simulation"),
    (os.path.join(MD50DIR, "Figure_MD50_complex_panels.png"), "Figure_S4_MD_50ns_overview"),
    (s5_png, "Figure_S5_MD_apo_control"),
]
for src, name in PLAN:
    for dstdir in FIGDIRS:
        shutil.copy2(src, os.path.join(dstdir, name + ".png"))
        with Image.open(src) as im:
            w = im.width
        make_tiff(src, os.path.join(dstdir, name + ".tiff"), max(300, round(w / 6.7)))
        print("  %-26s -> %s" % (name, os.path.relpath(dstdir, BASE)))

# ---------------------------------------------------------------- 5. verify
print("5. letter-style verification")
ok = True
for name in ("Figure_5_MD_Simulation", "Figure_S4_MD_50ns_overview",
             "Figure_S5_MD_apo_control"):
    pa = os.path.join(FIGDIRS[0], name + ".png")
    pb = os.path.join(FIGDIRS[1], name + ".png")
    same = open(pa, "rb").read() == open(pb, "rb").read()
    print("  %-26s CBI/TAP identical: %s" % (name, same))
    ok = ok and same

# The patched generators must no longer format a letter with parentheses.
for rel, _old, _new in LAB_PATCHES:
    s = open(R(rel), encoding="utf-8").read()
    if re.search(r'"\(%s\)"', s):
        print("  WARN parentheses still formatted in %s" % rel)
        ok = False
    if re.search(r'text\([^)]*"\([A-I]\)"', s):
        print("  WARN hard-coded parenthesised letter in %s" % rel)
        ok = False
if not ok:
    sys.exit("panel-letter unification incomplete")
print("OK: panel letters are now bold capitals without parentheses (Figure 5, S4, S5).")
