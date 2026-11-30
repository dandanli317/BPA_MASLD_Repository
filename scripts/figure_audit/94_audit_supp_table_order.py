# -*- coding: utf-8 -*-
"""94_audit_supp_table_order.py -- are supplementary tables numbered in citation order?

For every supplementary table label, find its FIRST citation in the manuscript
body (block-accurate, using HTMLParser), then check:
  * no table is an orphan (present in the supplementary but never cited);
  * the numbers run 1, 2, 3, ... in the order they are first cited, which is what
    Elsevier asks for.

Also prints the position of every citation, so a renumbering can be planned.
"""

import io
import os
import re
import sys
from html.parser import HTMLParser

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))))


def R(*p):
    return os.path.join(BASE, *p)


MAN = R("CBI_submission", "manuscript", "CBI_manuscript.html")
SUPP = R("CBI_submission", "supplementary", "supplementary_materials.html")


def clean(parts):
    return re.sub(r"\s+", " ", "".join(parts)).strip()


class Blocks(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.blocks, self.buf, self.kind, self.level = [], [], None, 0

    def handle_starttag(self, tag, attrs):
        if tag in ("h2", "h3", "h4"):
            self.kind, self.level, self.buf = "h", int(tag[1]), []
        elif tag in ("p", "li", "td") and self.kind is None:
            self.kind, self.level, self.buf = "p", 0, []

    def handle_endtag(self, tag):
        if self.kind == "h" and tag == "h%d" % self.level:
            self.blocks.append(("h", clean(self.buf)))
            self.kind = None
        elif self.kind == "p" and tag in ("p", "li", "td"):
            t = clean(self.buf)
            if t:
                self.blocks.append(("p", t))
            self.kind = None

    def handle_data(self, data):
        if self.kind is not None:
            self.buf.append(data)


man = open(MAN, encoding="utf-8").read()
body = man.partition("Figure Legends")[0].split('<div class="references"')[0]
p = Blocks()
p.feed(body)

CITE = re.compile(r"Tables?\b([^.;)]{0,90})", re.I)
LAB = re.compile(r"S(\d+)([A-D])?")

order, section, pos = [], "(front matter)", 0
for kind, text in p.blocks:
    pos += 1
    if kind == "h":
        section = text
        continue
    for m in CITE.finditer(text):
        phrase = "Table" + m.group(1)
        for d, s in LAB.findall(phrase):
            label = "S%s%s" % (d, s or "")
            parent = "S%s" % d
            target = label if s else parent
            order.append((pos, section, target, label, phrase.strip()[:70]))

# first citation per table (parent label S7 counts as citing S7A-C etc.)
FIRST = {}
for pos, section, target, label, phrase in order:
    FIRST.setdefault(target, (pos, section, phrase))

supp = open(SUPP, encoding="utf-8").read()
tables = []
for m in re.finditer(r"(?s)<h([23])[^>]*>(Table S\d+[A-D]?)\.", supp):
    tables.append(m.group(2).replace(" ", ""))

print("supplementary tables present in the supplement (%d):" % len(tables))
for t in tables:
    key = t.replace("_", "")                       # e.g. "TableS7C"
    short = key[len("Table"):]                     # e.g. "S7C"
    hit = FIRST.get(short) or FIRST.get(re.match(r"S\d+", short).group(0))
    where = "%s  [block %d]" % (hit[1][:52], hit[0]) if hit else "NEVER CITED"
    print("  %-10s first cited in: %s" % (t, where))

print("\norder of first citation (should be S1, S2, S3, ...):")
seq = []
for pos, section, target, label, phrase in order:
    if target in seq:
        continue
    parent = re.match(r"S\d+", target).group(0)
    if parent in seq:                  # a sub-table re-cited after its parent: not a new number
        continue
    seq.append(target)
print("  " + " -> ".join(seq))

nums = [int(re.match(r"S(\d+)", t).group(1)) for t in seq if re.match(r"S(\d+)", t)]
ascending = nums == sorted(nums)
print("\nascending: %s" % ("YES" if ascending else "NO"))
if not ascending:
    for i in range(1, len(nums)):
        if nums[i] < nums[i - 1]:
            print("  out of order: S%d appears before S%d" % (nums[i], nums[i - 1]))

orphans = [t for t in tables
           if not (FIRST.get(t.replace("_", "")[len("Table"):])
                   or FIRST.get(re.match(r"S\d+",
                                         t.replace("_", "")[len("Table"):]).group(0)))]
print("\norphan tables (never cited): %s" % (orphans or "none"))
