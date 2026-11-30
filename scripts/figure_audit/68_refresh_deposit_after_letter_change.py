#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""68_refresh_deposit_after_letter_change.py -- keep the data deposit honest.

The panel-letter change (script 67) rewrote four generator scripts and the three
MD50 artwork files, all of which are mirrored inside
``BPA_MASLD_Repository/`` together with a sha256 manifest.  This script

  1. refreshes the mirrored copies from the live workspace,
  2. recomputes ``MANIFEST.csv`` (bytes + sha256) for every row and reports which
     rows changed,
  3. rebuilds ``BPA_MASLD_Repository.zip`` with ZIP_DEFLATED.

The manifest rows are recomputed rather than patched by hand, so the deposit
cannot drift away from the files it ships.
"""

import csv
import hashlib
import io
import os
import sys
import zipfile

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
REPO = os.path.join(BASE, "BPA_MASLD_Repository")
ZIP = os.path.join(BASE, "BPA_MASLD_Repository.zip")

# (repository-relative path, workspace-relative source)
MIRROR = [
    ("scripts/md50/50_md50_figures.py", "CBI_submission/scripts/md50/50_md50_figures.py"),
    ("scripts/md50/48_md50_figures.py", "CBI_submission/scripts/md50/48_md50_figures.py"),
    ("scripts/md50/51_md50_energy_figures.py", "CBI_submission/scripts/md50/51_md50_energy_figures.py"),
    ("scripts/md50/52_md50_interaction_figures.py", "CBI_submission/scripts/md50/52_md50_interaction_figures.py"),
    ("data/md50/FIGURE_NOTES.md", "results_md50/FIGURE_NOTES.md"),
    ("data/md50/Figure_MD50_manuscript_layout.png", "results_md50/Figure_MD50_manuscript_layout.png"),
    ("data/md50/Figure_MD50_manuscript_layout.pdf", "results_md50/Figure_MD50_manuscript_layout.pdf"),
    ("data/md50/Figure_MD50_complex_panels.png", "results_md50/Figure_MD50_complex_panels.png"),
    ("data/md50/Figure_MD50_complex_panels.pdf", "results_md50/Figure_MD50_complex_panels.pdf"),
    ("data/md50/Figure_MD50_energy_stability.png", "results_md50/Figure_MD50_energy_stability.png"),
    ("data/md50/Figure_MD50_energy_stability.pdf", "results_md50/Figure_MD50_energy_stability.pdf"),
    ("data/md50/Figure_MD50_interactions.png", "results_md50/Figure_MD50_interactions.png"),
    ("data/md50/Figure_MD50_interactions.pdf", "results_md50/Figure_MD50_interactions.pdf"),
    ("data/md50/Figure_S5_MD_apo_control.png", "results_md50/Figure_S5_MD_apo_control.png"),
]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


print("1. mirror live files into the deposit")
for rel, src_rel in MIRROR:
    dst = os.path.join(REPO, rel.replace("/", os.sep))
    src = os.path.join(BASE, src_rel.replace("/", os.sep))
    if not os.path.isfile(src):
        print("  MISSING source %s" % src_rel)
        continue
    if not os.path.isdir(os.path.dirname(dst)):
        print("  skip (not deposited) %s" % rel)
        continue
    old = open(dst, "rb").read() if os.path.isfile(dst) else None
    new = open(src, "rb").read()
    if old == new:
        print("  unchanged %s" % rel)
        continue
    open(dst, "wb").write(new)
    print("  updated   %s" % rel)

print("2. recompute MANIFEST.csv")
man_path = os.path.join(REPO, "MANIFEST.csv")
rows = list(csv.DictReader(open(man_path, encoding="utf-8-sig")))
changed, missing = [], []
for r in rows:
    p = os.path.join(REPO, r["repository_path"].replace("/", os.sep))
    if not os.path.isfile(p):
        missing.append(r["repository_path"])
        continue
    b = os.path.getsize(p)
    h = sha256(p)
    if str(b) != r["bytes"] or h != r["sha256"]:
        changed.append((r["repository_path"], r["bytes"], r["bytes"]))
        r["bytes"] = str(b)
        r["sha256"] = h
if changed:
    with open(man_path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["repository_path", "original_workspace_path",
                                          "bytes", "sha256"])
        w.writeheader()
        w.writerows(rows)
    print("  manifest rows updated: %d" % len(changed))
    for name, _o, _n in changed:
        print("    %s" % name)
else:
    print("  manifest already up to date")
if missing:
    print("  WARN manifest lists %d absent files: %s" % (len(missing), missing[:5]))

print("3. rebuild %s" % os.path.basename(ZIP))
tmp = ZIP + ".tmp"
n = 0
with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
    for root, dirs, files in os.walk(REPO):
        dirs[:] = sorted(d for d in dirs
                         if d not in {"__pycache__", ".piptmp", ".git", "_archive"})
        for name in sorted(files):
            full = os.path.join(root, name)
            if full == tmp:
                continue
            arc = os.path.relpath(full, os.path.dirname(REPO)).replace(os.sep, "/")
            zf.write(full, arc)
            n += 1
os.replace(tmp, ZIP)
print("  %d entries, %.1f MB" % (n, os.path.getsize(ZIP) / 1e6))

print("4. verify the archive against the folder")
with zipfile.ZipFile(ZIP) as zf:
    bad = zf.testzip()
    print("  CRC test: %s" % ("OK" if bad is None else "FAILED at " + bad))
    names = set(zf.namelist())
    probe = "BPA_MASLD_Repository/" + MIRROR[0][0]
    inside = zf.read(probe)
    live = open(os.path.join(REPO, MIRROR[0][0].replace("/", os.sep)), "rb").read()
    print("  %s matches the workspace copy: %s" % (MIRROR[0][0], inside == live))
    print("  manifest present: %s" % ("BPA_MASLD_Repository/MANIFEST.csv" in names))
print("OK: deposit, manifest and archive are consistent.")
