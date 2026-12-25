#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""266_add_box_sweep_to_papers.py -- put the search-box centre sweep into both papers.

Adds

  * a Methods paragraph in Section 2.2.2 describing the sweep
  * a Results paragraph in Section 3.6 with the measured numbers
  * Supplementary Figure S6 to the supplement, with its legend
  * the S6 entry to the Supplementary Material list in the main text
  * the corresponding updates to the verifier (13 figures x 3 = 39 files)

All numbers come from results/docking/box_centre_sweep.md (script 264).
"""

import io
import os
import re
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = r"D:\DSH Desktop\BPA与MASLD"
MAN = [os.path.join(BASE, "CBI_submission", "manuscript", "CBI_manuscript.html"),
       os.path.join(BASE, "TAP_submission", "manuscript", "TAP_manuscript_trimmed.html")]
SUP = [os.path.join(BASE, "CBI_submission", "supplementary", "supplementary_materials.html"),
       os.path.join(BASE, "TAP_submission", "supplementary", "supplementary_materials.html")]

METHODS = """

<p class="no-indent">
The dependence of both docking outcomes on the search box was measured directly. The box centre was
moved in five equal steps along the 20.2 \u00c5 line joining the validated centre (f = 0) and the
midpoint of the two BRL-49653 copies (f = 1), and two further centres were displaced by the same
10.1 \u00c5 perpendicular to that line as direction controls. Every centre used the receptor with its
crystallographic waters, a 20 \u00c5 box, exhaustiveness 32 and five seeds (three for the
perpendicular centres); BRL-49653 and BPA were docked at each (Supplementary Figure S6).
</p>
"""

RESULTS = """

<p class="no-indent">
The sweep locates the onset of the artefact (Supplementary Figure S6). With the box centred on the
crystallographic ligand, all five seeds recovered the BRL-49653 pose to within 2 \u00c5 (mean 1.56 \u00c5,
Table 1). A displacement of 5.0 \u00c5 left one seed of five passing (mean 2.19 \u00c5), and at 10.1 \u00c5,
half the box width, none passed (mean 2.65 \u00c5). At 15.1 and 20.2 \u00c5 the crystallographic ligand
centroid lay outside the box, and the closest returned pose was then 17.0 and 23.2 \u00c5 away. The
docked BPA pose broke at the same point: it stayed within 2.7 \u00c5 of the crystallographic BPA up to a
10.1 \u00c5 displacement, then moved 15.1 and 26.0 \u00c5 from it, onto the H11 face. The two perpendicular
centres, each 14.3 \u00c5 from the ligand centroid and therefore also outside the box, failed in the
same way (0 of 3 seeds passing; 15.8 to 17.0 \u00c5; BPA displaced 16.4 to 17.1 \u00c5). The failure is
therefore governed by the ligand leaving the box rather than by the direction of the offset, and the
re-docking control identifies it before any ligand of interest is docked.
</p>
"""

S6_LEGEND = """<h2>Figure S6. Search-Box Centre Sweep</h2>
<div class="figure">
  <img src="../figures/Figure_S6_box_centre_sweep.png" alt="Box-centre sweep">
  <p class="fig-cap"><strong>Figure S6.</strong> Dependence of both docking outcomes on the position of the search-box centre. The centre was displaced in five steps from the crystallographic ligand centroid (0 \u00c5) to the midpoint of the two BRL-49653 copies of 2PRG (20.2 \u00c5); two perpendicular controls are shown as grey squares (14.3 \u00c5 from the ligand centroid). (A) Heavy-atom RMSD of the top-ranked BRL-49653 pose to the crystallographic pose, mean of five seeds (three for the perpendicular controls); labels give the number of seeds within 2 \u00c5 and the dashed line is the 2 \u00c5 criterion. (B) Minimum heavy-atom distance from the top-ranked BPA pose to the crystallographic BPA. The dotted line marks 10 \u00c5, half the box width, beyond which the crystallographic ligand centroid lies outside the box. Receptor and protocol as in Table 1, with the crystallographic waters retained. Source: <em>results/docking/box_centre_sweep.csv</em>.</p>
</div>

"""

for path in MAN:
    s = open(path, encoding="utf-8").read()
    label = os.path.basename(path)
    n = 0
    # Methods, after the 2.2.2 paragraph that ends with "(15.5 Å at the closest heavy atoms).</p>"
    anchor = "(15.5 \u00c5 at the closest heavy atoms).</p>"
    if anchor in s and "dependence of both docking outcomes on the search box was measured" not in s:
        s = s.replace(anchor, anchor + METHODS, 1)
        n += 1
    # Results, after the Table 1 block in 3.6
    anchor2 = "Data: <em>results/docking/protocol_sweep.csv</em>.</p>\n</div>"
    if anchor2 in s and "The sweep locates the onset of the artefact" not in s:
        s = s.replace(anchor2, anchor2 + RESULTS, 1)
        n += 1
    # Supplementary Material list: six figures, S6 entry
    s = s.replace("eleven tables and five figures", "eleven tables and six figures")
    s = s.replace("<strong>S5</strong> Apo PPARG control simulation.",
                  "<strong>S5</strong> Apo PPARG control simulation. <strong>S6</strong> Search-box "
                  "centre sweep: re-docking of BRL-49653 and the docked BPA pose as a function of "
                  "box-centre displacement, with two perpendicular controls.")
    open(path, "w", encoding="utf-8", newline="").write(s)
    print("%-34s %d insertion(s)" % (label, n))

for path in SUP:
    s = open(path, encoding="utf-8").read()
    label = os.path.basename(os.path.dirname(os.path.dirname(path))) + "/supp"
    if "Figure S6." in s:
        print("%-34s already has S6" % label)
        continue
    anchor = "<h2>Data Availability</h2>"
    if anchor not in s:
        print("%-34s Data Availability heading not found" % label)
        continue
    s = s.replace(anchor, S6_LEGEND + anchor, 1)
    open(path, "w", encoding="utf-8", newline="").write(s)
    print("%-34s S6 legend inserted" % label)

# verifier updates
v = os.path.join(BASE, "CBI_submission", "scripts", "figure_audit", "35_verify_final_state.py")
s = open(v, encoding="utf-8").read()
s = s.replace('figs == ["S1", "S2", "S3", "S4", "S5"]', 'figs == ["S1", "S2", "S3", "S4", "S5", "S6"]')
s = s.replace("# 12 figures x (PNG + TIFF + vector PDF) = 36 files per folder",
              "# 13 figures x (PNG + TIFF + vector PDF) = 39 files per folder")
s = s.replace('check("both figure directories hold 36 files (png+tiff+pdf)",\n      len(c) == 36 and len(t) == 36, "%d / %d" % (len(c), len(t)))',
              'check("both figure directories hold 39 files (png+tiff+pdf)",\n      len(c) == 39 and len(t) == 39, "%d / %d" % (len(c), len(t)))')
s = s.replace('check("every figure has a vector PDF",\n      len(pngs) == 12 and all((p + ".pdf") in c for p in pngs),',
              'check("every figure has a vector PDF",\n      len(pngs) == 13 and all((p + ".pdf") in c for p in pngs),')
s = s.replace('check("Supplementary Figure S5 present", "Figure S5." in sp)',
              'check("Supplementary Figure S5 present", "Figure S5." in sp)\ncheck("Supplementary Figure S6 present", "Figure S6." in sp)')
open(v, "w", encoding="utf-8", newline="").write(s)
print("35_verify_final_state.py updated for 13 figures / 39 files / S6")
