#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""57_apply_50ns_supplement.py — supplement, figures and input files for the
Option A rewrite.

  * §3.8 apo-control pointer S4 -> S5
  * Supplementary Table S7 note + S7A + S7B rewritten for the 50 ns run,
    new Table S7C with the per-residue contact occupancy
  * new Supplementary Figure S4 (extended 50 ns analysis) and S5 (apo control)
  * Figure 5 image replaced by the 50 ns four-panel figure
  * supplementary MD input files replaced by the ones that actually ran
"""
import csv
import os
import re
import shutil
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

BASE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                    "..", "..", ".."))


def R(*p):
    return os.path.join(BASE, *p)


CBI = R("CBI_submission", "manuscript", "CBI_manuscript.html")
TAP = R("TAP_submission", "manuscript", "TAP_manuscript_trimmed.html")
SUPP = [R("CBI_submission", "supplementary", "supplementary_materials.html"),
        R("TAP_submission", "supplementary", "supplementary_materials.html")]
FIGDIRS = [R("CBI_submission", "figures"), R("TAP_submission", "figures")]
MD50 = R("results_md50")

# ---------------------------------------------------------------- 1. apo -> S5
OLD = ("is reported in Supplementary Figure S4 and is not directly comparable with "
       "the data above.")
NEW = ("is reported in Supplementary Figure S5 and is not directly comparable with "
       "the data above.")
for p in (CBI, TAP):
    h = open(p, encoding="utf-8").read()
    n = h.count(OLD)
    print("%-46s apo-control pointer occurrences: %d" % (os.path.basename(p), n))
    assert n == 1
    open(p, "w", encoding="utf-8", newline="").write(h.replace(OLD, NEW))

# ---------------------------------------------------------------- 2. Table S7
S7_NOTE = (
    "BPA-PPARG complex: GROMACS 2026.3, AMBER99SB-ILDN (protein) + TIP3P water, BPA "
    "parameterized with ACPYPE/GAFF and AM1-BCC charges; PME (r_coulomb = r_vdw = "
    "1.0 nm) with dispersion corrections, V-rescale thermostat (tau_t = 0.1 ps), "
    "C-rescale barostat (tau_p = 2.0 ps), 300 K, 1 bar; 100 ps NVT + 100 ps NPT "
    "equilibration followed by 50 ns NPT production (5001 frames at 10 ps). Apo control: "
    "GROMACS 2021.4, same protein force field, Reaction-Field electrostatics, 3.077 ns "
    "NPT. All RMSD/RMSF/Rg values in \u00c5, SASA in nm\u00b2. Both sets are "
    "PBC-corrected (MDTraj image_molecules before C\u03b1 superposition). The apo control "
    "differs in engine version, electrostatic scheme and length and must not be compared "
    "directly with the 50 ns run."
)

S7A = """<h3>Table S7A. Structural Stability and Ligand Occupancy</h3>
<table>
<tr><th>Metric</th><th>BPA-PPARG complex (50 ns NPT)</th><th>Apo PPARG control (3.077 ns NPT)</th></tr>
<tr><td>Backbone RMSD (mean \u00b1 SD)</td><td>2.26 \u00b1 0.31</td><td>1.67 \u00b1 0.23</td></tr>
<tr><td>Radius of gyration (mean \u00b1 SD)</td><td>19.28 \u00b1 0.15</td><td>19.22 \u00b1 0.08</td></tr>
<tr><td>SASA (mean \u00b1 SD)</td><td>144.2 \u00b1 2.8</td><td>\u2014</td></tr>
<tr><td>C\u03b1 RMSF (mean \u00b1 SD)</td><td>1.08 \u00b1 0.59</td><td>0.81 \u00b1 0.37 (core)</td></tr>
<tr><td>Max C\u03b1 RMSF (residue)</td><td>4.14 (243)</td><td>2.77 (207)</td></tr>
<tr><td>Secondary structure: helix / sheet / coil</td><td>59.5 / 4.6 / 35.5 %</td><td>\u2014</td></tr>
<tr><td>Ligand (BPA) RMSD to docked pose, all frames</td><td>6.56 \u00b1 11.26</td><td>\u2014</td></tr>
<tr><td>Ligand RMSD, contact frames only</td><td>3.56 \u00b1 7.11</td><td>\u2014</td></tr>
<tr><td>BPA-protein minimum distance, all frames</td><td>4.80 \u00b1 5.56</td><td>\u2014</td></tr>
<tr><td>BPA-protein minimum distance, contact frames</td><td>2.14 \u00b1 0.30</td><td>\u2014</td></tr>
<tr><td>Frames with BPA in contact (&lt; 4 \u00c5)</td><td>75.3 %</td><td>\u2014</td></tr>
<tr><td>Docked H11 pose occupancy</td><td>8.6 % (0\u20134.1 ns)</td><td>\u2014</td></tr>
<tr><td>Second site (H3/\u03a9-loop face) occupancy</td><td>66.6 %</td><td>\u2014</td></tr>
<tr><td>No contact</td><td>24.7 %</td><td>\u2014</td></tr>
</table>
"""

S7B = """<h3>Table S7B. Binding Pocket RMSF by Region (50 ns)</h3>
<table>
<tr><th>Pocket Region</th><th>Residues</th><th>RMSF Range (\u00c5)</th><th>Mean RMSF (\u00c5)</th></tr>
<tr><td>\u03a9-loop</td><td>256\u2013278</td><td>0.91\u20132.81</td><td>1.81</td></tr>
<tr><td>H3</td><td>281\u2013305</td><td>0.62\u20131.04</td><td>0.82</td></tr>
<tr><td>H4</td><td>318\u2013336</td><td>0.63\u20131.45</td><td>0.82</td></tr>
<tr><td>H5</td><td>340\u2013352</td><td>0.66\u20131.08</td><td>0.82</td></tr>
<tr><td>H11</td><td>434\u2013448</td><td>0.68\u20131.01</td><td>0.86</td></tr>
<tr><td>H12</td><td>462\u2013476</td><td>1.22\u20132.52</td><td>1.60</td></tr>
</table>
<p class="note">Values are PBC-corrected (MDTraj image_molecules before C\u03b1 superposition). Every binding-pocket helix stays below 1.1 \u00c5 RMSF over the whole 50 ns run; the only mobile element of the domain is H12. The elevated H11/H12 RMSF reported in an earlier version of this table (up to 42 \u00c5) was a periodic-imaging artifact, not genuine flexibility.</p>
"""


def s7c_table():
    rows = list(csv.DictReader(open(R("results_md50", "site_contacts.csv"),
                                    encoding="utf-8-sig")))
    rows.sort(key=lambda r: -(float(r["occupancy_siteA"]) + float(r["occupancy_siteB"])))
    sel = [r for r in rows if max(float(r["occupancy_siteA"]),
                                  float(r["occupancy_siteB"])) >= 0.10][:18]
    out = ['<h3>Table S7C. Per-residue BPA Contact Occupancy (50 ns)</h3>',
           '<table>',
           '<tr><th>Residue</th><th>Docked H11 pose<br>(% of its frames)</th>'
           '<th>Second site<br>(% of its frames)</th>'
           '<th>Mean minimum distance, H11 pose (\u00c5)</th></tr>']
    for r in sel:
        out.append("<tr><td>%s%s</td><td>%.1f</td><td>%.1f</td><td>%.2f</td></tr>"
                   % (r["resname"].capitalize(), r["resid"],
                      float(r["occupancy_siteA"]) * 100,
                      float(r["occupancy_siteB"]) * 100,
                      float(r["mean_min_dist_siteA_A"])))
    out.append("</table>")
    out.append('<p class="note">A residue counts as in contact in a given frame when any '
               'of its heavy atoms lies within 3.5 \u00c5 of any BPA heavy atom. '
               'Occupancies are expressed as a fraction of the frames assigned to each '
               'state (H11 pose: 0\u20134.1 ns; second site: bound frames that do not '
               'involve residues 444\u2013451). Full per-residue data, including the '
               'hydrogen-bond occupancy table, are provided in the supplementary data '
               'deposit (<em>site_contacts.csv</em>, <em>site_hbonds.csv</em>).</p>')
    return "\n".join(out)


for p in SUPP:
    h = open(p, encoding="utf-8").read()
    n0 = len(h)
    print("--", os.path.relpath(p, BASE))
    i = h.index('<h2>Table S7. MD Simulation Results')
    j = h.index("<!-- ===== Table S8 ===== -->")
    new = ("<h2>Table S7. Molecular Dynamics of the BPA-PPARG Complex</h2>\n"
           '<p class="note">' + S7_NOTE + "</p>\n" + S7A + S7B + s7c_table() + "\n\n")
    h = h[:i] + new + h[j:]
    print("   Table S7 rebuilt (%d -> %d chars)" % (n0, len(h)))
    open(p, "w", encoding="utf-8", newline="").write(h)

# ---------------------------------------------------------------- 3. figure S5
def apo_control_figure():
    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
        "font.size": 8, "axes.labelsize": 8,
        "xtick.labelsize": 7, "ytick.labelsize": 7, "legend.fontsize": 6.5,
        "axes.linewidth": 0.7, "axes.spines.top": False, "axes.spines.right": False,
        "xtick.direction": "out", "ytick.direction": "out",
        "xtick.major.width": 0.7, "ytick.major.width": 0.7,
        "xtick.major.size": 2.6, "ytick.major.size": 2.6,
        "legend.frameon": False, "savefig.dpi": 300,
        "pdf.fonttype": 42, "ps.fonttype": 42,
    })
    d = R("results", "md_simulation", "pbc_corrected")
    rmsd = list(csv.DictReader(open(os.path.join(d, "rmsd_pbc_corrected.csv"),
                                    encoding="utf-8-sig")))
    rg = list(csv.DictReader(open(os.path.join(d, "rg_pbc_corrected.csv"),
                                  encoding="utf-8-sig")))
    rmsf = list(csv.DictReader(open(os.path.join(d, "rmsf_pbc_corrected.csv"),
                                    encoding="utf-8-sig")))
    tr = [float(r["Time_ns"]) for r in rmsd]
    yr = [float(r["RMSD_Angstrom"]) for r in rmsd]
    tg = [float(r["Time_ns"]) for r in rg]
    yg = [float(r["Rg_Angstrom"]) for r in rg]
    rr = [int(r["Residue"]) for r in rmsf]
    yr2 = [float(r["RMSF_Angstrom"]) for r in rmsf]

    fig, ax = plt.subplots(1, 3, figsize=(180 / 25.4, 55 / 25.4))
    a = ax[0]
    a.plot(tr, yr, lw=0.7, color="#0072B2")
    a.set(xlabel="Time (ns)", ylabel="Backbone RMSD (\u00c5)", xlim=(0, tr[-1]),
          ylim=(0, None))
    a.text(0.04, 0.92, "apo PPARG, 3.077 ns", transform=a.transAxes, fontsize=6.5,
           color="#555555", va="top")
    a.text(-0.18, 1.12, "A", transform=a.transAxes, fontsize=9, fontweight="bold",
           va="top", ha="left")
    a = ax[1]
    a.plot(rr, yr2, lw=0.8, color="#D55E00")
    a.axvspan(434, 448, color="#E69F00", alpha=0.25, lw=0)
    a.text(441, max(yr2) * 0.92, "H11", ha="center", fontsize=6, color="#555555")
    a.set(xlabel="Residue number", ylabel="C\u03b1 RMSF (\u00c5)", xlim=(min(rr), max(rr)))
    a.text(-0.18, 1.12, "B", transform=a.transAxes, fontsize=9, fontweight="bold",
           va="top", ha="left")
    a = ax[2]
    a.plot(tg, yg, lw=0.7, color="#009E73")
    a.set(xlabel="Time (ns)", ylabel="Radius of gyration (\u00c5)", xlim=(0, tg[-1]))
    a.text(-0.18, 1.12, "C", transform=a.transAxes, fontsize=9, fontweight="bold",
           va="top", ha="left")
    fig.tight_layout(w_pad=1.4)

    png = R("results_md50", "Figure_S5_MD_apo_control.png")
    fig.savefig(png, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return png


def make_tiff(src_png, dst_tiff, dpi):
    with Image.open(src_png) as im:
        im.load()
        rgb = im.convert("RGB") if im.mode not in ("RGB", "L") else im.copy()
        rgb = rgb.copy()
    rgb.save(dst_tiff, format="TIFF", compression="tiff_lzw", dpi=(dpi, dpi))
    rgb.close()


apo_png = apo_control_figure()
print("apo control figure:", os.path.relpath(apo_png, BASE))

PLAN = [
    # (source png, base name in the figure folders)
    (R("results_md50", "Figure_MD50_complex_panels.png"), "Figure_S4_MD_50ns_overview"),
    (apo_png, "Figure_S5_MD_apo_control"),
    (R("results_md50", "Figure_MD50_manuscript_layout.png"), "Figure_5_MD_Simulation"),
]
for src, name in PLAN:
    for d in FIGDIRS:
        shutil.copy2(src, os.path.join(d, name + ".png"))
        with Image.open(src) as im:
            w = im.width
        make_tiff(src, os.path.join(d, name + ".tiff"), max(300, round(w / 6.7)))
        print("   %-26s -> %-24s png+tiff" % (name, os.path.basename(d)))

# ---------------------------------------------------------------- 4. inputs
NEW_INPUTS = [("BPA_GROMACS/run/em.mdp", "em.mdp"),
              ("BPA_GROMACS/run/nvt.mdp", "nvt.mdp"),
              ("BPA_GROMACS/run/npt.mdp", "npt.mdp"),
              ("BPA_GROMACS/run/md.mdp", "md.mdp"),
              ("BPA_GROMACS/run/bpa.itp", "bpa.itp")]
OBSOLETE = ["md_50ns.mdp", "nvt.mdp", "npt.mdp", "em.mdp"]
for d in (R("CBI_submission", "supplementary"), R("TAP_submission", "supplementary")):
    for f in OBSOLETE:
        p = os.path.join(d, f)
        if os.path.isfile(p):
            os.remove(p)
    for src, name in NEW_INPUTS:
        s = R(*src.split("/"))
        if os.path.isfile(s):
            shutil.copy2(s, os.path.join(d, name))
    print("   inputs refreshed in", os.path.basename(d))
