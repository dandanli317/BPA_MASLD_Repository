#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""219_figure1_artist_check.py -- inspect the redrawn Figure 1 through its artists.

Loads the generator, captures the figure instead of writing it, and reports

  * the AMPK box position and whether it collides with the SREBF1 box
  * the italic caption under the AMPK box (does it fit inside the panel?)
  * any pair of text artists that overlap
  * any artist that falls outside the axes limits
"""

import io
import os
import sys
import types

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE = r"D:\DSH Desktop\BPA与MASLD"
GEN = os.path.join(BASE, "CBI_submission", "scripts", "figure_audit", "01_fix_figures_1_2.py")

src = open(GEN, encoding="utf-8").read()
mod = types.ModuleType("fig12")
mod.__file__ = GEN
mod.__dict__["__name__"] = "fig12"
exec(compile(src, GEN, "exec"), mod.__dict__)

captured = []
mod._save = lambda fig, name, *a, **k: captured.append((name, fig))
mod.generate_figure1()
print("figures captured: %s" % [n for n, _ in captured])

fig = captured[0][1]
fig.canvas.draw()
rend = fig.canvas.get_renderer()
W, H = fig.canvas.get_width_height()

ax = fig.get_axes()[0]
xlim, ylim = ax.get_xlim(), ax.get_ylim()
print("axes limits: x %s, y %s" % (xlim, ylim))

boxes = {}
for patch in ax.patches:
    if patch.__class__.__name__ == "FancyBboxPatch":
        bb = patch.get_bbox()
        boxes.setdefault("patches", []).append((bb.x0, bb.y0, bb.width, bb.height))

texts = [(t.get_text(), t.get_window_extent(rend)) for t in ax.texts if t.get_text().strip()]
print("text artists: %d" % len(texts))

outside = [(s, bb) for s, bb in texts if bb.x0 < -1 or bb.y0 < -1 or bb.x1 > W + 1 or bb.y1 > H + 1]
print("text outside the canvas: %d" % len(outside))
for s, bb in outside[:5]:
    print("   OUTSIDE %r at x %.0f-%.0f, y %.0f-%.0f" % (s[:30], bb.x0, bb.x1, bb.y0, bb.y1))

overl = []
for i in range(len(texts)):
    for j in range(i + 1, len(texts)):
        a, b = texts[i][1], texts[j][1]
        if a.x0 < b.x1 - 2 and b.x0 < a.x1 - 2 and a.y0 < b.y1 - 2 and b.y0 < a.y1 - 2:
            overl.append((texts[i][0][:28], texts[j][0][:28]))
print("overlapping text pairs: %d" % len(overl))
for o in overl[:8]:
    print("   OVERLAP %r x %r" % o)

ampk = [t for t in ax.texts if t.get_text().strip() == "AMPK"]
srebf1 = [t for t in ax.texts if t.get_text().strip() == "SREBF1"]
if ampk and srebf1:
    ba = ampk[0].get_window_extent(rend)
    bs = srebf1[0].get_window_extent(rend)
    gap = bs.x0 - ba.x1
    print("AMPK label at x %.0f-%.0f ; SREBF1 label at x %.0f-%.0f ; horizontal gap %.0f px"
          % (ba.x0, ba.x1, bs.x0, bs.x1, gap))
    print("labels do not overlap: %s" % (gap > 0))
cap = [t for t in ax.texts if "canonically" in t.get_text()]
if ampk and cap:
    ba = ampk[0].get_window_extent(rend)
    bc = cap[0].get_window_extent(rend)
    print("caption below AMPK: gap %.0f px, inside canvas: %s"
          % (ba.y0 - bc.y1, bc.x0 > 0 and bc.x1 < W))
