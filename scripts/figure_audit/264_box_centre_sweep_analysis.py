#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""264_box_centre_sweep_analysis.py -- summarise the sweep and draw Supplementary Figure S6.

Reads results/docking/box_centre_sweep.csv (script 263, RMSD recomputed by 265) and reports, for
each box centre: seeds recovering the crystallographic BRL-49653 pose to within 2 A, mean top-pose
RMSD, mean BPA score and mean minimum distance to the crystallographic BPA, and whether the ligand
centroid is still inside the box.

The x axis is the displacement of the box centre in A, which is what a reader needs; the fraction of
the validated-to-artefact distance is given in the table.
"""

import csv
import io
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = r"D:\DSH Desktop\BPA与MASLD"
CSV = os.path.join(BASE, "results", "docking", "box_centre_sweep.csv")
OUTDIRS = [os.path.join(BASE, "CBI_submission", "figures"),
           os.path.join(BASE, "TAP_submission", "figures")]
C_VALID = np.array([49.7, -37.0, 19.3])
BOX = 20.0

rows = list(csv.DictReader(open(CSV, encoding="utf-8-sig")))
for r in rows:
    r["fraction"] = float(r["fraction"])
    for k in ("score", "rmsd_top", "rmsd_best", "bpa_dmin", "bpa_dcentroid"):
        r[k] = float(r[k]) if r[k] not in ("", "nan") else float("nan")
    r["centre"] = np.array([float(x) for x in r["centre"].split()])

order = sorted({r["label"] for r in rows},
               key=lambda s: (0 if s.startswith("line") else 1, s))


def inside_box(centre):
    return bool(np.all(np.abs(C_VALID - centre) <= BOX / 2))


summary = []
for label in order:
    sub = [r for r in rows if r["label"] == label]
    brl = [r for r in sub if r["ligand"] == "BRL"]
    bpa = [r for r in sub if r["ligand"] == "BPA"]
    centre = brl[0]["centre"]
    summary.append(dict(
        label=label, kind=brl[0]["kind"], fraction=brl[0]["fraction"],
        offset=float(np.linalg.norm(centre - C_VALID)),
        inside=inside_box(centre),
        brl_pass=sum(1 for r in brl if r["rmsd_top"] <= 2.0), brl_n=len(brl),
        brl_rmsd=float(np.nanmean([r["rmsd_top"] for r in brl])),
        bpa_score=float(np.nanmean([r["score"] for r in bpa])),
        bpa_dmin=float(np.nanmean([r["bpa_dmin"] for r in bpa])),
        bpa_dcent=float(np.nanmean([r["bpa_dcentroid"] for r in bpa])),
    ))

lines = ["# Search-box centre sweep", "",
         "Five box centres along the line from the validated position (f = 0) to the original",
         "artefact grid (f = 1), plus two perpendicular controls at the midpoint.", "",
         "| label | kind | f | offset (A) | ligand inside box | BRL top <= 2 A | mean top RMSD (A) | BPA score (kcal/mol) | BPA dmin to crystal (A) |",
         "|---|---|---|---|---|---|---|---|---|"]
for s in summary:
    lines.append("| %s | %s | %.2f | %.1f | %s | %d/%d | %.2f | %.2f | %.2f |"
                 % (s["label"], s["kind"], s["fraction"], s["offset"],
                    "yes" if s["inside"] else "no", s["brl_pass"], s["brl_n"],
                    s["brl_rmsd"], s["bpa_score"], s["bpa_dmin"]))
md = os.path.join(BASE, "results", "docking", "box_centre_sweep.md")
open(md, "w", encoding="utf-8").write("\n".join(lines) + "\n")
print("\n".join(lines))

line_rows = [s for s in summary if s["kind"] == "line"]
perp_rows = [s for s in summary if s["kind"] == "perpendicular"]

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.2))

x = [s["offset"] for s in line_rows]
ax1.plot(x, [s["brl_rmsd"] for s in line_rows], "o-", color="#2980B9", lw=2,
         label="BRL-49653 top-pose RMSD (mean of 5 seeds)")
ax1.axhline(2.0, ls="--", color="#C0392B", lw=1.2)
ax1.text(x[-1], 2.2, "2 A criterion", color="#C0392B", fontsize=7.5, ha="right")
ax1.axvline(10.0, ls=":", color="#7F8C8D", lw=1.1)
ax1.text(10.2, 21.5, "ligand centroid\nleaves the box", fontsize=7, color="#7F8C8D")
for s in line_rows:
    ax1.annotate("%d/5" % s["brl_pass"], (s["offset"], s["brl_rmsd"]),
                 textcoords="offset points", xytext=(0, 8), ha="center", fontsize=7.5)
for k, s in enumerate(perp_rows):
    ax1.plot(s["offset"], s["brl_rmsd"], "s", color="#7F8C8D", ms=6,
             label="perpendicular controls" if k == 0 else None)
ax1.set_xlabel("box-centre displacement from the ligand centroid (A)")
ax1.set_ylabel("RMSD to crystallographic BRL-49653 (A)")
ax1.set_title("A  Redocking of the co-crystallised agonist", fontsize=10, loc="left")
ax1.set_xlim(-0.5, 22)
ax1.legend(fontsize=7, frameon=False, loc="upper left")

ax2.plot(x, [s["bpa_dmin"] for s in line_rows], "o-", color="#E67E22", lw=2,
         label="BPA minimum distance to crystallographic BPA")
ax2.axvline(10.0, ls=":", color="#7F8C8D", lw=1.1)
for k, s in enumerate(perp_rows):
    ax2.plot(s["offset"], s["bpa_dmin"], "s", color="#7F8C8D", ms=6,
             label="perpendicular controls" if k == 0 else None)
ax2.set_xlabel("box-centre displacement from the ligand centroid (A)")
ax2.set_ylabel("BPA dmin to crystallographic pose (A)")
ax2.set_title("B  Docked BPA pose", fontsize=10, loc="left")
ax2.set_xlim(-0.5, 22)
ax2.legend(fontsize=7, frameon=False, loc="upper left")

fig.tight_layout()
from PIL import Image
for d in OUTDIRS:
    os.makedirs(d, exist_ok=True)
    png = os.path.join(d, "Figure_S6_box_centre_sweep.png")
    fig.savefig(png, dpi=600, facecolor="white")
    fig.savefig(os.path.join(d, "Figure_S6_box_centre_sweep.pdf"), facecolor="white")
    Image.open(png).save(os.path.join(d, "Figure_S6_box_centre_sweep.tiff"),
                         compression="tiff_lzw")
plt.close()
print("wrote Supplementary Figure S6")
