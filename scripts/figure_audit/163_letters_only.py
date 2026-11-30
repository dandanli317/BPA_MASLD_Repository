#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""163_letters_only.py -- panel letters only, no descriptive titles above the panels.

The request: drop the title that sits above each panel, because the caption already describes
what the panel shows.  What stays is the panel letter, bold, at the top left, so the caption can
still say "A, B, C".

Everything else is untouched: axis labels, legends, in-figure annotations (Figure 1's pathway
labels, the graphical abstract's headline) are content, not panel titles, and they remain.

Call sites patched
    162_figure4_ribbon.py            A/B/C/D titles          -> letter only
    02_fix_figure3_enrichment.py     "A. KEGG ..." arguments -> "A" / "B"
    07_move_fig6_panelD_to_supplementary.py   titles incl. subtitle and counts -> letter
    13_fix_figureS3_virtual_screening.py      three titles     -> letters
    48_md50_figures.py, 50_md50_figures.py    helper draws letter only
    01_fix_figures_1_2.py            Figure 2 title removed
    69_panel_letter_with_title.py    neutralised (it used to re-add "A. Title")
"""

import io
import os
import re
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = r"D:\DSH Desktop\BPA与MASLD"
FA = os.path.join(BASE, "CBI_submission", "scripts", "figure_audit")
MD = os.path.join(BASE, "CBI_submission", "scripts", "md50")


def report(path, label, n_before, s_after=None):
    pass


def patch(path, pairs, label):
    s = open(path, encoding="utf-8").read()
    before = s
    done = 0
    for old, new in pairs:
        if new in s and old not in s:
            continue
        n = s.count(old)
        if n >= 1:
            s = s.replace(old, new)
            done += n
    if s != before:
        open(path, "w", encoding="utf-8", newline="").write(s)
    print("  %-42s %d replacement(s)" % (label, done))
    return done


# ---------------------------------------------------------------- Figure 4
patch(os.path.join(FA, "162_figure4_ribbon.py"), [
    ('ax.set_title("A. The search box was centred between the two BRL-49653 copies",\n'
     '             fontsize=9.6, fontweight="bold", loc="left")',
     'ax.set_title("A", fontsize=11, fontweight="bold", loc="left")'),
    ('ax.set_title("B. Validated docking puts BPA where the co-crystal puts it",\n'
     '             fontsize=9.6, fontweight="bold", loc="left")',
     'ax.set_title("B", fontsize=11, fontweight="bold", loc="left")'),
    ('    ax.set_title(title, fontsize=9.6, fontweight="bold", loc="left")',
     '    ax.set_title(title.split(".")[0], fontsize=11, fontweight="bold", loc="left")'),
], "Figure 4 (162_...)")

# ---------------------------------------------------------------- Figure 3
patch(os.path.join(FA, "02_fix_figure3_enrichment.py"), [
    ("'A. KEGG Pathway Enrichment (Top 15 by p.adjust)', KEGG_REPL)",
     "'A', KEGG_REPL)"),
    ("'B. GO Biological Process Enrichment (Top 15 by p.adjust)', GO_REPL)",
     "'B', GO_REPL)"),
    ("    ax.set_title(title, fontsize=10, fontweight='bold')",
     "    ax.set_title(title, fontsize=11, fontweight='bold')"),
], "Figure 3 (02_...)")

# ---------------------------------------------------------------- Figure 6 / S3
p7 = os.path.join(FA, "07_move_fig6_panelD_to_supplementary.py")
s = open(p7, encoding="utf-8").read()
s = s.replace("""    ax.set_title('%s\\n%s  (%d significant)' % (title, subtitle, n_sig),
                 fontsize=10, fontweight='bold')""",
              """    ax.set_title(str(title).split('.')[0], fontsize=11, fontweight='bold')""")
s = s.replace("axC.set_title('C. Cross-Dataset Concordance (log2FC)', fontsize=10, "
              "fontweight='bold')",
              "axC.set_title('C', fontsize=11, fontweight='bold')")
s = s.replace("axC.set_title('C. NAS-Stratified log2FC Heatmap of the 19 Curated Genes',",
              "axC.set_title('C',")
s = s.replace("    ax.set_title(title, fontsize=10, fontweight='bold')",
              "    ax.set_title(str(title).split('.')[0], fontsize=11, fontweight='bold')")
open(p7, "w", encoding="utf-8", newline="").write(s)
print("  %-42s set_title calls reduced to letters" % "Figure 6 / S3 (07_...)")

# ---------------------------------------------------------------- Figure S2
patch(os.path.join(FA, "13_fix_figureS3_virtual_screening.py"), [
    ("""    ax.set_title('A. Binding energy of 28 BPA analogs (multi-seed mean $\\\\pm$ SD, 5 seeds)\\n'
                 'converged set (n = %d) spans %.2f kcal/mol; %d non-converged compounds '
                 'hatched' % (len(conv), conv_span, len(bad)),
                 fontsize=9.5, fontweight='bold', loc='left')""",
     """    ax.set_title('A', fontsize=11, fontweight='bold', loc='left')"""),
    ("""    ax.set_title('B. Category means\\n(converged compounds only)', fontsize=10,
                 fontweight='bold', loc='left')""",
     """    ax.set_title('B', fontsize=11, fontweight='bold', loc='left')"""),
], "Figure S2 (13_...) A/B")

s = open(os.path.join(FA, "13_fix_figureS3_virtual_screening.py"), encoding="utf-8").read()
s = re.sub(r"    ax\.set_title\('C\. Descriptor analysis[^)]*\)",
           "    ax.set_title('C', fontsize=11, fontweight='bold', loc='left')", s, flags=re.S)
open(os.path.join(FA, "13_fix_figureS3_virtual_screening.py"), "w",
     encoding="utf-8", newline="").write(s)

# ---------------------------------------------------------------- Figure 5 / S4 / S5
patch(os.path.join(MD, "48_md50_figures.py"), [
    ("""def panel_label(ax, letter, title, fontsize=8.5):
    \"\"\"Bold "A. Title" panel heading (house style of Figures 3/4/6).\"\"\"
    ax.set_title("%s. %s" % (str(letter).upper(), title),
                 fontsize=fontsize, fontweight="bold")""",
     """def panel_label(ax, letter, title=None, fontsize=11):
    \"\"\"Panel letter only; the caption carries the description.\"\"\"
    ax.set_title(str(letter).upper(), fontsize=fontsize, fontweight="bold", loc="left")"""),
], "Figure 5 (48_...) helper")

patch(os.path.join(MD, "50_md50_figures.py"), [
    ("""def lab(ax, letter, title, fontsize=8.5):""",
     """def lab(ax, letter, title=None, fontsize=11):"""),
], "Figure 5/S4/S5 (50_...) signature")

s = open(os.path.join(MD, "50_md50_figures.py"), encoding="utf-8").read()
s = re.sub(r"""(\n    \"\"\"Panel heading in the house style of Figures 3/4/6/S2/S3: bold "A\. Title"[^\n]*\n(?:[^\n]*\n){0,2})""",
           '\n    """Panel letter only; the caption carries the description."""\n', s)
s = re.sub(r"    ax\.set_title\([^\n]*%s\. %s[^\n]*\n(?:[^\n]*\n){0,2}",
           '    ax.set_title(str(letter).upper(), fontsize=fontsize, fontweight="bold", loc="left")\n',
           s)
open(os.path.join(MD, "50_md50_figures.py"), "w", encoding="utf-8", newline="").write(s)
print("  %-42s helper draws the letter only" % "Figure 5/S4/S5 (50_...)")

# ---------------------------------------------------------------- Figure 2 title
s = open(os.path.join(FA, "01_fix_figures_1_2.py"), encoding="utf-8").read()
m = re.search(r"    ax\.set_title\('PPI Network of Shared BPA-MASLD Genes[^)]*\)", s, flags=re.S)
if m:
    s = s[:m.start()] + "    # panel title removed on request: the caption describes the network" + \
        s[m.end():]
    open(os.path.join(FA, "01_fix_figures_1_2.py"), "w", encoding="utf-8",
         newline="").write(s)
    print("  %-42s title removed" % "Figure 2 (01_...)")

# ---------------------------------------------------------------- 69 neutralised
p69 = os.path.join(FA, "69_panel_letter_with_title.py")
s = open(p69, encoding="utf-8").read()
if "SUPERSEDED" not in s:
    s = s.replace('"""69_panel_letter_with_title.py -- "A. Title" panel headings in every figure.',
                  '"""69_panel_letter_with_title.py -- SUPERSEDED, keep as a record only.\n\n'
                  'The house style it enforced ("A. Descriptive Title" above every panel) was\n'
                  'replaced on request by panel letters only, with the description left to the\n'
                  'caption (see 163_letters_only.py).  The module now does nothing when imported.')
    s = s.replace("print(\"1. panel-heading call sites\")",
                  "import sys as _sys\n"
                  "if __name__ == '__main__':\n"
                  "    _sys.exit(0)          # superseded: 163_letters_only.py owns this now\n"
                  "print(\"1. panel-heading call sites\")")
    open(p69, "w", encoding="utf-8", newline="").write(s)
    print("  %-42s neutralised when imported" % "69_panel_letter_with_title.py")

print("\ndone")
