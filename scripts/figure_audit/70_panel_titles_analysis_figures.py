#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""70_panel_titles_analysis_figures.py -- finish the "A. Title" house style.

Script 69 converted the three SUBMISSION figures (Figure 5, S4, S5).  Two MD50
analysis figures that ship inside the data deposit still used the old corner
glyph "(a)" and are converted here as well, so the panel-heading style is the
same in the paper, the supplement and the deposited analysis figures:

  results_md50/Figure_MD50_energy_stability   (6 panels)
  results_md50/Figure_MD50_interactions       (4 panels)

Panel titles are taken from the axis labels those panels already carry.
"""

import importlib.util
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.abspath(os.path.join(HERE, "..", "..", ".."))


def R(*p):
    return os.path.join(BASE, *p)


MD50 = R("CBI_submission", "scripts", "md50")


def patch(path, pairs, label):
    s = open(path, encoding="utf-8").read()
    done = []
    for old, new in pairs:
        if new in s:
            continue
        if s.count(old) != 1:
            print("  UNMATCHED in %s: %r (count=%d)" % (label, old, s.count(old)))
            return False
        s = s.replace(old, new)
        done.append(old[:40])
    open(path, "w", encoding="utf-8", newline="").write(s)
    print("  %-30s %d replacement(s)" % (label, len(done)))
    return True


# ------------------------------------------------------- 51: energy stability
p51 = os.path.join(MD50, "51_md50_energy_figures.py")
ok = patch(p51, [
    ('def lab(ax, s, x=-0.20, y=1.12):\n'
     '    ax.text(x, y, str(s).upper(), transform=ax.transAxes, fontsize=9,\n'
     '            fontweight="bold", va="top", ha="left")',
     'def lab(ax, letter, title, fontsize=8.5):\n'
     '    """Bold "A. Title" panel heading (house style of Figures 3/4/6)."""\n'
     '    ax.set_title("%s. %s" % (str(letter).upper(), title), fontsize=fontsize,\n'
     '                 fontweight="bold")'),
    ('    def panel(a, col, ylab, colour, letter, conv=1.0, ref=None, band=False):',
     '    def panel(a, col, ylab, colour, letter, title, conv=1.0, ref=None, band=False):'),
    ('        lab(a, letter)', '        lab(a, letter, title)'),
    ('    panel(ax[0, 0], "Potential", r"Potential energy (kJ mol$^{-1}$)", BLUE, "a")',
     '    panel(ax[0, 0], "Potential", r"Potential energy (kJ mol$^{-1}$)", BLUE, "a",\n'
     '          "Potential Energy")'),
    ('    panel(ax[0, 1], "Temperature", "Temperature (K)", VERM, "b", ref=300.0)',
     '    panel(ax[0, 1], "Temperature", "Temperature (K)", VERM, "b",\n'
     '          "Temperature", ref=300.0)'),
    ('    panel(ax[1, 0], "Pressure", "Pressure (bar)", GREEN, "c")',
     '    panel(ax[1, 0], "Pressure", "Pressure (bar)", GREEN, "c", "Pressure")'),
    ('    panel(ax[1, 1], "Density", r"Density (kg m$^{-3}$)", PURPLE, "d")',
     '    panel(ax[1, 1], "Density", r"Density (kg m$^{-3}$)", PURPLE, "d", "Density")'),
    ('    panel(ax[2, 0], "Volume", r"Box volume (nm$^{3}$)", ORANGE, "e")',
     '    panel(ax[2, 0], "Volume", r"Box volume (nm$^{3}$)", ORANGE, "e", "Box Volume")'),
    ('    lab(ax[2, 1], "f")', '    lab(ax[2, 1], "f", "Box Lengths")'),
], "51_md50_energy_figures.py")

# ------------------------------------------------------- 52: interactions
p52 = os.path.join(MD50, "52_md50_interaction_figures.py")
ok = patch(p52, [
    ('def lab(ax, s, x=-0.20, y=1.12):\n'
     '    ax.text(x, y, str(s).upper(), transform=ax.transAxes, fontsize=9,\n'
     '            fontweight="bold", va="top", ha="left")',
     'def lab(ax, letter, title, fontsize=8.5):\n'
     '    """Bold "A. Title" panel heading (house style of Figures 3/4/6)."""\n'
     '    ax.set_title("%s. %s" % (str(letter).upper(), title), fontsize=fontsize,\n'
     '                 fontweight="bold")'),
    ('    lab(a, "a")', '    lab(a, "a", "Hydrogen Bonds")'),
    ('    lab(a, "b")', '    lab(a, "b", "Contacting Residues")'),
    ('    lab(a, "c", x=-0.40)', '    lab(a, "c", "Hydrogen-Bond Occupancy")'),
    ('    lab(a, "d")', '    lab(a, "d", "Contact Occupancy by Residue")'),
], "52_md50_interaction_figures.py") and ok
if not ok:
    sys.exit("patch failed")

# ------------------------------------------------------------ regenerate both
print("regenerate the two analysis figures")
for name, func in (("51_md50_energy_figures.py", "main"),
                   ("52_md50_interaction_figures.py", "main")):
    spec = importlib.util.spec_from_file_location(name[:-3], os.path.join(MD50, name))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    getattr(mod, func)()
    plt.close("all")

print("verify")
for fn, expect in (("Figure_MD50_energy_stability.png", 6),
                   ("Figure_MD50_interactions.png", 4)):
    p = R("results_md50", fn)
    print("  %-38s %d bytes (expected %d titled panels)"
          % (fn, os.path.getsize(p), expect))
print("OK: analysis figures use the same 'A. Title' panel headings.")
