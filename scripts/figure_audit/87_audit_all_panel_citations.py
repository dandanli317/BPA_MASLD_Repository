# -*- coding: utf-8 -*-
"""87_audit_all_panel_citations.py -- is every figure panel cited in the body?

Checks, for both editions and for the shipped DOCX, which panels of Figures 3-6
and of the Supplementary figures are cited in the running text (as opposed to
only in the figure legends).  A panel that appears in the legend but never in
the body is a copy-editing defect: the reader is never pointed at it.
"""

import io
import os
import re
import sys
import zipfile

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))))


def R(*p):
    return os.path.join(BASE, *p)


def plain(seg):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", seg))


def docx_text(path):
    with zipfile.ZipFile(path) as z:
        xml = z.read("word/document.xml").decode("utf-8", "replace")
    xml = re.sub(r"</w:p>", "\n", xml)
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", xml))


PANELS = {
    "Figure 3": "AB",
    "Figure 4": "AB",
    "Figure 5": "ABCD",
    "Figure 6": "ABC",
    "Figure S1": "",
    "Figure S2": "",
    "Figure S3": "ABC",
    "Figure S4": "",
    "Figure S5": "ABC",
}

for label, path in (("CBI", R("CBI_submission", "manuscript", "CBI_manuscript.html")),
                    ("TAP", R("TAP_submission", "manuscript", "TAP_manuscript_trimmed.html"))):
    html = open(path, encoding="utf-8").read()
    body = plain(html.partition("Figure Legends")[0].split('<div class="references"')[0])
    print("=" * 96)
    print("%s edition -- panel citations in the BODY text" % label)
    print("=" * 96)
    print("%-12s %-6s %-8s %s" % ("figure", "panel", "count", "verdict"))
    for fig, panels in PANELS.items():
        for p in panels:
            n = len(re.findall(r"%s\s*%s\b" % (fig, p), body))
            flag = "not cited" if n == 0 else ""
            print("%-12s %-6s %-8d %s" % (fig, p, n, flag))
    # plain figure citations
    for fig in PANELS:
        n = len(re.findall(r"%s(?!\s*[A-D])(?![0-9])" % fig, body))
        print("%-12s %-6s %-8d %s" % (fig, "(any)", n, "not cited" if n == 0 else ""))

print("=" * 96)
print("shipped DOCX: does it contain the Figure 4B sentence?")
print("=" * 96)
for label, path in (("CBI", R("CBI_submission", "manuscript", "CBI_manuscript.docx")),
                    ("TAP", R("TAP_submission", "manuscript", "TAP_manuscript_final.docx"))):
    t = docx_text(path)
    for probe in ("Figure 4A", "Figure 4B"):
        print("  %s  %-11s occurrences: %d" % (label, probe, t.count(probe)))
    m = re.search(r".{120}Figure 4B.{40}", t)
    if m:
        print("     context: ...%s..." % m.group(0).strip())
