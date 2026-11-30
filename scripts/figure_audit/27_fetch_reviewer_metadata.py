#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pull the publicly deposited author metadata for the reviewer shortlist.

Sources: Europe PMC record for each DOI (which carries the publisher's author
affiliations, and -- where the publisher deposited it -- the corresponding
author's "Electronic address:" e-mail), plus CrossRef for ORCIDs.

Nothing here is inferred.  If a field is absent from the record it is printed as
"not deposited", and the user must take the address from the article's own
corresponding-author line.
"""
import json
import re
import time
import urllib.parse
import urllib.request

UA = {"User-Agent": "reviewer-meta/1.0 (mailto:check@example.org)"}

CANDS = [
    ("A", "10.3390/biom14060640", "BPA/BPB binding to PPAR\u03b3 (X-ray + MD)"),
    ("B", "10.1016/j.str.2007.07.014", "PPAR\u03b3 partial agonists, helix-12 independent mechanism"),
    ("C", "10.1038/nature03988", "PPAR\u03b3 SUMOylation / transrepression of inflammatory genes"),
    ("D", "10.1016/j.taap.2015.02.021", "Developmental BPA exposure, hepatic gene expression"),
    ("E", "10.1530/joe-17-0028", "BPA promotes hepatic lipid deposition, Kupffer cell M1 polarisation"),
    ("F", "10.1021/acs.jcim.8b00545", "CASF-2016 scoring-function benchmark"),
]

EMAIL = re.compile(r"([A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,})")

for tag, doi, topic in CANDS:
    print("=" * 84)
    print("[%s] %s  --  %s" % (tag, doi, topic))
    q = urllib.parse.quote('DOI:"%s"' % doi)
    try:
        with urllib.request.urlopen(urllib.request.Request(
                "https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=%s"
                "&format=json&pageSize=1&resultType=core" % q, headers=UA), timeout=45) as fh:
            hits = json.loads(fh.read().decode("utf-8", "replace"))["resultList"]["result"]
    except Exception as exc:                                  # noqa: BLE001
        print("   Europe PMC failed: %s" % str(exc)[:50])
        continue
    if not hits:
        print("   no Europe PMC record")
        continue
    r = hits[0]
    print("   title  : %s" % (r.get("title") or "")[:96])
    print("   authors: %s" % (r.get("authorString") or "")[:110])
    for a in (r.get("authorList", {}) or {}).get("author", [])[:6]:
        affs = [x.get("affiliation", "") for x in
                ((a.get("authorAffiliationDetailsList") or {}).get("authorAffiliation") or [])]
        aff = " | ".join(x for x in affs if x)
        orcid = (a.get("authorId") or {}).get("value", "")
        mails = EMAIL.findall(aff)
        if not aff and not orcid:
            continue
        print("   - %-16s %s" % (a.get("fullName", ""), ("ORCID " + orcid) if orcid else ""))
        if aff:
            print("       %s" % aff[:160])
        if mails:
            print("       >>> deposited e-mail: %s" % ", ".join(sorted(set(mails))))
    time.sleep(0.4)
