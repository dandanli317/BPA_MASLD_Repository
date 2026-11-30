# -*- coding: utf-8 -*-
"""86_audit_figure4_panel_citations.py -- where are Figure 4A / 4B cited?

Reports every in-text mention of Figure 4 and of its panels, separately for the
body text and for the figure legends, in both the CBI and the TAP editions, and
also checks which panels the figure legend names.
"""

import io
import os
import re
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))))


def R(*p):
    return os.path.join(BASE, *p)


FILES = [("CBI", R("CBI_submission", "manuscript", "CBI_manuscript.html")),
         ("TAP", R("TAP_submission", "manuscript", "TAP_manuscript_trimmed.html"))]


def plain(seg):
    t = re.sub(r"<[^>]+>", " ", seg)
    return re.sub(r"\s+", " ", t)


for label, path in FILES:
    html = open(path, encoding="utf-8").read()
    body, _, legends = html.partition("Figure Legends")
    body_txt = plain(body.split('<div class="references"')[0])
    legend_txt = plain(legends)

    print("=" * 100)
    print("%s edition" % label)
    print("=" * 100)
    for where, txt in (("body", body_txt), ("legends", legend_txt)):
        hits = [(m.start(), m.group(0)) for m in re.finditer(r"Figure\s*4\s*[A-D]?", txt)]
        print("\n  %s: %d mention(s) of Figure 4" % (where, len(hits)))
        for pos, tok in hits:
            print("    %-12s ...%s..." % (tok, txt[max(0, pos - 110):pos + 90].strip()))

    # panel-level tally in the body
    print("\n  body panel tally:")
    for panel in "ABCD":
        n = len(re.findall(r"Figure\s*4\s*%s\b" % panel, body_txt))
        print("    Figure 4%s : %d" % (panel, n))
    n_plain = len(re.findall(r"Figure\s*4(?![A-D\d])", body_txt))
    print("    Figure 4 (no panel letter) : %d" % n_plain)
