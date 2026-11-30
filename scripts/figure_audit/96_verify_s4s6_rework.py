# -*- coding: utf-8 -*-
"""96_verify_s4s6_rework.py -- confirm the new supplementary layout.

Checks the supplement heading order (Tables S1-S10 then Figures S1-S5 then Data
Availability), the row counts of the two new tables, that the old tables were
renumbered, and that every in-text pointer in both editions now names a table that
exists.  Read-only.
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


SUPP = R("CBI_submission", "supplementary", "supplementary_materials.html")
MSS = [("CBI", R("CBI_submission", "manuscript", "CBI_manuscript.html")),
       ("TAP", R("TAP_submission", "manuscript", "TAP_manuscript_trimmed.html"))]

s = open(SUPP, encoding="utf-8").read()
print("supplementary heading order")
heads = []
for m in re.finditer(r"(?s)<h([23])[^>]*>(.*?)</h\1>", s):
    t = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", m.group(2))).strip()
    if re.match(r"(Table S\d|Figure S\d|Data Availability)", t):
        heads.append(t)
for h in heads:
    print("  " + h[:80])

labels = [re.match(r"Table (S\d+[A-D]?)", h).group(1) for h in heads
          if h.startswith("Table")]
print("\ntable labels in document order: %s" % " ".join(labels))

# row counts of the two new tables
def rows_of(label):
    m = re.search(r'(?s)<h2>Table %s\..*?</table>' % re.escape(label), s)
    if not m:
        return None
    return len(re.findall(r"<tr>", m.group(0))) - 1


for lab, expect in (("S4", 170), ("S6", 675), ("S8", 28), ("S9", 19), ("S10", 19),
                    ("S5", 15), ("S3", 19), ("S2", 11)):
    n = rows_of(lab)
    print("  Table %-4s %s data rows (expected %d)  %s"
          % (lab, n, expect, "OK" if n == expect else "MISMATCH"))

# titles of the renumbered tables
for lab in ("S4", "S6", "S8", "S9", "S10"):
    m = re.search(r"<h2>Table %s\.\s*([^<]+)</h2>" % re.escape(lab), s)
    print("  Table %-4s -> %s" % (lab, m.group(1).strip()[:70] if m else "MISSING"))

# every pointer in the manuscripts must exist in the supplement
existing = set(re.findall(r"Table (S\d+[A-D]?)\.", s))
print("\nin-text pointers vs existing tables")
ok = True
for label, path in MSS:
    man = open(path, encoding="utf-8").read()
    plain = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", man))
    groups = re.findall(r"Tables?\s*((?:S\d+[A-D]?)(?:[,\s]*(?:and\s*)?S\d+[A-D]?)*)", plain)
    cited = set()
    for g in groups:
        cited.update(re.findall(r"S\d+[A-D]?", g))
    cited = {c for c in cited if re.match(r"S\d", c)}
    missing = sorted(c for c in cited if c not in existing)
    print("  %s cites %s" % (label, " ".join(sorted(cited))))
    print("     pointers with no table: %s" % (missing or "none"))
    ok = ok and not missing

print("\n%s" % ("OK: supplementary tables renumbered and every pointer resolves."
                if ok else "ATTENTION: see above"))
