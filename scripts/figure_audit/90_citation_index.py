# -*- coding: utf-8 -*-
"""90_citation_index.py -- index of every in-text citation group.

Prints the distinct bracketed citation groups in order of appearance, so the
author can check a specific reference by searching for the group it belongs to
(grouped citations such as "[10, 11]" are not found by searching for "[10]").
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
P = os.path.join(BASE, "CBI_submission", "manuscript", "CBI_manuscript.html")

s = open(P, encoding="utf-8").read()
body = s.partition("Figure Legends")[0]
body = body.split('<div class="references"')[0]
txt = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", body))

# section markers, to report where each group sits
heads = [(m.start(), re.sub(r"<[^>]+>", "", m.group(2)).strip())
         for m in re.finditer(r"(?s)<h([234])[^>]*>(.*?)</h\1>", body)]
plain_pos = []
acc = 0
for chunk in re.split(r"(?s)(<h[234][^>]*>.*?</h[234]>)", body):
    if chunk.startswith("<h"):
        m = re.match(r"(?s)<h([234])[^>]*>(.*?)</h\1>", chunk)
        plain_pos.append((acc, re.sub(r"<[^>]+>", "", m.group(2)).strip()))
    acc += len(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", chunk)))


def section_at(pos):
    name = "(front matter)"
    for p, t in plain_pos:
        if p <= pos:
            name = t
        else:
            break
    return name


print("%-4s %-14s %s" % ("#", "group", "section"))
print("-" * 78)
seen = []
for m in re.finditer(r"\[[\d,\s\u2013-]+\]", txt):
    g = m.group(0)
    key = (g, section_at(m.start()))
    if key in seen:
        continue
    seen.append(key)
    print("%-4d %-14s %s" % (len(seen), g, key[1][:52]))

print("\nmulti-reference groups (a search for the single number will NOT find these):")
for g, sec in seen:
    if "," in g or "\u2013" in g:
        print("  %-12s in %s" % (g, sec[:60]))

print("\nsingle-number groups:")
print("  " + " ".join(g for g, _ in seen if "," not in g and "\u2013" not in g))
