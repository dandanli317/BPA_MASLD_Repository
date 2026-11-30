#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""54_remove_mmpbsa_results.py

The deposited MM-PBSA result is unusable: in the dry trajectory fed to
gmx_MMPBSA the ligand sits 62-68 A from the protein in every frame, so the
"complex" had no BPA-protein contact and the decomposition returns
dVdW = -2.06 kcal/mol and dG ~ 0.  Nothing quantitative can be salvaged from it,
so it is removed from the manuscript and the supplement rather than re-explained.

Removed
  * Methods paragraph "MM-PBSA binding free energy calculations"
  * Results paragraph "MM-PBSA binding free energy" (dG_GB 0.00 / dG_PB -0.09)
  * reference for gmx_MMPBSA, and the list is renumbered / re-alphabetised
  * Supplementary Table S7C and the "Reconciling the Near-Zero dG" discussion
  * Figure S1 caption and schematic box mention of MM-PBSA
  * binding_energy block from every md_integration_summary.json
  * FINAL_RESULTS_MMPBSA.dat and the two Table_S7C source files (archived)

Kept
  * the literature context (the 100 ns MD/MM-GBSA study gave -20 to -31 kcal/mol),
    stated without comparing it to a number of our own
  * Table S7A / S7B and S8 - deleting S7C does not shift any table number

