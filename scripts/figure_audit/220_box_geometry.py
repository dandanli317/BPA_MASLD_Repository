# -*- coding: utf-8 -*-
"""Report the bounding boxes of the two boxes so the collision is measurable, not eyeballed."""

import io
import os
import sys
import types

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

import matplotlib
matplotlib.use("Agg")

BASE = r"D:\DSH Desktop\BPA与MASLD"
GEN = os.path.join(BASE, "CBI_submission", "scripts", "figure_audit", "01_fix_figures_1_2.py")
src = open(GEN, encoding="utf-8").read()
mod = types.ModuleType("fig12")
mod.__file__ = GEN
exec(compile(src, GEN, "exec"), mod.__dict__)

captured = []
mod._save = lambda fig, name, *a, **k: captured.append(fig)
mod.generate_figure1()
fig = captured[0]
ax = fig.get_axes()[0]

boxes = []
for patch in ax.patches:
    if patch.__class__.__name__ == "FancyBboxPatch":
        bb = patch.get_bbox()
        boxes.append((bb.x0, bb.x1, bb.y0, bb.y1))

print("boxes in the pathway-1 column (sorted by x0):")
for b in sorted(boxes):
    print("   x %.2f - %.2f   y %.2f - %.2f" % b)

# the two we care about: the narrow left box (AMPK) and the wide SREBF1 box at the same height
ampk = [b for b in boxes if (b[1] - b[0]) < 1.5 and 7.4 < b[2] < 8.4]
srebf = [b for b in boxes if (b[1] - b[0]) > 2.5 and 7.4 < b[2] < 8.4]
if ampk and srebf:
    a, s = ampk[0], srebf[0]
    print("\nAMPK box  : x %.2f - %.2f" % (a[0], a[1]))
    print("SREBF1 box: x %.2f - %.2f" % (s[0], s[1]))
    print("horizontal gap: %.2f data units (positive means no overlap)" % (s[0] - a[1]))
