#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Append a verified DOI to every reference entry in both manuscripts.

The DOI map was built by CrossRef bibliographic matching with strict acceptance
(year, volume and first page must agree, and the candidate's title words must all
occur in the reference string), and the six borderline cases were each confirmed
by reverse lookup of the DOI.  No DOI was guessed.
"""
import io
import json
import os
import re

BASE = os.path.dirname(os.path.abspath(__file__))
MAN = os.path.join(BASE, "CBI_submission", "manuscript", "CBI_manuscript.html")
TAP = os.path.join(BASE, "TAP_submission", "manuscript", "TAP_manuscript_trimmed.html")

CONFIRMED = {
    "1": "10.2903/j.efsa.2023.6857",
    "2": "10.1289/ehp.10753",
    "4": "10.1002/hep.28431",
    "5": "10.1111/liv.14110",
    "10": "10.1111/apt.14499",
    "24": "10.1186/1756-0500-5-367",
}
DOIS = json.load(io.open(os.path.join(BASE, "_doi_map.json"), encoding="utf-8"))
DOIS.update(CONFIRMED)
print("DOI map entries:", len(DOIS))


def patch(path, numbered):
    s = io.open(path, encoding="utf-8").read()
    head, sep, body = s.partition("References")
    items = list(re.finditer(r"<li>(.*?)</li>", body, re.S))
    print("\n%s — %d reference entries" % (os.path.basename(path), len(items)))

    out, added, skipped, missing = [], 0, 0, []
    pos = 0
    for idx, m in enumerate(items, 1):
        inner = m.group(1)
        plain = re.sub(r"<[^>]+>", "", inner).strip()

        num = None
        if numbered:
            mm = re.match(r"\[(\d+)\]", plain)
            num = mm.group(1) if mm else None
        else:
            num = str(idx)

        doi = DOIS.get(num)
        if "doi:" in plain.lower():
            skipped += 1
            out.append(body[pos:m.end()])
            pos = m.end()
            continue
        if not doi:
            missing.append(num)
            out.append(body[pos:m.end()])
            pos = m.end()
            continue

        new_inner = inner.rstrip()
        if new_inner.endswith("."):
            new_inner = new_inner + " doi:%s." % doi
        else:
            new_inner = new_inner + ". doi:%s." % doi
        out.append(body[pos:m.start()])
        out.append("<li>" + new_inner + "</li>")
        pos = m.end()
        added += 1

    out.append(body[pos:])
    s = head + sep + "".join(out)
    io.open(path, "w", encoding="utf-8", newline="").write(s)
    print("   DOI added: %d | already had DOI: %d | no DOI available: %s"
          % (added, skipped, ", ".join(missing) or "none"))


patch(MAN, numbered=True)
patch(TAP, numbered=False)
