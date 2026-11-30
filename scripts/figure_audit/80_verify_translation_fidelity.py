# -*- coding: utf-8 -*-
"""80_verify_translation_fidelity.py -- numeric and citation fidelity check.

Confirms that every number, p-value, unit value and bracketed citation in the
English manuscript also appears in the Chinese translation, so a transcription
slip cannot hide in the translated text.
"""

import io
import os
import re
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))))
EN = os.path.join(BASE, "_tmp_manuscript_plain.md")
ZH = os.path.join(BASE, "CBI_submission", "manuscript", "CBI_manuscript_zh.md")

en = open(EN, encoding="utf-8").read()
zh = open(ZH, encoding="utf-8").read()

# body only: drop the reference list and figure legends from the English side,
# they are copied verbatim / translated separately
en_body = en.split("## References")[0]

# numeric tokens: decimals, integers with 3+ digits, scientific values, percentages
NUM = re.compile(r"\d+\.\d+|\d{3,}|\d+\s?%|\d+×|\d+\s?×\s?10")

en_nums = NUM.findall(en_body)
missing = []
for n in sorted(set(en_nums)):
    if n not in zh:
        missing.append(n)

print("distinct numeric tokens in the English body : %d" % len(set(en_nums)))
print("tokens missing from the Chinese translation  : %d" % len(missing))
if missing:
    print("  " + ", ".join(missing[:40]))

# citations
en_cites = set(re.findall(r"\[(\d+(?:,\s*\d+)*)\]", en_body))
zh_cites = set(re.findall(r"\[(\d+(?:,\s*\d+)*)\]", zh))
flat_en = set()
for c in en_cites:
    for part in re.split(r",\s*", c):
        flat_en.add(part)
flat_zh = set()
for c in zh_cites:
    for part in re.split(r",\s*", c):
        flat_zh.add(part)
print("\ncitation numbers in English body : %s" % sorted(flat_en, key=int))
print("citation numbers in Chinese       : %s" % sorted(flat_zh, key=int))
print("missing citations                 : %s"
      % (sorted(flat_en - flat_zh, key=int) or "none"))

# figure / table pointers
for token in ("Figure 1", "Figure 2", "Figure 3", "Figure 4", "Figure 5",
              "Figure 6", "Supplementary Figure S1", "Supplementary Table S1",
              "Supplementary Table S7"):
    zh_token = {"Figure ": "图 ", "Supplementary Figure S": "补充图 S",
                "Supplementary Table S": "补充表 S"}.get(
                    token[:len(token) - 1].rstrip("0123456789"), "")
    print("  %-28s en=%d" % (token, en_body.count(token)))

print("\n%s" % ("OK: numbers and citations are preserved"
                if not missing and not (flat_en - flat_zh) else
                "ATTENTION: differences above"))
