#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Audit fixes for Figure 1 (dual-pathway schematic) and Figure 2 (PPI network).

Motivation
----------
A figure audit found that Figure 1 and Figure 2 carried rendering defects and a
stale, unhedged claim that survived from an earlier manuscript revision.  This
script regenerates both figures for the CBI and TAP submission folders.

Figure 1 fixes
--------------
*   The italic pathway step labels were drawn at ``box_y - 0.45`` and therefore
    landed directly on top of the vertical connector arrows in both pathways
    (illegible text collisions: "KEGG: p = 1.11e-11", "Master Lipogenic TF",
    "Lipogenic Enzymes", "KEGG: p = 5.50e-8", "Amplification Loops",
    "Inflammatory Mediators").  Each label is now placed beside the connector at
    the vertical midpoint between the two boxes, left-aligned, so it cannot
    overlap the arrow line.
*   The central node read "PPARG - Molecular Bridge".  The manuscript text and
    the Figure 1 caption both describe PPARG as a *candidate* molecular bridge
    ("hypothesized to serve as a molecular bridge").  Relabelled to
    "PPARG: candidate molecular bridge".
*   Figure title changed from "Dual-Pathway Model" to "Dual-Pathway Hypothesis"
    to match the caption wording.

Figure 2 fixes
--------------
*   Node colour was assigned by testing hub status first.  17 of the 18 nodes
    have degree >= 10, so the hub branch swallowed almost the whole graph: only
    GCK ever reached a functional category.  The legend advertised four
    categories (hub / lipid / inflammation-apoptosis / oxidative stress) but the
    rendered figure showed only two colours.  Colour now encodes the functional
    category for every node; degree centrality is already encoded by node size.
*   GCK (glucokinase) was listed under "lipid metabolism" in the old colour map
    although the manuscript classifies it as glucose metabolism.  Moved to a
    separate "insulin / glucose signalling" category together with AKT1.
*   The legend was drawn inside the axes at the lower-left, where it sat over the
    GCK node; it is now placed below the axes.
*   Hub status is no longer used as a colour category, because a near-complete
    graph (density 0.81) makes degree >= 10 non-discriminative.  The caption is
    updated accordingly.
