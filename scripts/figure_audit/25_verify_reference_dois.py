#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Spot-check that the DOIs now in the manuscript resolve to the intended papers."""
import io
import json
import os
import re
import time
import urllib.request

BASE = os.path.dirname(os.path.abspath(__file__))
MAN = os.path.join(BASE, "CBI_submission", "manuscript", "CBI_manuscript.html")

s = io.open(MAN, encoding="utf-8").read()
refs = re.findall(r"<li>(.*?)</li>", s[s.find("References"):], re.S)

pairs = []
for r in refs:
    t = re.sub(r"<[^>]+>", "", r).strip()
    m = re.match(r"\[(\d+)\]", t)
    d = re.search(r"doi:(10\.\S+?)\.?$", t)
    if m and d:
        pairs.append((m.group(1), d.group(1), t))

print("references with DOI: %d / %d" % (len(pairs), len(refs)))

# verify all of them resolve (cheap HEAD-like metadata fetch), print first mismatch
bad = []
for num, doi, t in pairs:
    try:
        req = urllib.request.Request("https://api.crossref.org/works/" + doi,
                                     headers={"User-Agent": "doi-check/1.0 (mailto:check@example.org)"})
        with urllib.request.urlopen(req, timeout=40) as fh:
            msg = json.loads(fh.read().decode())["message"]
        ttl = re.sub(r"<[^>]+>", "", (msg.get("title") or [""])[0])
        yr = (msg.get("issued", {}).get("date-parts") or [[None]])[0][0]
        ok = True
        print("  [%-2s] %-42s -> %s (%s)" % (num, doi[:42], ttl[:52], yr))
    except Exception as exc:                                # noqa: BLE001
        print("  [%-2s] %-42s -> FAIL %s" % (num, doi[:42], str(exc)[:40]))
        bad.append(num)
    time.sleep(0.25)

print("\nfailed to resolve: %s" % (", ".join(bad) or "none"))
