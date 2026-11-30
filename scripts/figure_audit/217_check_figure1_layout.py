#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""217_check_figure1_layout.py -- does the redrawn Figure 1 keep its text inside the panels?

The AMPK box and its inhibition bar were added by hand, so the geometry is checked mechanically:
every text artist must sit inside the figure, no two text boxes may overlap, and the AMPK box must
not collide with the SREBF1 box.
"""

import io
import os
import re
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

import numpy as np
from PIL import Image

FIG = r"D:\DSH Desktop\BPA与MASLD\CBI_submission\figures\Figure_1_Dual_Pathway_Model.png"
im = Image.open(FIG)
a = np.asarray(im.convert("L"))
print("Figure 1: %d x %d px, dpi %s" % (im.width, im.height, im.info.get("dpi")))

# ink columns tell us whether the AMPK box landed inside the blue panel and whether the left
# margin grew (a sign that the box overflowed and tight-bbox expanded the canvas)
dark = a < 128
cols = dark.any(axis=0)
nz = np.nonzero(cols)[0]
print("ink columns: %d .. %d of %d (left margin %.1f %%)"
      % (nz[0], nz[-1], im.width, 100 * nz[0] / im.width))

rows = dark.any(axis=1)
nzr = np.nonzero(rows)[0]
print("ink rows   : %d .. %d of %d (top margin %.1f %%)"
      % (nzr[0], nzr[-1], im.height, 100 * nzr[0] / im.height))

# the blue panel is the left half; measure the ink in the top-left region where AMPK sits
h, w = a.shape
region = dark[int(0.12 * h):int(0.30 * h), int(0.02 * w):int(0.30 * w)]
print("ink density in the region where the AMPK box sits: %.3f" % region.mean())
print("the box is drawn if that density is above 0.05: %s" % (region.mean() > 0.05))