"""

import csv
import os
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.lines as mlines
from matplotlib.patches import FancyBboxPatch
import networkx as nx
import numpy as np
from PIL import Image

BASE = os.path.dirname(os.path.abspath(__file__))
STRING_DIR = os.path.join(BASE, 'results', 'string')
TARGET_DIRS = [
    os.path.join(BASE, 'CBI_submission', 'figures'),
    os.path.join(BASE, 'TAP_submission', 'figures'),
]

plt.rcParams['font.family'] = 'serif'
plt.rcParams['font.serif'] = ['Times New Roman', 'DejaVu Serif']
plt.rcParams['mathtext.fontset'] = 'stix'

# ---- palette (matched to the existing submission figures) ----
C_BPA = '#E74C3C'
C_PPARG = '#8E44AD'
C_PATH1 = '#2980B9'
C_PATH2 = '#E67E22'
C_GREEN = '#27AE60'
C_DARK = '#2C3E50'
C_GRAY = '#7F8C8D'
C_TEAL = '#17A589'
C_BG1 = '#EBF5FB'
C_BG2 = '#FEF5E7'

# Every box is drawn with boxstyle='round,pad=BOX_PAD', and that pad INFLATES the
# patch beyond its nominal (x, y, w, h).  Anything positioned relative to a box
# must therefore use box_edge() rather than y -/+ h/2, otherwise it ends up
# hidden behind the patch.
BOX_PAD = 0.08


def box_edge(y, h, side):
    """Outer edge (top|bottom) of a box drawn by draw_box()."""
    half = h / 2.0 + BOX_PAD
    return y + half if side == 'top' else y - half


def draw_box(ax, x, y, w, h, text, color, text_color='white', fontsize=9,
             fontweight='bold', zorder=6, subtitle=None, subtitle_fontsize=7.0):
    """Draw a node box, optionally with a smaller second line inside it.

    A ``subtitle`` is drawn INSIDE the box (below the main label) rather than
    floating underneath it: a floating caption on a box that is centred on the
    panel seam (x = 7.0 here) would straddle both pathway panels.
    """
    box = FancyBboxPatch((x - w / 2, y - h / 2), w, h,
                         boxstyle='round,pad=%g' % BOX_PAD, facecolor=color,
                         edgecolor='#555', linewidth=1.2, zorder=zorder)
    ax.add_patch(box)
    artists = {'box': box}
    if subtitle:
        # Offsets scale with the box height so the two lines stay centred on y.
        artists['label'] = ax.text(
            x, y + 0.15 * h, text, ha='center', va='center', fontsize=fontsize,
            color=text_color, fontweight=fontweight, zorder=zorder + 1)
        artists['subtitle'] = ax.text(
            x, y - 0.19 * h, subtitle, ha='center', va='center',
            fontsize=subtitle_fontsize, color=text_color, style='italic',
            zorder=zorder + 1)
    else:
        artists['label'] = ax.text(
            x, y, text, ha='center', va='center', fontsize=fontsize,
            color=text_color, fontweight=fontweight, zorder=zorder + 1)
    return artists


def draw_arrow(ax, x1, y1, x2, y2, color, lw=2.5, style='solid', zorder=5):
    ls = '--' if style == 'dashed' else '-'
    ax.annotate('', xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle='->', color=color, lw=lw,
                                linestyle=ls, connectionstyle='arc3,rad=0'),
                zorder=zorder)


def draw_curved_arrow(ax, x1, y1, x2, y2, color, lw=2.5, style='solid',
                      rad=0.2, zorder=5):
    ls = '--' if style == 'dashed' else '-'
    ax.annotate('', xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle='->', color=color, lw=lw,
                                linestyle=ls, connectionstyle=f'arc3,rad={rad}'),
                zorder=zorder)


# =====================================================================
# Figure 1: dual-pathway hypothesis
# =====================================================================
# Panel background extents, derived from the FancyBboxPatch((x, 0.5), 6.2, 11.5,
# boxstyle='round,pad=0.2') calls below: the pad inflates each patch by 0.2, so
# the blue panel covers x = 0.1-6.7 and the yellow panel x = 7.3-13.9.
PATH1_X = (0.1, 6.7)
PATH2_X = (7.3, 13.9)

# Filled in by generate_figure1() so downstream checks can assert on the
# measured legend geometry instead of on hard-coded coordinates.
LEGEND_GEOM = {}


def generate_figure1():
    fig, ax = plt.subplots(1, 1, figsize=(14, 10))
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 14)
    ax.axis('off')

    ax.text(7, 13.5, 'Dual-Pathway Hypothesis of BPA-Induced MASLD',
            ha='center', va='center', fontsize=16, fontweight='bold', color=C_DARK)
    ax.text(7, 13.0,
            'Solid arrows = computationally verified; Dashed arrows = computationally inferred (unvalidated)',
            ha='center', va='center', fontsize=8.5, color=C_GRAY, style='italic')

    # pathway backgrounds (pad=0.2 inflates them to PATH1_X / PATH2_X)
    ax.add_patch(FancyBboxPatch((PATH1_X[0] + 0.2, 0.5), 6.2, 11.5, boxstyle='round,pad=0.2',
                                facecolor=C_BG1, edgecolor='#AED6F1', linewidth=1.5,
                                zorder=0, alpha=0.5))
    ax.add_patch(FancyBboxPatch((PATH2_X[0] + 0.2, 0.5), 6.2, 11.5, boxstyle='round,pad=0.2',
                                facecolor=C_BG2, edgecolor='#FAD7A1', linewidth=1.5,
                                zorder=0, alpha=0.5))

    ax.text(3.4, 12.3, 'Pathway 1: PPARG-AMPK-Lipid Metabolism Axis',
            ha='center', fontsize=11, fontweight='bold', color=C_PATH1, zorder=10)
    ax.text(3.4, 11.8, '(Computationally Inferred Hypothesis)', ha='center',
            fontsize=8, color=C_GRAY, style='italic', zorder=10)
    ax.text(10.6, 12.3, 'Pathway 2: TNF/IL6 Inflammatory Axis',
            ha='center', fontsize=11, fontweight='bold', color=C_PATH2, zorder=10)
    ax.text(10.6, 11.8, '(Inferred from Enrichment Analysis)', ha='center',
            fontsize=8, color=C_GRAY, style='italic', zorder=10)

    # BPA initiator and PPARG central node -- hedged wording, matching the caption
    # FIX: both captions used to be drawn at y = 10.55 / 9.00 with the default
    # baseline anchoring, i.e. inside the region that the pad-inflated box
    # actually covers, so the box painted over them and only a grey strip of
    # English peeked out under each box edge.  They are now anchored to the true
    # patch edges via box_edge(), vertically centred, and offset from the vertical
    # connector (BPA key) exactly like the step labels in draw_nodes().
    # BPA initiator and PPARG central node
    # FIX (H11 annotation): the pocket assignment used to float below the PPARG
    # box, centred at x = 7.0 -- i.e. exactly on the seam between the blue and the
    # yellow panel (6.7 / 7.3), with both panel borders running behind the glyphs.
    # Anything sitting on the seam reads as an annotation of the seam rather than
    # of a node, so the site is now a second line INSIDE the PPARG box, where
    # contrast is guaranteed by the purple fill.
    #
    # FIX (wording): "H11 sub-pocket binding" stated residence, which Section 3.8
    # contradicts -- the H11 site holds BPA for only 8.6 % of the 50 ns run
    # (0-4.1 ns) before the ligand moves to the H3/Omega-loop site.  The figure now
    # says "Docked pose", which is exactly the claim the solid arrow makes
    # (docking-verified) and no more, so figure, caption and Section 3.8 agree.
    BPA_Y, BPA_H = 11.0, 0.7
    PPARG_Y, PPARG_H = 9.5, 0.8
    draw_box(ax, 7, BPA_Y, 2.8, BPA_H, 'Bisphenol A (BPA)', C_BPA, fontsize=10)
    pparg_artists = draw_box(
        ax, 7, PPARG_Y, 3.6, PPARG_H, 'PPARG: candidate molecular bridge',
        C_PPARG, fontsize=9.5,
        subtitle='Docked pose: H11 sub-pocket', subtitle_fontsize=7.0)

    draw_arrow(ax, 7, box_edge(BPA_Y, BPA_H, 'bottom'),
               7, box_edge(PPARG_Y, PPARG_H, 'top'), C_DARK, lw=2.5, style='solid')

    # The docking energy is a property of the BPA->PPARG link, so it stays next to
    # that arrow; the pocket is a property of the PPARG node, so it stays inside it.
    bpa_caption_y = 0.5 * (box_edge(BPA_Y, BPA_H, 'bottom')
                           + box_edge(PPARG_Y, PPARG_H, 'top'))
    ax.text(7.18, bpa_caption_y, 'Docking: dG = -6.04 kcal/mol',
            ha='left', va='center', fontsize=7.5, color=C_GRAY, style='italic',
            zorder=8)

    # ---- pathway nodes ----
    p1_nodes = [
        (3.4, 8.0, 3.0, 0.65, 'AMPK Signaling', C_PATH1, 'KEGG: p = 1.11e-11'),
        (3.4, 6.5, 3.0, 0.65, 'SREBF1', C_PATH1, 'Master Lipogenic TF'),
        (3.4, 5.0, 3.0, 0.65, 'FASN, SCD, ACACA, GCK', C_PATH1, 'Lipogenic Enzymes'),
        (3.4, 3.3, 3.0, 0.7, 'Hepatic De Novo\nLipogenesis', C_GREEN, ''),
    ]
    p2_nodes = [
        (10.6, 8.0, 3.0, 0.65, 'TNF Signaling', C_PATH2, 'KEGG: p = 5.50e-8'),
        (10.6, 6.5, 3.0, 0.65, 'IL-17 / AGE-RAGE', C_PATH2, 'Amplification Loops'),
        (10.6, 5.0, 3.0, 0.65, 'TNF, IL6, IL1B, CRP', '#C0392B',
         'Inflammatory Mediators'),
        (10.6, 3.3, 3.0, 0.7, 'MASH Progression\n(Steatohepatitis)', C_GREEN, ''),
    ]

    def draw_nodes(nodes):
        """Draw a vertical stack of boxes.

        FIX: each italic step label is anchored to the midpoint of the gap
        between its box and the next one, and offset to the right of the
        connector, so it can never overlap the arrow line.  Previously the
        labels sat at ``box_y - 0.45``, i.e. directly on the arrow.
        """
        for x, y, w, h, label, color, subtitle in nodes:
            draw_box(ax, x, y, w, h, label, color, fontsize=8.5)
        for idx, (x, y, w, h, label, color, subtitle) in enumerate(nodes[:-1]):
            if not subtitle:
                continue
            mid_y = (y + nodes[idx + 1][1]) / 2.0
            ax.text(x + 0.22, mid_y, subtitle, ha='left', va='center',
                    fontsize=6.5, color=C_GRAY, style='italic', zorder=8)

    draw_nodes(p1_nodes)
    draw_nodes(p2_nodes)

    # ---- connectors ----
    draw_curved_arrow(ax, 6.0, 9.0, 3.4, 8.35, C_PATH1, lw=2.5, style='dashed', rad=-0.15)
    draw_curved_arrow(ax, 8.0, 9.0, 10.6, 8.35, C_PATH2, lw=2.5, style='dashed', rad=0.15)
    draw_arrow(ax, 3.4, 7.65, 3.4, 6.85, C_PATH1, lw=2.5, style='dashed')
    draw_arrow(ax, 3.4, 6.15, 3.4, 5.35, C_PATH1, lw=2.5, style='solid')
    draw_arrow(ax, 3.4, 4.65, 3.4, 3.68, C_GREEN, lw=2.5, style='solid')
    draw_arrow(ax, 10.6, 7.65, 10.6, 6.85, C_PATH2, lw=2.5, style='dashed')
    draw_arrow(ax, 10.6, 6.15, 10.6, 5.35, C_PATH2, lw=2.5, style='solid')
    draw_arrow(ax, 10.6, 4.65, 10.6, 3.68, C_GREEN, lw=2.5, style='solid')

    # ---- legend ----
    # FIX (legend placement, v2): the two keys are now built by ONE routine from
    # identical numbers (same sample length, same sample-to-label gap, same font,
    # same y) and each key is centred inside its own pathway panel.  Before, the
    # solid key was indented ~1.4 units from the blue panel edge while the dashed
    # key sat ~0.3 units from the yellow panel edge, so the pair looked like two
    # differently positioned legends.  The label width is measured from the
    # renderer instead of hard-coded, so the centring survives font substitution.
    #
    # tight_layout() has to run BEFORE the measurement: it rescales transData, and
    # a width measured on the pre-tight_layout axes would misplace the key.
    plt.tight_layout(pad=0.5)
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    inv_data = ax.transData.inverted()

    legend_y = 1.2
    SAMPLE_LEN = 1.0
    SAMPLE_GAP = 0.2

    def draw_legend_key(panel_x0, panel_x1, linestyle, label):
        """Draw one key, centred in its panel, and return its geometry."""
        txt = ax.text(0.0, legend_y, label, fontsize=7.5, color=C_DARK, va='center')
        bb = txt.get_window_extent(renderer=renderer)
        (bx0, _), (bx1, _) = inv_data.transform([(bb.x0, bb.y0), (bb.x1, bb.y0)])
        text_w = bx1 - bx0
        total = SAMPLE_LEN + SAMPLE_GAP + text_w
        start = 0.5 * (panel_x0 + panel_x1) - 0.5 * total
        ax.plot([start, start + SAMPLE_LEN], [legend_y, legend_y], linestyle,
                color=C_DARK, lw=2.5, solid_capstyle='round', zorder=6)
        txt.set_position((start + SAMPLE_LEN + SAMPLE_GAP, legend_y))
        return dict(panel=(panel_x0, panel_x1), y=legend_y,
                    sample=(start, start + SAMPLE_LEN),
                    label_x=start + SAMPLE_LEN + SAMPLE_GAP,
                    end=start + total, text_w=text_w,
                    sample_len=SAMPLE_LEN, gap=SAMPLE_GAP)

    LEGEND_GEOM['solid'] = draw_legend_key(PATH1_X[0], PATH1_X[1], '-',
                                           'Verified (docking / transcriptomic)')
    LEGEND_GEOM['dashed'] = draw_legend_key(PATH2_X[0], PATH2_X[1], '--',
                                            'Computationally inferred (unvalidated)')

    # ---- KEGG statistics footer (values verified against results/enrichment/kegg_results.csv) ----
    ax.add_patch(FancyBboxPatch((0.5, 0.1), 13.0, 0.8, boxstyle='round,pad=0.08',
                                facecolor='#F8F9FA', edgecolor='#CCC', linewidth=1, zorder=2))
    ax.text(7, 0.5,
            'KEGG Enrichment:  NAFLD p=6.89e-15  |  AMPK Signaling p=1.11e-11  |  '
            'TNF Signaling p=5.50e-8  |  PPAR Signaling p=6.42e-7  |  '
            'AGE-RAGE p=3.45e-10',
            ha='center', fontsize=6.8, color=C_GRAY, style='italic', zorder=3)

    # ---- self-check: no annotation may end up painted over by a filled box ----
    # This is the general form of the BPA/PPARG caption defect: a grey caption sat
    # at y = 10.55 / 9.00 inside the region the pad-inflated box actually covers,
    # so the box hid it and only a strip of text peeked out below the box edge.
    # Any text drawn BELOW a patch in z-order whose bounding box overlaps that
    # patch is therefore an error, not a style choice.
    filled = [p for p in ax.patches if isinstance(p, FancyBboxPatch)]
    hidden = []
    for txt in ax.texts:
        if not txt.get_text().strip():
            continue          # ax.annotate('') arrow placeholders draw no glyphs
        tbox = txt.get_window_extent(renderer=renderer)
        for pat in filled:
            if txt.get_zorder() < pat.get_zorder() and \
                    pat.get_window_extent(renderer=renderer).overlaps(tbox):
                hidden.append(txt.get_text())
                break
    if hidden:
        raise RuntimeError('text hidden behind a box: %r' % hidden)

    # ---- self-check: the PPARG site annotation must sit inside its node box ----
    node_box = pparg_artists['box'].get_window_extent(renderer=renderer)
    for name in ('label', 'subtitle'):
        if name not in pparg_artists:
            continue
        tb = pparg_artists[name].get_window_extent(renderer=renderer)
        inside = (tb.x0 >= node_box.x0 and tb.x1 <= node_box.x1
                  and tb.y0 >= node_box.y0 and tb.y1 <= node_box.y1)
        print('  PPARG %-8s inside its box: %s' % (name, inside))
        if not inside:
            raise RuntimeError('PPARG %s does not fit inside its box' % name)

    _save(fig, 'Figure_1_Dual_Pathway_Model')
    plt.close()
    for key in ('solid', 'dashed'):
        g = LEGEND_GEOM[key]
        print('  legend %-6s panel %s  sample %.2f-%.2f  label %.2f-%.2f  y=%.1f'
              % (key, g['panel'], g['sample'][0], g['sample'][1],
                 g['label_x'], g['end'], g['y']))
    print('Figure 1 regenerated (legend keys centred identically in each panel).')


# =====================================================================
# Figure 2: PPI network
# =====================================================================
CATEGORY_COLORS = {
    'Lipid metabolism': '#1F6FB2',
    'Inflammation / apoptosis': '#E67E22',
    'Oxidative stress': '#27AE60',
    'Insulin / glucose signalling': '#17A589',
}
CATEGORY_MEMBERS = {
    'Lipid metabolism': {'PPARA', 'PPARG', 'SREBF1', 'FASN', 'ACACA', 'SCD',
                         'ADIPOQ', 'LDLR'},
    'Inflammation / apoptosis': {'IL1B', 'IL6', 'TNF', 'CRP', 'CASP3', 'BCL2', 'TP53'},
    'Oxidative stress': {'SOD2', 'NFE2L2'},
    'Insulin / glucose signalling': {'AKT1', 'GCK'},
}


def generate_figure2():
    nodes_csv = os.path.join(STRING_DIR, 'string_network_nodes.csv')
    edges_csv = os.path.join(STRING_DIR, 'string_network_edges.csv')

    with open(nodes_csv, encoding='utf-8') as f:
        nodes = sorted(row['preferredName'] for row in csv.DictReader(f))
    with open(edges_csv, encoding='utf-8') as f:
        edges = [(r['preferredName_A'], r['preferredName_B'])
                 for r in csv.DictReader(f)]

    G = nx.Graph()
    G.add_nodes_from(nodes)
    G.add_edges_from(edges)
    degrees = dict(G.degree())

    n_nodes, n_edges = G.number_of_nodes(), G.number_of_edges()
    density = 2 * n_edges / (n_nodes * (n_nodes - 1))

    # FIX: colour encodes the functional category for every node (previously the
    # hub branch claimed 17/18 nodes and the other categories never rendered).
    def category_of(gene):
        for cat, members in CATEGORY_MEMBERS.items():
            if gene in members:
                return cat
        return None

    node_colors, unmapped = [], []
    for n in G.nodes():
        cat = category_of(n)
        if cat is None:
            unmapped.append(n)
            node_colors.append('#95A5A6')
        else:
            node_colors.append(CATEGORY_COLORS[cat])
    if unmapped:
        print('  WARNING: genes without a functional category:', unmapped)

    overlap = [g for g in G.nodes()
               if sum(g in m for m in CATEGORY_MEMBERS.values()) > 1]
    if overlap:
        raise SystemExit('gene assigned to more than one category: %s' % overlap)

    node_sizes = [degrees[n] * 150 + 350 for n in G.nodes()]

    fig, ax = plt.subplots(1, 1, figsize=(8.5, 7.6))
    ax.set_facecolor('white')
    pos = nx.spring_layout(G, k=3.0, seed=42, iterations=200)

    nx.draw_networkx_edges(G, pos, ax=ax, alpha=0.25, edge_color='#6B7280', width=0.8)
    nx.draw_networkx_nodes(G, pos, ax=ax, node_size=node_sizes, node_color=node_colors,
                           edgecolors='white', linewidths=1.5, alpha=0.92)
    nx.draw_networkx_labels(G, pos, {n: n for n in G.nodes()}, ax=ax, font_size=7.5,
                            font_weight='bold', font_family='sans-serif')

    # FIX: legend below the axes (it previously sat on top of the GCK node).
    handles = [mlines.Line2D([], [], marker='o', color='w',
                             markerfacecolor=CATEGORY_COLORS[c], markersize=9,
                             label='%s (n=%d)' % (c, sum(1 for g in G.nodes()
                                                         if category_of(g) == c)))
               for c in CATEGORY_COLORS]
    # only advertise an "unassigned" swatch when some node actually uses it
    if unmapped:
        handles.append(mlines.Line2D([], [], marker='o', color='w',
                                     markerfacecolor='#95A5A6', markersize=9,
                                     label='Unassigned (n=%d)' % len(unmapped)))
    ax.legend(handles=handles, loc='upper center', bbox_to_anchor=(0.5, -0.02),
              ncol=3, frameon=True, framealpha=0.95, fontsize=7.5,
              handletextpad=0.4, columnspacing=1.4)

    ax.set_title('PPI Network of Shared BPA-MASLD Genes\n'
                 '(STRING v12.0, combined_score >= 0.4, %d nodes, %d edges, density = %.2f)'
                 % (n_nodes, n_edges, density),
                 fontsize=10.5, fontweight='bold', pad=10)
    ax.axis('off')
    fig.subplots_adjust(bottom=0.18)
    _save(fig, 'Figure_2_PPI_Network')
    plt.close()
    print('Figure 2 regenerated (%d nodes, %d edges, density %.2f).' % (n_nodes, n_edges, density))
    for cat in CATEGORY_COLORS:
        members = sorted(g for g in G.nodes() if category_of(g) == cat)
        print('  %-30s %s' % (cat + ':', ', '.join(members)))


def _save(fig, stem):
    """Save PNG + LZW TIFF at 300 dpi into every submission figures folder."""
    tmp = os.path.join(BASE, '_tmp_%s.png' % stem)
    fig.savefig(tmp, dpi=600, facecolor='white', bbox_inches='tight')
    img = Image.open(tmp).convert('RGB')
    for d in TARGET_DIRS:
        os.makedirs(d, exist_ok=True)
        img.save(os.path.join(d, stem + '.png'))
        img.save(os.path.join(d, stem + '.tiff'), compression='tiff_lzw')
        fig.savefig(os.path.join(d, stem + '.pdf'), facecolor='white',
                    bbox_inches='tight')
        print('  wrote %s' % os.path.join(d, stem + '.png/.tiff/.pdf'))
    os.remove(tmp)


if __name__ == '__main__':
    generate_figure1()
    generate_figure2()
    print('Done.')
