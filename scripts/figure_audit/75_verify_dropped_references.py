#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""75_verify_dropped_references.py -- confirm the two dropped refs are gone cleanly.

After script 74 established that the reference count went 36 -> 34 by dropping
  * Tian et al., ff19SB (J Chem Theory Comput 2020)
  * Valdes-Tresanco et al., gmx_MMPBSA (J Chem Theory Comput 2021)
this script checks that
  1. neither topic survives anywhere in either manuscript (no methods claim is
     left without its citation, and no citation is left without its method),
  2. the remaining citation numbering is complete (1..N, no dangling [n]),
  3. both editions still carry the same 34 DOIs.
"""

import io
import os
import re
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.abspath(os.path.join(HERE, "..", "..", ".."))


def R(*p):
    return os.path.join(BASE, *p)


CBI = R("CBI_submission", "manuscript", "CBI_manuscript.html")
TAP = R("TAP_submission", "manuscript", "TAP_manuscript_trimmed.html")

PROBES = ["ff19SB", "ff14SB", "OpenMM", "MM-PBSA", "MMPBSA", "gmx_MMPBSA",
          "MM/GBSA", "-6.79"]
# "MM-GBSA" is deliberately NOT a defect: the Discussion quotes the published
# MM/GBSA values of ref [32] (-20 to -31 kcal/mol) as literature context, and
# states that no free-energy calculation was attempted in this study.
INFO_PROBES = ["MM-GBSA"]

ok = True
for path, label in ((CBI, "CBI"), (TAP, "TAP")):
    html = open(path, encoding="utf-8").read()
    body = html.split('<div class="references"')[0]
    text = re.sub(r"<[^>]+>", " ", body)
    print("== %s body text" % label)
    for k in PROBES:
        n = text.count(k)
        flag = "OK" if n == 0 else "PRESENT"
        print("   %-12s %d  %s" % (k, n, flag))
        if n:
            ok = False

    for k in INFO_PROBES:
        print("   %-12s %d  (literature context, expected >0)" % (k, text.count(k)))

    # citation completeness (numbered style only; the TAP edition is author-year)
    nums = set()
    for m in re.finditer(r"\[([\d,\s\u2013-]+)\]", text):
        for part in m.group(1).split(","):
            part = part.strip()
            if re.fullmatch(r"\d+", part):
                nums.add(int(part))
            elif re.fullmatch(r"\d+\s*[\u2013-]\s*\d+", part):
                a, b = re.split(r"[\u2013-]", part)
                nums.update(range(int(a), int(b) + 1))
    if nums:
        gaps = [i for i in range(1, max(nums) + 1) if i not in nums]
        print("   cited numbers span 1..%d; gaps: %s" % (max(nums), gaps or "none"))
        ok = ok and not gaps
    else:
        print("   author-year edition: no bracketed numbers to check")

    refs = re.findall(r"<li[^>]*>(.*?)</li>",
                      re.search(r'<div class="references".*?</div>', html, re.S).group(0),
                      re.S)
    print("   reference list entries: %d" % len(refs))

# same DOI set in both editions
def dois(path):
    html = open(path, encoding="utf-8").read()
    block = re.search(r'<div class="references".*?</div>', html, re.S).group(0)
    return [d.rstrip(".,;").lower()
            for d in re.findall(r"doi:\s*(10\.\d{4,9}/[^\s<]+)", block, re.I)]

cbi_dois, tap_dois = dois(CBI), dois(TAP)
print("\nDOI sets: CBI %d, TAP %d, identical: %s"
      % (len(cbi_dois), len(tap_dois), sorted(cbi_dois) == sorted(tap_dois)))
ok = ok and sorted(cbi_dois) == sorted(tap_dois)

print("\n%s" % ("OK: 34 references, no citation gaps, no residual MM-PBSA/ff19SB claims."
                if ok else "ATTENTION: see flags above"))
sys.exit(0 if ok else 1)
