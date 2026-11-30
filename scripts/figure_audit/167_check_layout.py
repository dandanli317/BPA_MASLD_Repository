#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""167_check_layout.py -- catch crowding after the re-layout, without looking at the image.

For each generator the figures are built in-process (savefig is intercepted) and the artists are
inspected:

  * any text that extends outside the figure canvas  -> would be clipped
  * pairs of text boxes that overlap                  -> labels colliding after the shrink
  * the plotting area left over for the data          -> too little room means the canvas is too
                                                         small for that content

Nothing here judges aesthetics; it only flags the mechanical failures that the re-layout can
cause, so that they can be fixed before the figures are delivered.
"""

import io
import os
import sys
import traceback

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE = r"D:\DSH Desktop\BPA与MASLD"
FA = os.path.join(BASE, "CBI_submission", "scripts", "figure_audit")

GEN = [("Figure 3", os.path.join(FA, "02_fix_figure3_enrichment.py")),
       ("Figure 4", os.path.join(FA, "162_figure4_ribbon.py")),
       ("Figure 6 / S3", os.path.join(FA, "07_move_fig6_panelD_to_supplementary.py")),
       ("Figure S2", os.path.join(FA, "13_fix_figureS3_virtual_screening.py"))]

_orig_close = plt.close
_captured = []


def fake_close(*a, **k):
    for num in plt.get_fignums():
        _captured.append(plt.figure(num))


plt.close = fake_close


def analyse(fig, label):
    fig.canvas.draw()
    rend = fig.canvas.get_renderer()
    W, H = fig.canvas.get_width_height()
    texts = []
    for ax in fig.get_axes():
        for t in ax.get_xticklabels() + ax.get_yticklabels():
            if t.get_text().strip():
                texts.append((t.get_text(), t.get_window_extent(rend)))
        for t in [ax.title, ax.xaxis.label, ax.yaxis.label]:
            if t.get_text().strip():
                texts.append((t.get_text(), t.get_window_extent(rend)))
        for t in ax.texts:
            if t.get_text().strip():
                texts.append((t.get_text(), t.get_window_extent(rend)))
        leg = ax.get_legend()
        if leg is not None:
            texts.append(("<legend>", leg.get_window_extent(rend)))
    for t in fig.texts:
        if t.get_text().strip():
            texts.append((t.get_text()[:20], t.get_window_extent(rend)))

    outside = [t for t, bb in texts if bb.x0 < -1 or bb.y0 < -1 or bb.x1 > W + 1 or bb.y1 > H + 1]

    overl = []
    for i in range(len(texts)):
        for j in range(i + 1, len(texts)):
            a, b = texts[i][1], texts[j][1]
            if a.x0 < b.x1 - 2 and b.x0 < a.x1 - 2 and a.y0 < b.y1 - 2 and b.y0 < a.y1 - 2:
                overl.append((texts[i][0][:22], texts[j][0][:22]))

    widths = [ax.get_position().width for ax in fig.get_axes()]
    print("  %-14s %d text item(s); outside canvas: %d; overlapping pairs: %d; "
          "narrowest axes %.0f %% of width"
          % (label, len(texts), len(outside), len(overl), 100 * min(widths) if widths else 0))
    for t in outside[:4]:
        print("        OUTSIDE: %r" % t[:40])
    for o in overl[:5]:
        print("        OVERLAP: %r x %r" % o)


print("layout check after the 180 mm re-layout")
for label, path in GEN:
    _captured.clear()
    before = set(plt.get_fignums())
    try:
        src = open(path, encoding="utf-8").read()
        ns = {"__name__": "__main__", "__file__": path}
        exec(compile(src, path, "exec"), ns)
    except Exception:
        print("  %-14s FAILED to build: %s" % (label, traceback.format_exc().splitlines()[-1]))
        continue
    figs = _captured or [plt.figure(n) for n in plt.get_fignums() if n not in before]
    seen = set()
    for k, fig in enumerate(figs):
        if id(fig) in seen:
            continue
        seen.add(id(fig))
        if not fig.get_axes():
            continue
        analyse(fig, label if k == 0 else "%s #%d" % (label, k))
        _orig_close(fig)

plt.close = _orig_close
