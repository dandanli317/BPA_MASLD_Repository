#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Verify the manuscript's reference list against CrossRef.

Written after a fabricated reference was found in this manuscript: ref [9]
listed authors, a title, an issue and a DOI that do not exist. CrossRef's
bibliographic matcher returns no record for that title, while the other 33
references all resolve to the paper actually cited.

Usage:
    python 22_verify_references.py

For each reference it prints the title it extracted and the title CrossRef
returned, plus a token-overlap score. A low score with a visibly different title
means the reference needs a manual look. This is a screening aid, not an oracle:
several genuine references (e.g. book chapters, software papers) legitimately
score low, so always compare the two printed titles.
"""
import io
import json
import os
import re
import time
import urllib.parse
import urllib.request

BASE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                    "..", "..", ".."))
MAN = os.path.join(BASE, "CBI_submission", "manuscript", "CBI_manuscript.html")
API = "https://api.crossref.org/works"

STOP = set("""a an the of in on for and or to with by from at as is are was were be been
using via based into their its this that these those between among during after before
study studies analysis role effect effects new novel human humans mouse mice rat rats""".split())


def tokens(t):
    return {w.lower() for w in re.findall(r"[A-Za-z][A-Za-z\-]{2,}", t or "")} - STOP


def get(url, tries=4):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={
                "User-Agent": "ref-verify/1.0 (mailto:check@example.org)"})
            with urllib.request.urlopen(req, timeout=45) as fh:
                return json.loads(fh.read().decode("utf-8"))
        except Exception:                                  # noqa: BLE001
            if k == tries - 1:
                raise
            time.sleep(3)


def split_title(ref):
    segs = [s.strip() for s in ref.split(". ") if s.strip()]
    for i, s in enumerate(segs):
        if re.match(r"^(19|20)\d{2}", s) or re.search(r"\b(19|20)\d{2};", s):
            if i >= 2:
                return " ".join(segs[1:i - 1]).strip(" .")
    return " ".join(segs[1:3])


def main():
    html = io.open(MAN, encoding="utf-8").read()
    refs = re.findall(r"<li>(.*?)</li>", html[html.find("References"):], re.S)
    suspect = []
    for raw in refs:
        ref = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", raw)).strip()
        m = re.match(r"\[(\d+)\]\s*(.*)$", ref)
        num, text = (m.group(1), m.group(2)) if m else ("?", ref)
        title = split_title(text)
        q = urllib.parse.urlencode({"query.bibliographic": text[:400], "rows": 3,
                                    "select": "title,container-title,issued,DOI"})
        try:
            items = get("%s?%s" % (API, q))["message"]["items"]
        except Exception as exc:                            # noqa: BLE001
            print("[%s] NETWORK FAIL %s" % (num, str(exc)[:50]))
            suspect.append(num)
            continue
        rt = tokens(title)
        best, bs = None, 0.0
        for it in items:
            ht = tokens(" ".join(it.get("title") or []) +
                        " " + " ".join(it.get("container-title") or []))
            if ht:
                sc = len(rt & ht) / max(1, len(rt))
                if sc > bs:
                    best, bs = it, sc
        if best is None:
            print("[%s] NO MATCH" % num)
            suspect.append(num)
            continue
        flag = "ok " if bs >= 0.80 else "?? "
        if bs < 0.80:
            suspect.append(num)
        print("[%s] %s %3.0f%% | REF: %s" % (num, flag, bs * 100, title[:90]))
        print("           FIND: %s" % (best.get("title") or ["?"])[0][:90])
        time.sleep(0.4)
    print("\nneeds manual check: %s" % (", ".join(suspect) or "none"))


if __name__ == "__main__":
    main()