Run from the workspace root.
"""
import json
import os
import re
import shutil
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                    "..", "..", ".."))


def R(*p):
    return os.path.join(BASE, *p)


CBI = R("CBI_submission", "manuscript", "CBI_manuscript.html")
TAP = R("TAP_submission", "manuscript", "TAP_manuscript_trimmed.html")
SUPP = [R("CBI_submission", "supplementary", "supplementary_materials.html"),
        R("TAP_submission", "supplementary", "supplementary_materials.html")]

OLD_SHARED = ("that estimate rests on a far longer trajectory, several replicas and a "
              "different free-energy method, and is therefore not directly comparable "
              "with the single-trajectory 100 ps MM-PBSA value reported here, from which "
              "no binding affinity is claimed.")
NEW_SHARED = ("Those values rest on a far longer trajectory, several replicas and a "
              "different free-energy method; no free-energy calculation is attempted on "
              "the trajectories reported here, and no binding affinity is claimed.")

OLD_DISC = ("is the appropriate structural reference for bisphenol binding to PPARG, "
            "and the present 100 ps MM-PBSA estimate is not comparable with it.")
NEW_DISC = ("is the appropriate structural reference for bisphenol binding to PPARG; "
            "the trajectories reported here are far shorter and are used only for "
            "structural characterisation.")


def remove_paragraph_containing(h, marker, label):
    """Delete the whole <p>...</p> element that contains `marker`."""
    i = h.index(marker)
    pstart = h.rindex("<p", 0, i)
    pend = h.index("</p>", i) + len("</p>")
    removed = h[pstart:pend]
    print("   removed %-44s (%d chars)" % (label, len(removed)))
    return h[:pstart] + h[pend:]


def remove_between(h, start_marker, end_marker, label):
    i = h.index(start_marker)
    j = h.index(end_marker, i)
    print("   removed %-44s (%d chars)" % (label, j - i))
    return h[:i] + h[j:]


def edit_manuscript(path, numbered):
    h = open(path, encoding="utf-8").read()
    print("--", os.path.relpath(path, BASE))
    n0 = len(h)

    h = remove_paragraph_containing(
        h, "<strong>MM-PBSA binding free energy calculations.</strong>",
        "Methods: MM-PBSA paragraph")
    # NOTE: the Results MM-PBSA <p> was never closed in the source - it runs
    # straight into the "3.9 Virtual Screening" heading, so deleting up to the
    # next </p> would swallow section 3.9.  Cut to the 3.9 heading instead.
    h = remove_between(
        h, "<p>\n<strong>MM-PBSA binding free energy.</strong>",
        "<h3>3.9 Virtual Screening of BPA Structural Analogs</h3>",
        "Results: MM-PBSA paragraph")

    n = h.count(OLD_SHARED)
    print("   shared MD/MM-GBSA sentence          : %d" % n)
    h = h.replace(OLD_SHARED, NEW_SHARED)

    n = h.count(OLD_DISC)
    print("   Discussion comparison sentence      : %d" % n)
    h = h.replace(OLD_DISC, NEW_DISC)

    OLD = ("simulation protocol, backbone RMSD, RMSF, Rg, BPA-protein distance and the "
           "MM-PBSA energy components")
    NEW = "simulation protocol, backbone RMSD, RMSF, Rg and BPA-protein distance"
    print("   Figure 5 legend phrase              : %d" % h.count(OLD))
    h = h.replace(OLD, NEW)

    if numbered:
        pat = re.compile(r"<li>\[29\] M\.S\. Vald\u00e9s-Tresanco.*?</li>\s*", re.S)
    else:
        pat = re.compile(r"<li>Vald\u00e9s-Tresanco MS.*?</li>\s*", re.S)
    m = pat.search(h)
    assert m, "gmx_MMPBSA reference entry not found"
    print("   removed gmx_MMPBSA reference entry  : %d chars" % len(m.group(0)))
    h = h[:m.start()] + h[m.end():]

    open(path, "w", encoding="utf-8", newline="").write(h)
    print("   length %d -> %d" % (n0, len(h)))


def renumber_cbi():
    h = open(CBI, encoding="utf-8").read()
    head, sep, tail = re.split(r"(<h2[^>]*>References</h2>)", h, maxsplit=1)
    head = re.sub(r"\[(\d+(?:\s*,\s*\d+)*)\]",
                  lambda m: "@@G:" + re.sub(r"\s+", "", m.group(1)) + "@@", head)
    order = []
    for m in re.finditer(r"@@G:([0-9,]+)@@", head):
        for n in m.group(1).split(","):
            n = int(n)
            if n not in order:
                order.append(n)
    mapping = {old: new for new, old in enumerate(order, start=1)}
    print("   cited references: %d -> renumbered 1..%d" % (len(order), len(order)))
    head = re.sub(r"@@G:([0-9,]+)@@",
                  lambda m: "[%s]" % ", ".join(str(n) for n in sorted(
                      mapping[int(x)] for x in m.group(1).split(","))), head)
    items = re.findall(r"<li[^>]*>.*?</li>", tail, re.S)
    byold = {int(re.search(r"\[(\d+)\]", it).group(1)): it for it in items}
    assert len(byold) == len(order), (len(byold), len(order))
    new_items = [re.sub(r"\[(\d+)\]", "[%d]" % mapping[o], byold[o], count=1)
                 for o in sorted(byold, key=lambda o: mapping[o])]
    first = tail.index(items[0])
    last = tail.index(items[-1]) + len(items[-1])
    newtail = tail[:first] + "\n".join(new_items) + "\n" + tail[last:]
    open(CBI, "w", encoding="utf-8", newline="").write(head + sep + newtail)


def realpha_tap():
    import unicodedata
    h = open(TAP, encoding="utf-8").read()
    head, sep, tail = re.split(r"(<h2[^>]*>References</h2>)", h, maxsplit=1)
    items = re.findall(r"<li[^>]*>.*?</li>", tail, re.S)

    def key(it):
        t = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", it)).strip()
        return unicodedata.normalize("NFKD", t.split(",")[0]).encode(
            "ascii", "ignore").decode().lower()

    ordered = sorted(items, key=key)
    first = tail.index(items[0])
    last = tail.index(items[-1]) + len(items[-1])
    newtail = tail[:first] + "\n".join(ordered) + tail[last:]
    open(TAP, "w", encoding="utf-8", newline="").write(head + sep + newtail)
    print("   entries %d, re-sorted %s -> %s"
          % (len(items), key(ordered[0]), key(ordered[-1])))


def edit_supplementary():
    for p in SUPP:
        h = open(p, encoding="utf-8").read()
        print("--", os.path.relpath(p, BASE))
        n0 = len(h)
        h = remove_between(h,
                           "<h3>Table S7C. MM-PBSA Binding Free Energy (GB, igb=5)</h3>",
                           "<!-- ===== Table S8 ===== -->",
                           "Table S7C + reconciliation block")
        OLD = ", MM-PBSA free energy estimation"
        print("   Figure S1 caption phrase            : %d" % h.count(OLD))
        h = h.replace(OLD, "")
        open(p, "w", encoding="utf-8", newline="").write(h)
        print("   length %d -> %d" % (n0, len(h)))


def clean_json():
    for dp, dn, fn in os.walk(BASE):
        if any(s in dp for s in ("_archive", "__pycache__", ".piptmp")):
            continue
        for f in fn:
            if f != "md_integration_summary.json":
                continue
            p = os.path.join(dp, f)
            d = json.load(open(p, encoding="utf-8"))
            if "binding_energy" not in d:
                print("   %-58s already clean" % os.path.relpath(p, BASE))
                continue
            del d["binding_energy"]
            with open(p, "w", encoding="utf-8", newline="\n") as fh:
                json.dump(d, fh, indent=2, ensure_ascii=False)
            print("   %-58s binding_energy removed" % os.path.relpath(p, BASE))


def main():
    print("=" * 74)
    print("1. CBI manuscript")
    print("=" * 74)
    edit_manuscript(CBI, True)
    renumber_cbi()
    print()
    print("=" * 74)
    print("2. TAP manuscript")
    print("=" * 74)
    edit_manuscript(TAP, False)
    realpha_tap()
    print()
    print("=" * 74)
    print("3. Supplementary materials")
    print("=" * 74)
    edit_supplementary()
    print()
    print("=" * 74)
    print("4. md_integration_summary.json")
    print("=" * 74)
    clean_json()
    print()
    print("=" * 74)
    print("5. archive the unusable MM-PBSA artefacts")
    print("=" * 74)
    dst_dir = R("_archive", "mmpbsa_unusable")
    moved = 0
    for rel in (("CBI_submission", "supplementary", "FINAL_RESULTS_MMPBSA.dat"),
                ("manuscript", "supplemental", "Table_S7C_MMPBSA_energy_components.csv"),
                ("manuscript", "supplemental", "Table_S7C_MMPBSA_full_output.dat"),
                ("results", "md_simulation", "mmpbsa", "md_run", "FINAL_RESULTS_MMPBSA.dat")):
        p = R(*rel)
        if os.path.isfile(p):
            os.makedirs(dst_dir, exist_ok=True)
            shutil.move(p, os.path.join(dst_dir, rel[-1]))
            print("   moved", os.path.relpath(p, BASE))
            moved += 1
    print("   %d file(s) archived to _archive/mmpbsa_unusable/" % moved)


if __name__ == "__main__":
    main()
