# -*- coding: utf-8 -*-
"""91_verify_citation_order.py -- the reference list must be in first-citation order.

Expands every bracketed citation group in the body, records the order in which
each number first appears, and compares that sequence with 1, 2, ... , 34 --
the rule the numbered (CBI / Elsevier numeric) style requires.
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


s = open(R("CBI_submission", "manuscript", "CBI_manuscript.html"),
         encoding="utf-8").read()
body = s.partition("Figure Legends")[0].split('<div class="references"')[0]
txt = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", body))

first_order = []
for m in re.finditer(r"\[([\d,\s\u2013-]+)\]", txt):
    nums = []
    for part in m.group(1).split(","):
        part = part.strip()
        if re.fullmatch(r"\d+", part):
            nums.append(int(part))
        elif re.fullmatch(r"\d+\s*[\u2013-]\s*\d+", part):
            a, b = [int(v) for v in re.split(r"[\u2013-]", part)]
            nums.extend(range(a, b + 1))
    for n in nums:
        if n not in first_order:
            first_order.append(n)

print("order in which each reference is first cited:")
print("  " + " ".join(str(n) for n in first_order))
expected = list(range(1, len(first_order) + 1))
print("\nnumber of distinct references cited : %d" % len(first_order))
print("ascending first-citation order       : %s"
      % ("YES" if first_order == expected else "NO"))

if first_order != expected:
    for i, (got, want) in enumerate(zip(first_order, expected)):
        if got != want:
            print("  first mismatch at position %d: cited %d, expected %d"
                  % (i + 1, got, want))
            break

# the reference list itself
refs = re.findall(r"<li[^>]*>(.*?)</li>",
                  re.search(r'<div class="references".*?</div>', s, re.S).group(0), re.S)
print("reference list entries               : %d" % len(refs))
print("every cited number has a list entry   : %s"
      % ("YES" if max(first_order) <= len(refs) else "NO"))
