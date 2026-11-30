#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""216_B6_ampk_direction.py -- stop drawing AMPK as a positive upstream step of lipogenesis.

Canonical AMPK signalling inhibits acetyl-CoA carboxylase and suppresses SREBP-1c, so an
"AMPK to SREBF1 to lipogenic enzymes" chain has the sign of the AMPK step inverted. The data still
support two things: PPARG engagement and SREBF1-driven lipogenic enzymes (the enrichment plus the
cohort transcriptomics), and a strongly enriched AMPK term in the curated set (rank 3,
p = 1.11e-11).

So the figure is redrawn as

    PPARG --dashed--> SREBF1 --solid--> FASN, SCD, ACACA, GCK --solid--> de novo lipogenesis

with AMPK as a separate box to the left of SREBF1 carrying a dashed inhibition (T-bar) connector,
labelled as enriched but canonically opposing. The text is changed to match in three places.
"""

import io
import os
import re
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = r"D:\DSH Desktop\BPA与MASLD"
GEN = os.path.join(BASE, "CBI_submission", "scripts", "figure_audit", "01_fix_figures_1_2.py")

s = open(GEN, encoding="utf-8").read()

# ---------------------------------------------------------------- 1. pathway-1 stack
OLD_NODES = """    p1_nodes = [
        (3.4, 8.0, 3.0, 0.65, 'AMPK Signaling', C_PATH1, 'KEGG: p = 1.11e-11'),
        (3.4, 6.5, 3.0, 0.65, 'SREBF1', C_PATH1, 'Master Lipogenic TF'),
        (3.4, 5.0, 3.0, 0.65, 'FASN, SCD, ACACA, GCK', C_PATH1, 'Lipogenic Enzymes'),
        (3.4, 3.3, 3.0, 0.7, 'Hepatic De Novo\\nLipogenesis', C_GREEN, ''),
    ]"""
NEW_NODES = """    # AMPK is not a positive upstream step: canonical AMPK signalling inhibits ACC and
    # suppresses SREBP-1c, so it is drawn as a separate, opposing module (see below) and the
    # chain keeps only the steps the data support.
    p1_nodes = [
        (3.4, 8.0, 3.0, 0.65, 'SREBF1', C_PATH1, 'Master Lipogenic TF'),
        (3.4, 6.5, 3.0, 0.65, 'FASN, SCD, ACACA, GCK', C_PATH1, 'Lipogenic Enzymes'),
        (3.4, 4.6, 3.0, 0.7, 'Hepatic De Novo\\nLipogenesis', C_GREEN, ''),
    ]"""
assert OLD_NODES in s, "pathway-1 node block not found"
s = s.replace(OLD_NODES, NEW_NODES)

# ---------------------------------------------------------------- 2. connectors
OLD_CONN = """    draw_arrow(ax, 3.4, 7.65, 3.4, 6.85, C_PATH1, lw=2.5, style='dashed')
    draw_arrow(ax, 3.4, 6.15, 3.4, 5.35, C_PATH1, lw=2.5, style='solid')
    draw_arrow(ax, 3.4, 4.65, 3.4, 3.68, C_GREEN, lw=2.5, style='solid')"""
NEW_CONN = """    draw_arrow(ax, 3.4, 7.65, 3.4, 6.85, C_PATH1, lw=2.5, style='solid')
    draw_arrow(ax, 3.4, 6.15, 3.4, 4.98, C_GREEN, lw=2.5, style='solid')

    # AMPK: enriched in the curated set but canonically opposing, drawn with an inhibition bar
    draw_box(ax, 1.05, 8.0, 1.75, 0.9, 'AMPK', C_GRAY, '', fontsize=8.0)
    ax.plot([1.95, 2.35], [8.0, 8.0], ls='--', lw=2.0, color=C_GRAY, zorder=6)
    ax.plot([2.35, 2.35], [7.85, 8.15], lw=2.0, color=C_GRAY, zorder=6)
    ax.text(1.05, 7.32, 'enriched, but canonically\\nopposes this module',
            ha='center', va='top', fontsize=6.2, color=C_GRAY, style='italic', zorder=8)"""
assert OLD_CONN in s, "connector block not found"
s = s.replace(OLD_CONN, NEW_CONN)

open(GEN, "w", encoding="utf-8", newline="").write(s)
print("figure 1 generator updated")

# ---------------------------------------------------------------- 3. the manuscript text
MAN = [os.path.join(BASE, "CBI_submission", "manuscript", "CBI_manuscript.html"),
       os.path.join(BASE, "TAP_submission", "manuscript", "TAP_manuscript_trimmed.html")]

CHAIN_OLD = ("BPA-PPARG binding in the Cys285/\u03a9 region \u2192 AMPK activation \u2192 "
             "SREBF1-mediated upregulation of lipogenic enzymes including FASN, SCD, ACACA, and "
             "GCK.")
CHAIN_NEW = ("BPA-PPARG binding in the Cys285/\u03a9 region \u2192 SREBF1-mediated upregulation of "
             "lipogenic enzymes including FASN, SCD, ACACA and GCK. AMPK signalling is the third "
             "most enriched term in the curated set, but its canonical action is to inhibit "
             "acetyl-CoA carboxylase and to suppress SREBP-1c, so an AMPK step would be expected to "
             "oppose this module rather than drive it; whether BPA-PPARG engagement activates AMPK, "
             "bypasses it, or is braked by it is not resolved by these data.")

CAP_OLD = ("via the AMPK\u2013SREBF1 cascade (dashed arrows)")
CAP_NEW = ("via SREBF1 (dashed arrows), with AMPK signalling enriched in the same gene set but "
           "drawn as a canonical brake on this module rather than as an upstream activator")

AUX_OLD = ("Whether these biochemical properties translate into functionally distinct "
           "transcriptional outcomes")
AUX_NEW = ("Whether these biochemical properties translate into functionally distinct "
           "transcriptional outcomes")

for path in MAN:
    s2 = open(path, encoding="utf-8").read()
    label = os.path.basename(path)
    done = []
    for old, new in ((CHAIN_OLD, CHAIN_NEW), (CAP_OLD, CAP_NEW)):
        if new in s2:
            continue
        n = s2.count(old)
        if n:
            s2 = s2.replace(old, new)
            done.append("%d x %s" % (n, old[:40]))
    open(path, "w", encoding="utf-8", newline="").write(s2)
    print("%-34s %s" % (label, "; ".join(done) or "no change"))
