#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""74_reference_count_history.py -- what happened to the two lost references?

Compares the reference list of every surviving manuscript snapshot so the answer
to "there used to be 36, now there are 34" comes from the files, not from memory.

Each snapshot is parsed from the ``<div class="references">`` block (one ``<li>``
per reference).  References are keyed by DOI, which is immune to renumbering and
to the different citation styles of the CBI (numbered) and TAP (author-year)
editions.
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


SNAPSHOTS = [
    ("pre_mmpbsa_removal", R("_archive", "pre_mmpbsa_removal", "CBI_manuscript.html")),
    ("pre_refix_backup", R("_archive", "pre_refix_backup", "CBI_manuscript.html")),
    ("pre_50ns_rewrite", R("_archive", "pre_50ns_rewrite", "CBI_manuscript.html")),
    ("current CBI", R("CBI_submission", "manuscript", "CBI_manuscript.html")),
    ("current TAP", R("TAP_submission", "manuscript", "TAP_manuscript_trimmed.html")),
]


def strip_tags(s):
    s = re.sub(r"<[^>]+>", "", s)
    for a, b in (("&amp;", "&"), ("&lt;", "<"), ("&gt;", ">"), ("&quot;", '"'),
                 ("&#39;", "'"), ("&nbsp;", " ")):
        s = s.replace(a, b)
    return re.sub(r"\s+", " ", s).strip()


def reference_list(path):
    if not os.path.isfile(path):
        return None
    html = open(path, encoding="utf-8").read()
    m = re.search(r'<div class="references".*?</div>', html, re.S)
    if not m:
        return None
    return [strip_tags(i) for i in re.findall(r"<li[^>]*>(.*?)</li>", m.group(0), re.S)]


def doi_of(ref):
    m = re.search(r"doi:\s*(10\.\d{4,9}/[^\s<]+)", ref, re.I)
    if not m:
        return None
    return m.group(1).rstrip(".,;").lower()


def short(ref):
    """Author + year + journal, for printing."""
    r = re.sub(r"^\[\d+\]\s*", "", ref)
    return r[:150]


lists = {}
for name, path in SNAPSHOTS:
    refs = reference_list(path)
    if refs is None:
        print("%-20s : file not found" % name)
        continue
    lists[name] = refs
    nodoi = [r for r in refs if not doi_of(r)]
    print("%-20s : %2d references (%d without DOI)" % (name, len(refs), len(nodoi)))

cur = lists["current CBI"]
cur_dois = {doi_of(r) for r in cur if doi_of(r)}

print("\n" + "=" * 100)
print("PAIRWISE DIFF: each snapshot vs the current CBI list")
print("=" * 100)
for name, _ in SNAPSHOTS:
    if name in ("current CBI", "current TAP") or name not in lists:
        continue
    old = lists[name]
    old_dois = {doi_of(r) for r in old if doi_of(r)}
    removed = [r for r in old if doi_of(r) not in cur_dois]
    added = [r for r in cur if doi_of(r) not in old_dois]
    print("\n%s : %d refs   ->   current : %d refs" % (name, len(old), len(cur)))
    print("  removed since then (%d):" % len(removed))
    for r in removed:
        print("    - " + short(r))
    print("  added since then (%d):" % len(added))
    for r in added:
        print("    + " + short(r))
    print("  arithmetic: %d - %d + %d = %d"
          % (len(old), len(removed), len(added), len(old) - len(removed) + len(added)))

# Which citations in the pre-MM-PBSA snapshot referenced the removed items?
print("\n" + "=" * 100)
print("CONTEXT: where did the removed references appear in the text?")
print("=" * 100)
old_html = open(R("_archive", "pre_mmpbsa_removal", "CBI_manuscript.html"),
                encoding="utf-8").read()
# numbered style: find the removed entries' numbers in that snapshot
old_refs = lists["pre_mmpbsa_removal"]
removed_numbers = []
for i, r in enumerate(old_refs, 1):
    if doi_of(r) not in cur_dois:
        removed_numbers.append(i)
print("\nreferences dropped between that snapshot and now (their numbers there): %s"
      % removed_numbers)
body = old_html.split('<div class="references"')[0]
plain = re.sub(r"<[^>]+>", " ", body)
plain = re.sub(r"\s+", " ", plain)
for n in removed_numbers:
    pat = re.compile(r"\[([\d,\s\u2013-]*\b%d\b[\d,\s\u2013-]*)\]" % n)
    hits = [m.start() for m in pat.finditer(plain)]
    print("\n  [%d] appears %d time(s) as a citation in that snapshot" % (n, len(hits)))
    for h in hits[:3]:
        print("     ..." + plain[max(0, h - 160):h + 60].strip() + " ...")
