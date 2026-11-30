# -*- coding: utf-8 -*-
"""88_move_figure4B_citation.py -- point the reader at the panel that shows it.

Audit script 86/87 found the situation the author queried: "Figure 4B" is in the
manuscript, but only once and as a trailing parenthetical at the end of the
sentence about the pocket's polar/hydrophobic character and binding affinity.
Panel 4B is the two-dimensional interaction diagram, i.e. exactly the H-bond
geometry described in the preceding sentence, which carried no panel citation at
all.  A reader (and a copy-editor) therefore never gets pointed at 4B where it
belongs.

This script moves the citation to the hydrogen-bond sentence and removes it from
the affinity sentence, in both editions and in the Chinese translation, then the
DOCX files are rebuilt by the caller.
"""

import io
import os
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))))


def R(*p):
    return os.path.join(BASE, *p)


TARGETS = [("CBI", R("CBI_submission", "manuscript", "CBI_manuscript.html")),
           ("TAP", R("TAP_submission", "manuscript", "TAP_manuscript_trimmed.html"))]

HB_OLD = ("(donor-acceptor distance = 3.80 Å, angle = 106.9°). The BPA binding pocket")
HB_NEW = ("(donor-acceptor distance = 3.80 Å, angle = 106.9°) (Figure 4B). "
          "The BPA binding pocket")

AFF_OLD = "consistent with the weaker binding affinity of BPA (Figure 4B).</p>"
AFF_NEW = "consistent with the weaker binding affinity of BPA.</p>"

ok = True
for label, path in TARGETS:
    s = open(path, encoding="utf-8").read()
    if "angle = 106.9°) (Figure 4B)." in s:
        print("%s: already moved" % label)
        continue
    n1, n2 = s.count(HB_OLD), s.count(AFF_OLD)
    if n1 != 1 or n2 != 1:
        print("%s: WARN hbond=%d affinity=%d -- not patched" % (label, n1, n2))
        ok = False
        continue
    s = s.replace(HB_OLD, HB_NEW).replace(AFF_OLD, AFF_NEW)
    open(path, "w", encoding="utf-8", newline="").write(s)
    print("%s: moved (Figure 4B) to the hydrogen-bond sentence" % label)

# Chinese translation: same move, same reason
ZH = R("CBI_submission", "manuscript", "CBI_manuscript_zh.md")
z = open(ZH, encoding="utf-8").read()
ZH_HB_OLD = ("供体–受体距离 = 3.80 Å，角度 = 106.9°）。BPA 结合口袋")
ZH_HB_NEW = ("供体–受体距离 = 3.80 Å，角度 = 106.9°）（图 4B）。BPA 结合口袋")
ZH_AFF_OLD = "与 BPA 较弱的结合亲和力一致（图 4B）。"
ZH_AFF_NEW = "与 BPA 较弱的结合亲和力一致。"
if ZH_HB_NEW in z:
    print("ZH: already moved")
else:
    a, b = z.count(ZH_HB_OLD), z.count(ZH_AFF_OLD)
    if a == 1 and b == 1:
        z = z.replace(ZH_HB_OLD, ZH_HB_NEW).replace(ZH_AFF_OLD, ZH_AFF_NEW)
        open(ZH, "w", encoding="utf-8", newline="\n").write(z)
        print("ZH: moved （图 4B）to the hydrogen-bond sentence")
    else:
        print("ZH: WARN hbond=%d affinity=%d -- not patched" % (a, b))
        ok = False

print("done" if ok else "INCOMPLETE")
