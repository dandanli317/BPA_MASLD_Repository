#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""44_add_missing_declarations_and_fix_tiff_dpi.py

Three submission blockers found in the readiness audit:

1. There is no Funding section and no Acknowledgements section.  Elsevier/CBI
   require an explicit funding statement (or an explicit "no specific grant"
   sentence).  Added with clearly marked author placeholders, in keeping with the
   existing [Author 1]/[Email] placeholders.

2. Nine of the ten delivered TIFFs carry dpi = (1, 1) in their metadata, and
   Figure_4_Docking.tiff is stored uncompressed (29 MB, compression='raw').
   Production systems read that tag and flag "1 dpi" images as low resolution.
   Each TIFF is re-saved with LZW compression and a dpi that corresponds to the
   figure being 170 mm wide -- so the declared resolution is the honest one and
   every figure is >= 300 dpi at that width.

3. The cover letter declared originality/authorship/competing interests but did
   not mention the suggested reviewers that CBI's submission system asks for.

Run from the workspace root.
"""
import os
import re
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

from PIL import Image

BASE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                    "..", "..", ".."))

MSS = [os.path.join(BASE, "CBI_submission", "manuscript", "CBI_manuscript.html"),
       os.path.join(BASE, "TAP_submission", "manuscript", "TAP_manuscript_trimmed.html")]

FUNDING = """
<h2>Funding</h2>
<p class="no-indent">
[Funding statement to be completed: funding agency, grant number(s), and the
recipient.  If the work received no specific grant, replace this paragraph with
"This research did not receive any specific grant from funding agencies in the
public, commercial, or not-for-profit sectors."]
</p>

<h2>Acknowledgements</h2>
<p class="no-indent">
[Acknowledgements to be completed, or delete this heading and paragraph if there
is nothing to declare.]
</p>
"""

ANCHOR = "<h2>Data Availability</h2>"


def add_declarations(path):
    h = open(path, encoding="utf-8").read()
    print("--", os.path.relpath(path, BASE))
    if "<h2>Funding</h2>" in h:
        print("   Funding section already present, skipped")
        return
    n = h.count(ANCHOR)
    assert n == 1, ("anchor count", n)
    h = h.replace(ANCHOR, FUNDING.strip() + "\n\n" + ANCHOR)
    open(path, "w", encoding="utf-8", newline="").write(h)
    print("   ok  Funding + Acknowledgements inserted before Data Availability")


def fix_tiffs():
    import gc
    for pkg in ("CBI_submission", "TAP_submission"):
        d = os.path.join(BASE, pkg, "figures")
        print("--", os.path.join(pkg, "figures"))
        for f in sorted(os.listdir(d)):
            if not f.lower().endswith((".tif", ".tiff")):
                continue
            p = os.path.join(d, f)
            before = (None, None, os.path.getsize(p) / 1e6)
            try:
                with Image.open(p) as im:
                    im.load()
                    before = (im.info.get("dpi"), im.info.get("compression"),
                              before[2])
                    w = im.width
                    rgb = (im.convert("RGB") if im.mode not in ("RGB", "L")
                           else im.copy())
                gc.collect()          # release PIL's mmap on the source file
                target = 300 if "Graphical_Abstract" in f else max(300, round(w / 6.7))
                buf = io.BytesIO()
                rgb.save(buf, format="TIFF", compression="tiff_lzw",
                         dpi=(target, target))
                rgb.close()
                data = buf.getvalue()
                buf.close()
                with open(p, "wb") as fh:
                    fh.write(data)
            except Exception as exc:
                print("   %-40s FAILED: %s: %s" % (f, type(exc).__name__, exc))
                continue
            with Image.open(p) as im2:
                after = (im2.info.get("dpi"), im2.info.get("compression"),
                         os.path.getsize(p) / 1e6)
            print("   %-40s dpi %-12s -> %-14s comp %-10s -> %-10s  %.1f -> %.1f MB"
                  % (f, str(before[0]), str(after[0]), str(before[1]), str(after[1]),
                     before[2], after[2]))


def fix_cover_letter():
    for p in (os.path.join(BASE, "CBI_submission", "CBI_Cover_Letter.md"),
              os.path.join(BASE, "TAP_submission", "CBI_Cover_Letter.md")):
        if not os.path.isfile(p):
            continue
        s = open(p, encoding="utf-8").read()
        print("--", os.path.relpath(p, BASE))
        if "suggested reviewer" in s.lower():
            print("   already mentions suggested reviewers")
            continue
        old = ("- All analyses used publicly available databases (CTD, STRING, GEO) "
               "and are fully reproducible from the scripts provided as supplementary material.")
        new = (old + "\n- Five suggested reviewers, each with a verified affiliation and a "
               "justification, are listed in `REVIEWER_SUGGESTIONS.md` and can be entered "
               "in the submission system; e-mail addresses have been taken only from public "
               "archives and are supplied separately.")
        n = s.count(old)
        if n != 1:
            print("   !! anchor not unique (%d), skipped" % n)
            continue
        open(p, "w", encoding="utf-8", newline="").write(s.replace(old, new))
        print("   ok  added suggested-reviewer bullet")


if __name__ == "__main__":
    for p in MSS:
        add_declarations(p)
    print()
    fix_tiffs()
    print()
    fix_cover_letter()
