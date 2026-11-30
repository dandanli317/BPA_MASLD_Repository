# -*- coding: utf-8 -*-
"""100_verify_deposit_sync.py -- is the Desktop copy now identical to the deposit?

Compares the workspace repository with the Desktop copy: file list, byte sizes,
SHA-256 for every file up to 20 MB plus a fixed sample of the large binaries, and
confirms that the artefacts the current manuscript needs are present.
"""

import hashlib
import io
import os
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

WS = r"D:\DSH Desktop\BPA与MASLD\BPA_MASLD_Repository"
DT = r"C:\Users\Huawei\Desktop\BPA and MASLD\BPA_MASLD_Repository"


def tree(root):
    out = {}
    for r, _d, fs in os.walk(root):
        for f in fs:
            p = os.path.join(r, f)
            out[os.path.relpath(p, root).replace(os.sep, "/")] = os.path.getsize(p)
    return out


a, b = tree(WS), tree(DT)
print("workspace: %d files, %.1f MB" % (len(a), sum(a.values()) / 1e6))
print("desktop  : %d files, %.1f MB" % (len(b), sum(b.values()) / 1e6))
only_a = sorted(set(a) - set(b))
only_b = sorted(set(b) - set(a))
diff = sorted(k for k in set(a) & set(b) if a[k] != b[k])
print("missing on desktop : %d %s" % (len(only_a), only_a[:5]))
print("extra on desktop   : %d %s" % (len(only_b), only_b[:5]))
print("size mismatch      : %d %s" % (len(diff), diff[:5]))


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


checked = mismatched = 0
for rel in sorted(set(a) & set(b)):
    if a[rel] > 20_000_000 and rel not in (
            "raw/md/complex_50ns.edr", "raw/md/complex_50ns.xtc"):
        continue
    ha = sha(os.path.join(WS, rel.replace("/", os.sep)))
    hb = sha(os.path.join(DT, rel.replace("/", os.sep)))
    checked += 1
    if ha != hb:
        mismatched += 1
        print("  HASH MISMATCH: %s" % rel)
print("sha256 compared    : %d files, %d mismatched" % (checked, mismatched))

NEEDED = [
    "raw/md/complex_50ns.xtc", "raw/md/complex_50ns.edr",
    "data/md50/derived.npz", "data/md50/site_timeline.npz",
    "inputs/md/md.mdp", "inputs/md/bpa.itp", "inputs/md/complex.top",
    "inputs/md/md_50ns_apo_legacy.mdp",
    "data/supplementary_tables/Table_S4_KEGG_19gene_full_170.csv",
    "data/supplementary_tables/Table_S6_GO_BP_19gene_significant_675.csv",
    "data/supplementary_tables/Table_S10_cross_dataset_concordance_19_genes.csv",
    "scripts/figure_audit/81_upgrade_figures_600dpi_and_pdf.py",
    "scripts/figure_audit/92_package_supplementary_tables.py",
    "scripts/figure_audit/95_add_full_enrichment_tables.py",
    "scripts/figure_audit/99_refresh_data_repository.py",
    "provenance/SOFTWARE_VERSIONS.md",
    "README.md", "MANIFEST.csv",
]
print("\nrequired artefacts on the Desktop copy")
ok = True
for rel in NEEDED:
    p = os.path.join(DT, rel.replace("/", os.sep))
    present = os.path.isfile(p)
    print("  %-62s %s %s" % (rel, "OK " if present else "MISSING",
                             "%.1f MB" % (os.path.getsize(p) / 1e6) if present else ""))
    ok = ok and present

# the MM-PBSA material must be gone from the deposit
gone = True
for rel in ("data/md_simulation/mmpbsa", "data/md50/mmpbsa", "inputs/md/mmpbsa.in"):
    p = os.path.join(DT, rel.replace("/", os.sep))
    exists = os.path.exists(p)
    print("  %-62s %s" % (rel, "STILL PRESENT" if exists else "removed (as intended)"))
    gone = gone and not exists

# manifest must describe the files actually present
import csv
rows = list(csv.DictReader(open(os.path.join(DT, "MANIFEST.csv"),
                                encoding="utf-8-sig")))
bad = 0
for r in rows:
    p = os.path.join(DT, r["repository_path"].replace("/", os.sep))
    if not os.path.isfile(p) or os.path.getsize(p) != int(r["bytes"]):
        bad += 1
print("\nMANIFEST rows: %d, rows not matching the Desktop files: %d" % (len(rows), bad))

print("\n%s" % ("OK: Desktop copy is identical to the refreshed deposit."
                if not only_a and not only_b and not diff and not mismatched
                and ok and gone and bad == 0 else "ATTENTION: see above"))
