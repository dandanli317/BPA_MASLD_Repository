# -*- coding: utf-8 -*-
"""Fetch the AutoDock Vina 1.2.7 Windows binary and the 2PRG crystal structure."""

import io
import os
import sys
import urllib.request

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = r"D:\DSH Desktop\BPA与MASLD"
os.makedirs(os.path.join(BASE, "tools", "vina"), exist_ok=True)

TARGETS = [
    ("https://github.com/forlilab/AutoDock-Vina/releases/download/v1.2.7/vina_1.2.7_win.exe",
     os.path.join(BASE, "tools", "vina", "vina.exe")),
    ("https://files.rcsb.org/download/2PRG.pdb",
     os.path.join(BASE, "tools", "docking", "2PRG.pdb")),
]
os.makedirs(os.path.join(BASE, "tools", "docking"), exist_ok=True)

for url, out in TARGETS:
    try:
        with urllib.request.urlopen(url, timeout=120) as r, open(out, "wb") as f:
            size = 0
            while True:
                chunk = r.read(1 << 16)
                if not chunk:
                    break
                f.write(chunk)
                size += len(chunk)
        print("%-14s %8.2f MB  %s" % (os.path.basename(out), size / 1e6, out))
    except Exception as e:
        print("%-14s FAILED: %r" % (os.path.basename(out), e))
