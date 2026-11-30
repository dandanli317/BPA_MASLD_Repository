#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Renumber supplementary items so that numbering follows first-citation order.

Derived from the manuscript (first citation, line number in CBI_manuscript.html):

  Figures:  S1 (Intro, 144)  ->  S3 (Intro, 144)  ->  S2 (§3.10, 326)
  Tables :  S6 (159) S1 (163) S4 (231) S2 (257) S8 (260) S3 (265) S7 (301) S5 (318)

So the permutation is:

  Figure  S1->S1   S2->S3   S3->S2
  Table   S1->S2   S2->S4   S3->S6   S4->S3   S5->S8   S6->S1   S7->S7   S8->S5

Three sites need special handling because they are not simple "Table Sn" tokens:

  * "Supplementary Tables S3–S5" (a contiguous range in the old numbering) maps to
    old {S3,S4,S5} = new {S6,S3,S8}, which is no longer contiguous, so it becomes
    "Supplementary Tables S3, S6 and S8";
  * "Supplementary Tables S2 and S8" — the second item has no "Table" prefix, so a
    naive token substitution would miss it; handled explicitly as a unit;
  * the Figure 3 legend says the "81-gene pre-curation enrichment results are
    provided in Supplementary Table S6", but S6 is the gene *screening record*,
    not the enrichment result.  It should point at the 81-gene KEGG table
    (old S8 -> new S5).  This is both a renumbering and an accuracy fix.

The supplementary document itself is also reordered so the sections appear in the
new numerical order, and the two figure files are renamed.

Usage:
    python _renumber_supplementary.py            # dry run, prints the plan
    python _renumber_supplementary.py --apply    # write the changes
