# -*- coding: utf-8 -*-
"""Locate the AMPK box in the rendered Figure 1 by its fill colour, and check where it sits."""

import io
import sys

import numpy as np
from PIL import Image

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

FIG = r"D:\DSH Desktop\BPA与MASLD\CBI_submission\figures\Figure_1_Dual_Pathway_Model.png"
im = Image.open(FIG).convert("RGB")
a = np.asarray(im)
h, w, _ = a.shape
print("figure: %d x %d px" % (w, h))

target = np.array([0x7F, 0x8C, 0x8D])          # C_GRAY
d = np.abs(a.astype(int) - target[None, None, :]).sum(axis=2)
mask = d < 30
print("pixels matching C_GRAY: %d (%.3f %%)" % (mask.sum(), 100 * mask.mean()))

if mask.sum():
    rows = np.nonzero(mask.any(axis=1))[0]
    cols = np.nonzero(mask.any(axis=0))[0]
    print("C_GRAY extent: rows %d-%d (%.1f-%.1f %% of height), cols %d-%d (%.1f-%.1f %% of width)"
          % (rows[0], rows[-1], 100 * rows[0] / h, 100 * rows[-1] / h,
             cols[0], cols[-1], 100 * cols[0] / w, 100 * cols[-1] / w))

    # the AMPK box is the compact block on the left; report the densest 200-row band
    band = mask.sum(axis=1)
    top = int(np.argmax(np.convolve(band, np.ones(200), mode="same")))
    seg = mask[max(0, top - 100): top + 100]
    c = np.nonzero(seg.any(axis=0))[0]
    print("densest C_GRAY band centred at row %d; columns %d-%d -> x %.1f-%.1f %% of width"
          % (top, c[0], c[-1], 100 * c[0] / w, 100 * c[-1] / w))
    print("vertical position: %.1f %% from the top" % (100 * top / h))
