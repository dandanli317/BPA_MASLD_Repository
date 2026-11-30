#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""64_update_repository_for_50ns.py

The Data Availability statement points at "the project repository", but the repository
built earlier still describes the 3.077 ns apo run only: its inputs/md held
md_50ns.mdp (the old apo .mdp) and its README says GROMACS 2021.4.  This script adds the
50 ns material and refreshes the manifest and README.
"""
import csv
import hashlib
import os
import shutil
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                    "..", "..", ".."))
REPO = os.path.join(BASE, "BPA_MASLD_Repository")


def R(*p):
    return os.path.join(BASE, *p)


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


new_rows = []          # (repo_rel, origin_rel, size)


def copy(src_rel, dst_rel):
    src = R(*src_rel.split("/"))
    if not os.path.isfile(src):
        print("   MISSING", src_rel)
        return
    dst = os.path.join(REPO, dst_rel.replace("/", os.sep))
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copy2(src, dst)
    new_rows.append((dst_rel, src_rel, os.path.getsize(src)))
    print("   %-52s <- %s" % (dst_rel, src_rel))


def copy_tree(src_rel, dst_rel, skip_ext=()):
    root = R(*src_rel.split("/"))
    n = 0
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in ("__pycache__", ".piptmp")]
        for f in sorted(fns):
            if f.lower().endswith(skip_ext):
                continue
            full = os.path.join(dp, f)
            rel = os.path.relpath(full, root).replace(os.sep, "/")
            copy(src_rel + "/" + rel, dst_rel + "/" + rel)
            n += 1
    return n


print("=" * 78)
print("1. scripts and analysis for the 50 ns run")
print("=" * 78)
n = copy_tree("CBI_submission/scripts/md50", "scripts/md50")
print("   %d script file(s)" % n)
n = copy_tree("results_md50", "data/md50", skip_ext=(".tiff",))
print("   %d analysis file(s) (TIFFs skipped)" % n)

print()
print("=" * 78)
print("2. input files that actually ran")
print("=" * 78)
for f in ("em.mdp", "nvt.mdp", "npt.mdp", "md.mdp", "bpa.itp", "complex.top",
          "posre.itp", "run_md.bat", "analyze_md.bat"):
    copy("BPA_GROMACS/run/" + f, "inputs/md/" + f)
old_apo = os.path.join(REPO, "inputs", "md", "md_50ns.mdp")
if os.path.isfile(old_apo):
    os.rename(old_apo, os.path.join(REPO, "inputs", "md", "md_50ns_apo_legacy.mdp"))
    new_rows.append(("inputs/md/md_50ns_apo_legacy.mdp",
                     "results/md_simulation/run/md_50ns.mdp",
                     os.path.getsize(os.path.join(REPO, "inputs", "md",
                                                  "md_50ns_apo_legacy.mdp"))))
    print("   renamed md_50ns.mdp -> md_50ns_apo_legacy.mdp (it is the apo run's input)")

print()
print("=" * 78)
print("3. raw trajectory of the 50 ns run (785 MB)")
print("=" * 78)
copy("BPA-md-50ns/md.xtc", "raw/md/complex_50ns.xtc")
copy("BPA-md-50ns/md.edr", "raw/md/complex_50ns.edr")

print()
print("=" * 78)
print("4. manifest")
print("=" * 78)
man = os.path.join(REPO, "MANIFEST.csv")
rows = {}
if os.path.isfile(man):
    with open(man, encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            rows[r["repository_path"]] = r
for dst, src, size in new_rows:
    rows[dst] = {"repository_path": dst, "original_workspace_path": src,
                 "bytes": str(size), "sha256": ""}
out = []
for k in sorted(rows):
    r = dict(rows[k])
    p = os.path.join(REPO, k.replace("/", os.sep))
    if not os.path.isfile(p):
        continue
    r["bytes"] = str(os.path.getsize(p))
    r["sha256"] = sha256(p)
    out.append(r)
with open(man, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["repository_path", "original_workspace_path",
                                      "bytes", "sha256"])
    w.writeheader()
    w.writerows(out)
total = sum(int(r["bytes"]) for r in out)
print("   %d files, %.1f MB" % (len(out), total / 1e6))

print()
print("=" * 78)
print("5. README")
print("=" * 78)
rd = os.path.join(REPO, "README.md")
t = open(rd, encoding="utf-8").read()
t = t.replace("* GROMACS 2021.4\n",
              "* GROMACS 2026.3 (50 ns complex production) and GROMACS 2021.4 (3.077 ns apo control)\n")
SECTION = """
## 6. 50 ns complex simulation (added after the MD revision)

The manuscript reports a 50 ns NPT trajectory of the BPA-PPARG complex. Its material is
here:

| Path | Content |
|---|---|
| `inputs/md/em.mdp`, `nvt.mdp`, `npt.mdp`, `md.mdp` | the four control files that ran (ASCII, cleaned) |
| `inputs/md/bpa.itp`, `complex.top`, `posre.itp` | ligand topology, system topology, position restraints |
| `inputs/md/run_md.bat`, `analyze_md.bat` | the run and analysis batch scripts |
| `inputs/md/md_50ns_apo_legacy.mdp` | input of the earlier 3.077 ns apo control (kept for traceability) |
| `raw/md/complex_50ns.xtc` | 50 ns trajectory, 5001 frames at 10 ps (785 MB) |
| `raw/md/complex_50ns.edr` | energy file, 25 001 rows at 2 ps |
| `data/md50/` | all derived quantities: `derived.npz`, `site_timeline.npz`, summary/contact/H-bond CSVs, figure PNGs |
| `scripts/md50/` | the analysis and figure scripts that produced them |

Note on `nstenergy`: in the original `md.mdp` the directive had been absorbed by the
preceding comment, so GROMACS used its default of 1000 steps (2 ps) - this is why
`complex_50ns.edr` holds 25 001 rows rather than 5001. The deposited copy spells the
directive out explicitly at that value. The trajectory sampling (`nstxout-compressed =
5000`, i.e. 10 ps) is unchanged, so the physics is identical.

"""
if "## 6. 50 ns complex simulation" not in t:
    t = t.rstrip() + "\n" + SECTION
open(rd, "w", encoding="utf-8", newline="\n").write(t)
print("   README updated (environment line + section 6)")
