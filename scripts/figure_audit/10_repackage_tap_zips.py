#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Repackage the nine TAP_*.zip archives from the current workspace.

What changes relative to the 2026-10-09 packages
------------------------------------------------
1.  Every archive is rebuilt from the live files, so the corrected figures,
    manuscript, supplementary materials and MD results are the ones that ship.
2.  CBI material is removed from the TAP archives.  `TAP_01_final_submission.zip`
    previously carried `CBI_submission/**`, and `TAP_05`/`TAP_06` carried
    `CBI_submission/figures/**`; the CBI package is meant to stand alone.
3.  Superseded files are excluded:
      * TAP_submission/CBI_Cover_Letter.{md,docx}  (CBI cover letter, kept in CBI_submission/)
      * TAP_submission/manuscript/TAP_manuscript.docx and TAP_manuscript_pandoc.docx
        (July intermediates; the deliverable is TAP_manuscript_final.docx)
      * manuscript/figures/**  (an abandoned 8-figure naming scheme whose
        Figure8_GSE130970_Stratified.png still carried the withdrawn
        "Kruskal-Wallis p < 0.02" content; the delivered figures live in
        TAP_submission/figures/.  That draft set has since been deleted from the
        workspace, so this exclusion is now defensive only.)
4.  `results/md_simulation/pbc_corrected/**` is added to TAP_07.  These are the
    authoritative PBC-corrected RMSD/RMSF/Rg values behind Figure 5 and were
    missing from the deposit.
5.  `CBI_submission/supplementary/run_bpa_pparg_md.py` (renamed to run_md.py) is
    no longer referenced.

Everything else keeps each archive's original file list, refreshed in place.
"""

import os
import zipfile

BASE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                    "..", "..", ".."))

EXCLUDE_PREFIXES = [
    "CBI_submission/",                                   # CBI package stands alone
    "TAP_submission/CBI_Cover_Letter.md",
    "TAP_submission/CBI_Cover_Letter.docx",
    "TAP_submission/manuscript/TAP_manuscript.docx",
    "TAP_submission/manuscript/TAP_manuscript_pandoc.docx",
    "manuscript/figures/",                               # superseded 8-figure scheme
]

# old name -> current name
RENAMES = {
    "CBI_submission/supplementary/run_bpa_pparg_md.py": None,
}

# extra trees to append, per archive
EXTRA = {
    "TAP_07_md_raw_data.zip": ["results/md_simulation/pbc_corrected"],
}

# archives rebuilt from a directory tree rather than an entry list
TREE_BUILD = {
    "TAP_01_final_submission.zip": ["TAP_submission"],
    "TAP_05_figures_png.zip": ["TAP_submission"],
    "TAP_06_figures_tiff.zip": ["TAP_submission"],
    # TAP_09 used to be refreshed from its own old entry list, which still held the
    # July Table_S1..S12 set (a numbering scheme that no longer matches the
    # supplementary).  It is now built from manuscript/supplemental/, which
    # 43_rebuild_tap09_supplemental.py regenerates from the current tables.
    "TAP_09_manuscript_supplemental.zip": ["manuscript/supplemental"],
}
TREE_EXTS = {
    "TAP_05_figures_png.zip": (".png",),
    "TAP_06_figures_tiff.zip": (".tiff",),
    "TAP_01_final_submission.zip": None,   # all files
    "TAP_09_manuscript_supplemental.zip": None,
}


def excluded(arcname):
    return any(arcname == p or arcname.startswith(p) for p in EXCLUDE_PREFIXES)


def walk_tree(root):
    for dirpath, _dirnames, filenames in os.walk(os.path.join(BASE, root)):
        for fn in sorted(filenames):
            full = os.path.join(dirpath, fn)
            yield os.path.relpath(full, BASE).replace(os.sep, "/")


def build_from_tree(zip_name, roots, exts):
    names = []
    for root in roots:
        for arc in walk_tree(root):
            if exts and not arc.lower().endswith(exts):
                continue
            if excluded(arc):
                continue
            names.append(arc)
    return sorted(set(names))


def build_from_list(zip_name):
    """Reuse the original archive's entry list (refreshed), minus exclusions."""
    names = []
    with zipfile.ZipFile(os.path.join(BASE, zip_name)) as z:
        for info in z.infolist():
            if info.is_dir():
                continue
            arc = info.filename
            if arc in RENAMES and RENAMES[arc] is None:
                continue
            if excluded(arc):
                continue
            names.append(arc)
    for root in EXTRA.get(zip_name, []):
        names.extend(walk_tree(root))
    return sorted(set(names))


def main():
    report = []
    for zip_name in sorted(f for f in os.listdir(BASE)
                           if f.startswith("TAP_") and f.endswith(".zip")):
        if zip_name in TREE_BUILD:
            names = build_from_tree(zip_name, TREE_BUILD[zip_name], TREE_EXTS[zip_name])
        else:
            names = build_from_list(zip_name)

        present, missing = [], []
        for arc in names:
            if os.path.isfile(os.path.join(BASE, arc.replace("/", os.sep))):
                present.append(arc)
            else:
                missing.append(arc)

        out = os.path.join(BASE, zip_name)
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
            for arc in present:
                z.write(os.path.join(BASE, arc.replace("/", os.sep)), arc)

        size = os.path.getsize(out) / (1024 * 1024)
        report.append((zip_name, len(present), size, missing))
        print("%-34s %4d files  %7.1f MB" % (zip_name, len(present), size))
        if missing:
            print("      %d entry(ies) skipped (source missing):" % len(missing))
            for m in missing[:8]:
                print("        %s" % m)

    print()
    print("Done. All nine archives rebuilt from the current workspace.")


if __name__ == "__main__":
    main()
