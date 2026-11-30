#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fetch the GSE135251 raw count archive with urllib (curl/schannel refused it)."""

import os
import sys
import time
import urllib.request

URL = ("https://ftp.ncbi.nlm.nih.gov/geo/series/GSE135nnn/GSE135251/suppl/"
       "GSE135251_RAW.tar")
OUT = r"D:\DSH Desktop\BPA与MASLD\data\geo_cache\GSE135251_RAW.tar"

os.makedirs(os.path.dirname(OUT), exist_ok=True)
start = time.time()
try:
    with urllib.request.urlopen(URL, timeout=120) as r, open(OUT, "wb") as f:
        total = int(r.headers.get("Content-Length") or 0)
        got = 0
        while True:
            chunk = r.read(1 << 20)
            if not chunk:
                break
            f.write(chunk)
            got += len(chunk)
            if got % (10 << 20) < (1 << 20):
                print("  %.1f / %.1f MB (%.0f s)"
                      % (got / 1e6, total / 1e6, time.time() - start), flush=True)
except Exception as e:
    print("DOWNLOAD FAILED: %r" % (e,), flush=True)
    sys.exit(1)
print("done: %.1f MB in %.0f s" % (os.path.getsize(OUT) / 1e6, time.time() - start))