"""

import io
import os
import re
import shutil
import sys

BASE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                    "..", "..", ".."))
FIG_MAP = {"1": "1", "2": "3", "3": "2"}
TAB_MAP = {"1": "2", "2": "4", "3": "6", "4": "3", "5": "8", "6": "1", "7": "7", "8": "5"}

MANUSCRIPTS = [
    os.path.join(BASE, "CBI_submission", "manuscript", "CBI_manuscript.html"),
    os.path.join(BASE, "TAP_submission", "manuscript", "TAP_manuscript_trimmed.html"),
]
SUPP = os.path.join(BASE, "CBI_submission", "supplementary",
                    "supplementary_materials.html")
SUPP_TAP = os.path.join(BASE, "TAP_submission", "supplementary",
                        "supplementary_materials.html")

PH_RANGE = "\x00RANGE\x00"
PH_PAIR = "\x00PAIR\x00"
PH_E81 = "\x00E81\x00"


def remap_manuscript(text):
    n_range = text.count("Supplementary Tables S3–S5")
    n_pair = text.count("Supplementary Tables S2 and S8")
    n_e81 = text.count("are provided in Supplementary Table S6; the 19-gene set")
    text = text.replace("Supplementary Tables S3–S5", PH_RANGE)
    text = text.replace("Supplementary Tables S2 and S8", PH_PAIR)
    text = text.replace("are provided in Supplementary Table S6; the 19-gene set",
                        "are provided in " + PH_E81 + "; the 19-gene set")

    def sub(m):
        kind, num = m.group(1), m.group(2)
        table = TAB_MAP if kind.startswith("Table") else FIG_MAP
        return "%s S%s" % (kind, table[num])

    text = re.sub(r"(Figure|Tables?) S(\d)", sub, text)
    text = text.replace(PH_RANGE, "Supplementary Tables S3, S6 and S8")
    text = text.replace(PH_PAIR, "Supplementary Tables S4 and S5")
    text = text.replace(PH_E81, "Supplementary Table S5")
    return text, dict(range=n_range, pair=n_pair, e81=n_e81)


def remap_supplementary(text):
    """Renumber and reorder the supplementary tables/figures."""
    marker = re.compile(r"(<!-- ===== (Table|Figure) S(\d) ===== -->)")
    pieces = marker.split(text)
    preamble = pieces[0]
    blocks = []                      # (kind, old_num, header, body)
    for i in range(1, len(pieces), 4):
        header, kind, num, body = pieces[i], pieces[i + 1], pieces[i + 2], pieces[i + 3]
        blocks.append([kind, num, header, body])

    for b in blocks:
        kind, old, header, body = b
        table = TAB_MAP if kind == "Table" else FIG_MAP
        new = table[old]
        # renumber the header comment, the <h2>, sub-labels (S6A..) and any
        # in-text reference inside the block
        def sub(m):
            k, n = m.group(1), m.group(2)
            mp = TAB_MAP if k.startswith("Table") else FIG_MAP
            return "%s S%s" % (k, mp[n])
        body = re.sub(r"(Figure|Tables?) S(\d)", sub, body)
        header = re.sub(r"(Figure|Tables?) S(\d)", lambda m: "%s S%s" % (
            m.group(1), (TAB_MAP if m.group(1).startswith("Table") else FIG_MAP)[m.group(2)]),
            header)
        # image file names inside the block
        body = re.sub(r"Figure_S(\d)_", lambda m: "Figure_S%s_" %
                      (TAB_MAP if False else FIG_MAP[m.group(1)]), body)
        b[0], b[1], b[2], b[3] = kind, new, header, body

    tables = sorted([b for b in blocks if b[0] == "Table"], key=lambda b: int(b[1]))
    figs = sorted([b for b in blocks if b[0] == "Figure"], key=lambda b: int(b[1]))
    out = preamble + "".join(b[2] + b[3] for b in tables + figs)
    return out, tables, figs


def main():
    apply = "--apply" in sys.argv

    # ---- plan: manuscript ----
    for path in MANUSCRIPTS:
        src = io.open(path, encoding="utf-8").read()
        out, stats = remap_manuscript(src)
        print("\n%s" % os.path.relpath(path, BASE))
        print("  changes: ranges=%d  'S2 and S8'=%d  Fig3-legend=%d" %
              (stats["range"], stats["pair"], stats["e81"]))
        before = re.findall(r"(?:Figure|Tables?) S\d[\u2013\-]?S?\d?", src)
        after = re.findall(r"(?:Figure|Tables?) S\d[\u2013\-]?S?\d?", out)
        print("  before:", " ".join(sorted(set(before))))
        print("  after :", " ".join(sorted(set(after))))
        if apply:
            io.open(path, "w", encoding="utf-8", newline="").write(out)
            print("  WRITTEN")

    # ---- plan: supplementary ----
    src = io.open(SUPP, encoding="utf-8").read()
    out, tables, figs = remap_supplementary(src)
    print("\n%s" % os.path.relpath(SUPP, BASE))
    print("  new document order:")
    for b in tables + figs:
        h = re.sub(r"<[^>]+>", "", b[3].strip().split("\n")[0])[:70]
        print("    %-4s S%-2s  %s" % (b[0], b[1], h))
    if apply:
        io.open(SUPP, "w", encoding="utf-8", newline="").write(out)
        shutil.copy2(SUPP, SUPP_TAP)
        print("  WRITTEN (and copied to TAP)")

    # ---- figure file renames ----
    renames = [("Figure_S2_GSE130970_Stratified", "Figure_S3_GSE130970_Stratified"),
               ("Figure_S3_Virtual_Screening", "Figure_S2_Virtual_Screening")]
    print("\nfigure file renames:")
    for d in ("CBI_submission/figures", "TAP_submission/figures",
              "TAP_submission/supplementary/figures"):
        for old, new in renames:
            for ext in (".png", ".tiff"):
                o = os.path.join(BASE, d.replace("/", os.sep), old + ext)
                n = os.path.join(BASE, d.replace("/", os.sep), new + ext)
                if not os.path.exists(o):
                    continue
                print("  %-42s -> %s" % (os.path.relpath(o, BASE), os.path.basename(n)))
                if apply:
                    os.replace(o, n)
    if not apply:
        print("\n(dry run -- re-run with --apply to write)")


if __name__ == "__main__":
    main()
