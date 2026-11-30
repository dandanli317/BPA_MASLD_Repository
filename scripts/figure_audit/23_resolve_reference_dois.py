#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Resolve DOIs, v2 — robust against author-initial parsing problems.

Instead of extracting the title (which breaks on author initials such as
"A.M. Calafat"), each reference is described by its bibliographic tail:
year, volume and first page, taken from the "... Journal. 2014;222(3):313-325."
pattern.  A CrossRef candidate is accepted when

    year matches, and
    volume matches (when the reference has one), and
    first page matches (when the reference has one), and
    >= 85 % of the candidate's title content-words literally occur in the
    reference string (which for a correct match is always the case).

Anything else is reported as unresolved and gets no DOI -- a wrong DOI is worse
than none.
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
API = "https://api.crossref.org/works"
OUT = os.path.join(BASE, "_doi_map.json")

STOP = set("""a an the of in on for and or to with by from at as is are was were be been
using via based into their its this that these those between among during after before""".split())


def words(t):
    return [w.lower() for w in re.findall(r"[A-Za-z][A-Za-z\-]{2,}", t or "") if w.lower() not in STOP]


def get(url, tries=4):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={
                "User-Agent": "doi-resolve/1.0 (mailto:check@example.org)"})
            with urllib.request.urlopen(req, timeout=45) as fh:
                return json.loads(fh.read().decode("utf-8"))
        except Exception:                                   # noqa: BLE001
            if k == tries - 1:
                raise
            time.sleep(3)


def bibliographic_tail(ref):
    """year, volume, first page from the trailing '... 2014;222(3):313-325.'"""
    year = vol = page = None
    m = re.search(r"\b((?:19|20)\d{2})\s*[;:]", ref) or re.search(r"\b((?:19|20)\d{2})\b", ref)
    if m:
        year = int(m.group(1))
    m = re.search(r"\b(?:19|20)\d{2}\s*;\s*(\d+)", ref) or re.search(r";\s*(\d+)\s*[\(:]", ref)
    if m:
        vol = m.group(1)
    m = re.search(r":\s*([0-9]+)\s*(?:[-\u2013][0-9]+)?\s*\.\s*$", ref) or re.search(r":\s*(e?[0-9]+)", ref)
    if m:
        page = m.group(1).lstrip("e")
    return year, vol, page


def main():
    html = io.open(MAN, encoding="utf-8").read()
    refs = re.findall(r"<li>(.*?)</li>", html[html.find("References"):], re.S)
    result, unresolved = {}, []

    for raw in refs:
        ref = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", raw)).strip()
        m = re.match(r"\[(\d+)\]\s*(.*)$", ref)
        num, text = (m.group(1), m.group(2)) if m else ("?", ref)
        year, vol, page = bibliographic_tail(text)
        ref_words = set(words(text))

        q = urllib.parse.urlencode({"query.bibliographic": text[:420], "rows": 5,
                                    "select": "title,container-title,issued,DOI,volume,page,type"})
        try:
            items = get("%s?%s" % (API, q))["message"]["items"]
        except Exception as exc:                            # noqa: BLE001
            print("[%s] NETWORK FAIL %s" % (num, str(exc)[:40]))
            unresolved.append(num)
            continue

        chosen, cand_log = None, None
        for it in items:
            ttl = (it.get("title") or [""])[0]
            if not ttl:
                continue
            y = (it.get("issued", {}).get("date-parts") or [[None]])[0][0]
            iv = str(it.get("volume") or "")
            ip = str(it.get("page") or "").split("-")[0].strip().lstrip("e")
            tw = set(words(ttl))
            if not tw:
                continue
            contain = len(tw & ref_words) / len(tw)

            year_ok = bool(year and y and abs(int(y) - year) <= 1)
            vol_ok = (not vol) or (vol == iv)
            page_ok = (not page) or (page == ip) or (ip and page and ip.startswith(page[:4]))
            if year_ok and vol_ok and page_ok and contain >= 0.85:
                chosen = it
                cand_log = (contain, y, iv, ip, ttl)
                break
            if cand_log is None:
                cand_log = (contain, y, iv, ip, ttl)

        if chosen:
            print("[%s] OK   contain=%.2f y=%s v=%s p=%s -> %s"
                  % (num, cand_log[0], cand_log[1], cand_log[2] or "-",
                     cand_log[3] or "-", chosen["DOI"]))
            result[num] = chosen["DOI"]
        else:
            print("[%s] ---- unresolved" % num)
            if cand_log:
                print("        best cand: contain=%.2f y=%s v=%s p=%s | %s"
                      % cand_log)
                print("        REF tail : y=%s v=%s p=%s" % (year, vol, page))
            unresolved.append(num)
        time.sleep(0.35)

    io.open(OUT, "w", encoding="utf-8").write(json.dumps(result, indent=2, ensure_ascii=False))
    print("\nresolved %d / %d" % (len(result), len(refs)))
    print("unresolved: %s" % (", ".join(unresolved) or "none"))


if __name__ == "__main__":
    main()
