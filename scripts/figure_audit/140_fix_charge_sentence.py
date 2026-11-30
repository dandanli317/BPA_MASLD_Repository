# -*- coding: utf-8 -*-
"""140_fix_charge_sentence.py -- put the RDKit version back where it belongs."""

import io
import os
import re
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = r"D:\DSH Desktop\BPA与MASLD"
MSS = [os.path.join(BASE, "CBI_submission", "manuscript", "CBI_manuscript.html"),
       os.path.join(BASE, "TAP_submission", "manuscript", "TAP_manuscript_trimmed.html")]

pat = re.compile(r"optimized using the MMFF94 force field in RDKit with Gasteiger charges, "
                 r"whereas the trajectory described in Section 2\.4 used AM1-BCC charges with "
                 r"GAFF2; that discontinuity between the docking and simulation charge models "
                 r"is a limitation of this study( \(version [0-9.]+\))?\.")

for p in MSS:
    s = open(p, encoding="utf-8").read()
    m = pat.search(s)
    if not m:
        print("   %-28s anchor not found" % os.path.basename(p))
        continue
    ver = m.group(1) or ""
    new = ("optimized using the MMFF94 force field in RDKit%s with Gasteiger charges, whereas "
           "the trajectory described in Section 2.4 used AM1-BCC charges with GAFF2; that "
           "discontinuity between the docking and simulation charge models is a limitation of "
           "this study." % ver)
    s = s[:m.start()] + new + s[m.end():]
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("   %-28s charge sentence repaired%s" % (os.path.basename(p),
                                                   " (version kept)" if ver else ""))

chk = open(MSS[0], encoding="utf-8").read()
i = chk.find("MMFF94")
print("\n" + re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", chk[i - 60:i + 420])))
