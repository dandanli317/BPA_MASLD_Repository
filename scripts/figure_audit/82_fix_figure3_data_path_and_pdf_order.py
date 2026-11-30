# -*- coding: utf-8 -*-
"""82_fix_figure3_data_path_and_pdf_order.py

Two repairs needed before the 600 dpi + PDF upgrade can complete:

1. `02_fix_figure3_enrichment.py` read its input from
   `manuscript/supplemental/Table_S2_Full_KEGG.csv`, which has since moved to
   `_archive/july_intermediates/manuscript_supplemental_legacy/` when the
   supplementary tables were renumbered.  The script therefore aborted; a
   resolver now looks in the live location first and falls back to the archive.

2. The PDF save added by script 81 sat AFTER `plt.close(fig)` in scripts 02, 07
   and 13 (their helpers close the figure before copying the raster).  The PDF
   write is moved in front of the close, where the figure is still live.
"""

import io
import os
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))))


def R(*p):
    return os.path.join(BASE, *p)


def patch(rel, old, new):
    p = R(*rel.split("/"))
    s = open(p, encoding="utf-8").read()
    if new in s and old not in s:
        print("  already  %s" % rel)
        return
    n = s.count(old)
    if n != 1:
        print("  WARN %d match(es) -> %s" % (n, rel))
        return
    open(p, "w", encoding="utf-8", newline="").write(s.replace(old, new))
    print("  patched  %s" % rel)


F3 = "CBI_submission/scripts/figure_audit/02_fix_figure3_enrichment.py"
F6 = "CBI_submission/scripts/figure_audit/07_move_fig6_panelD_to_supplementary.py"
S2 = "CBI_submission/scripts/figure_audit/13_fix_figureS3_virtual_screening.py"

print("1. Figure 3 input-data resolver")
patch(F3,
      "def main():\n"
      "    kegg = pd.read_csv(os.path.join(SUPP_DIR, 'Table_S2_Full_KEGG.csv'))\n"
      "    gobp = pd.read_csv(os.path.join(SUPP_DIR, 'Table_S3_Full_GO_BP.csv'))",
      "def _supp(name):\n"
      "    \"\"\"Locate an enrichment table: live supplementary folder, then archive.\"\"\"\n"
      "    for cand in (os.path.join(SUPP_DIR, name),\n"
      "                 os.path.join(BASE, '_archive', 'july_intermediates',\n"
      "                              'manuscript_supplemental_legacy', name)):\n"
      "        if os.path.isfile(cand):\n"
      "            return cand\n"
      "    raise SystemExit('enrichment table not found: %s' % name)\n"
      "\n"
      "\n"
      "def main():\n"
      "    kegg = pd.read_csv(_supp('Table_S2_Full_KEGG.csv'))\n"
      "    gobp = pd.read_csv(_supp('Table_S3_Full_GO_BP.csv'))")

print("2. PDF saved while the figure is still open")
# Figure 3
patch(F3,
      "    fig.savefig(tmp, dpi=600, facecolor='white')\n"
      "    plt.close(fig)",
      "    fig.savefig(tmp, dpi=600, facecolor='white')\n"
      "    for _d in TARGET_DIRS:\n"
      "        os.makedirs(_d, exist_ok=True)\n"
      "        fig.savefig(os.path.join(_d, 'Figure_3_Enrichment.pdf'),\n"
      "                    facecolor='white')\n"
      "    plt.close(fig)")
patch(F3,
      "        img.save(os.path.join(d, 'Figure_3_Enrichment.tiff'), compression='tiff_lzw')\n"
      "        fig.savefig(os.path.join(d, 'Figure_3_Enrichment.pdf'), facecolor='white')\n",
      "        img.save(os.path.join(d, 'Figure_3_Enrichment.tiff'), compression='tiff_lzw')\n")
# Figure 6 + S3
patch(F6,
      "    fig.savefig(tmp, dpi=600, bbox_inches='tight', facecolor='white')\n"
      "    plt.close(fig)",
      "    fig.savefig(tmp, dpi=600, bbox_inches='tight', facecolor='white')\n"
      "    for _d in TARGET_DIRS:\n"
      "        os.makedirs(_d, exist_ok=True)\n"
      "        fig.savefig(os.path.join(_d, stem + '.pdf'), facecolor='white',\n"
      "                    bbox_inches='tight')\n"
      "    plt.close(fig)")
patch(F6,
      "        img.save(os.path.join(d, stem + '.tiff'), compression='tiff_lzw')\n"
      "        fig.savefig(os.path.join(d, stem + '.pdf'), facecolor='white',\n"
      "                    bbox_inches='tight')\n",
      "        img.save(os.path.join(d, stem + '.tiff'), compression='tiff_lzw')\n")
# Figure S2
patch(S2,
      "    fig.savefig(tmp, dpi=600, bbox_inches='tight', facecolor='white')\n"
      "    plt.close(fig)",
      "    fig.savefig(tmp, dpi=600, bbox_inches='tight', facecolor='white')\n"
      "    for _d in TARGET_DIRS:\n"
      "        os.makedirs(_d, exist_ok=True)\n"
      "        fig.savefig(os.path.join(_d, 'Figure_S2_Virtual_Screening.pdf'),\n"
      "                    bbox_inches='tight', facecolor='white')\n"
      "    plt.close(fig)")
patch(S2,
      "        img.save(os.path.join(d, 'Figure_S2_Virtual_Screening.tiff'), compression='tiff_lzw')\n"
      "        fig.savefig(os.path.join(d, 'Figure_S2_Virtual_Screening.pdf'),\n"
      "                    bbox_inches='tight', facecolor='white')\n"
      "        print('  wrote %s' % os.path.join(d, 'Figure_S3_Virtual_Screening.png/.tiff'))",
      "        img.save(os.path.join(d, 'Figure_S2_Virtual_Screening.tiff'), compression='tiff_lzw')\n"
      "        print('  wrote %s' % os.path.join(d, 'Figure_S2_Virtual_Screening.png/.tiff'))")

print("done")
