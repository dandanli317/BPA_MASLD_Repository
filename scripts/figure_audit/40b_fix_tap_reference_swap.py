#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""40b — repair the two TAP reference entries the previous pass could not match.

The TAP list has no [n] prefixes, so 40_rewrite_md_methods_to_gromacs.py appended
the new ff19SB entry but left the OpenMM (Eastman) and ff14SB (Maier) entries in
place.  Match them by author marker and replace the whole <li>.
"""
import os
import re
import sys
import io
import unicodedata

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                    "..", "..", ".."))
TAP = os.path.join(BASE, "TAP_submission", "manuscript", "TAP_manuscript_trimmed.html")

NEW = {
    "Eastman": ("Abraham MJ, Murtola T, Schulz R, P\u00e1ll S, Smith JC, Hess B, "
                "Lindahl E. GROMACS: high performance molecular simulations through "
                "multi-level parallelism from laptops to supercomputers. SoftwareX. "
                "2015;1\u20132:19\u201325. doi:10.1016/j.softx.2015.06.001."),
    "Maier": ("Lindorff-Larsen K, Piana S, Palmo K, Maragakis P, Klepeis JL, "
              "Dror RO, Shaw DE. Improved side-chain torsion potentials for the Amber "
              "ff99SB protein force field. Proteins. 2010;78(8):1950\u20131958. "
              "doi:10.1002/prot.22711."),
}

h = open(TAP, encoding="utf-8").read()
head, sep, tail = re.split(r"(<h2[^>]*>References</h2>)", h, maxsplit=1)
items = re.findall(r"<li[^>]*>.*?</li>", tail, re.S)
print("entries before:", len(items))

out = []
for it in items:
    txt = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", it)).strip()
    hit = next((k for k in NEW if txt.startswith(k + " ")), None)
    if hit:
        print("  replacing %-8s -> %s" % (hit, NEW[hit][:60]))
        out.append("<li>" + NEW[hit] + "</li>")
    else:
        out.append(it)

def key(it):
    t = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", it)).strip()
    t = re.sub(r"^\[\d+\]\s*", "", t)
    return unicodedata.normalize("NFKD", t.split(",")[0]).encode(
        "ascii", "ignore").decode().lower()

ordered = sorted(out, key=key)
first = tail.index(items[0])
last = tail.index(items[-1]) + len(items[-1])
newtail = tail[:first] + "\n".join(ordered) + tail[last:]
open(TAP, "w", encoding="utf-8", newline="").write(head + sep + newtail)

h = open(TAP, encoding="utf-8").read()
print()
print("entries after :", len(re.findall(r"<li[^>]*>.*?</li>", h.split("<h2>References</h2>")[-1], re.S)))
for bad in ["OpenMM", "Amber14SB", "ff14SB", "Maier JA", "Eastman P"]:
    print("  %-14s remaining: %d" % (bad, h.count(bad)))
print()
print("first six entries:")
for it in ordered[:6]:
    print("   ", re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", it)).strip()[:96])
print("last three entries:")
for it in ordered[-3:]:
    print("   ", re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", it)).strip()[:96])
