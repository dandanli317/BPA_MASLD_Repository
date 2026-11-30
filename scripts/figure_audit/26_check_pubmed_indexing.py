#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Which of the 35 references are actually indexed in Europe PMC / PubMed?

References to physics journals, force-field papers and conference proceedings are
routinely absent from PubMed; that is expected, not an error.  This table makes
the distinction explicit so a "cannot find it" report can be triaged quickly.
"""
import io
import json
import os
import re
import time
import urllib.parse
import urllib.request

BASE = os.path.dirname(os.path.abspath(__file__))
MAN = os.path.join(BASE, "CBI_submission", "manuscript", "CBI_manuscript.html")
UA = {"User-Agent": "epmc-check/1.0 (mailto:check@example.org)"}

s = io.open(MAN, encoding="utf-8").read()
refs = re.findall(r"<li>(.*?)</li>", s[s.find("References"):], re.S)


def ask(doi):
    q = urllib.parse.quote('DOI:"%s"' % doi)
    url = ("https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=%s"
           "&format=json&pageSize=1&resultType=lite" % q)
    for k in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40) as fh:
                d = json.loads(fh.read().decode())
            r = d.get("resultList", {}).get("result", [])
            return (r[0] if r else None)
        except Exception:                                    # noqa: BLE001
            time.sleep(3)
    return "ERR"


not_indexed, indexed = [], 0
for raw in refs:
    t = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", raw)).strip()
    m = re.match(r"\[(\d+)\]", t)
    num = m.group(1) if m else "?"
    d = re.search(r"doi:(10\.\S+?)\.?$", t)
    if not d:
        print("[%-2s] no DOI" % num)
        continue
    doi = d.group(1)
    r = ask(doi)
    if r == "ERR":
        print("[%-2s] query error" % num)
        continue
    if r:
        indexed += 1
        print("[%-2s] indexed    PMID %-9s %s" % (num, r.get("pmid", "-"),
                                                  (r.get("journalTitle") or "")[:32]))
    else:
        not_indexed.append((num, doi))
        print("[%-2s] NOT in EPMC  %s" % (num, doi))
    time.sleep(0.25)

print("\nindexed in Europe PMC / PubMed: %d / %d" % (indexed, len(refs)))
print("not indexed (expected for physics journals and proceedings):")
for num, doi in not_indexed:
    print("   [%s] %s" % (num, doi))
