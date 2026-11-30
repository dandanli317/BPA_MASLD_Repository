#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""56_apply_50ns_md_rewrite.py

Applies Option A: the manuscript now reports the 50 ns BPA-PPARG complex run as the
MD result, and the 3.077 ns apo run is demoted to Supplementary Figure S4.

Rewritten: §2.4 (MD methods), §3.7 (appended reconciliation paragraph + H11 range
fix), §3.8 (whole section), the abstract clause, the Figure 5 legend, and highlight 5.
Reference for ff19SB (Tian 2020) becomes uncited and is removed; the list is
renumbered (CBI) / re-alphabetised (TAP).

Run from the workspace root.
"""
import os
import re
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                    "..", "..", ".."))


def R(*p):
    return os.path.join(BASE, *p)


CBI = R("CBI_submission", "manuscript", "CBI_manuscript.html")
TAP = R("TAP_submission", "manuscript", "TAP_manuscript_trimmed.html")
HL = R("CBI_submission", "CBI_Highlights.md")

# ---------------------------------------------------------------- citation strings
CIT = {
    "num": dict(gromacs="[19]", pme="[20]", ff99="[21]", tip3p="[22]",
                gaff="[24]", acpype="[25]", mdtraj="[27]", mdanal="[28]",
                useini="[26]"),
    "ay": dict(gromacs="(Abraham et al., 2015)", pme="(Essmann et al., 1995)",
               ff99="(Lindorff-Larsen et al., 2010)",
               tip3p="(Jorgensen et al., 1983)", gaff="(Wang et al., 2004)",
               acpype="(Sousa da Silva and Vranken, 2012)",
               mdtraj="(McGibbon et al., 2015)", mdanal="(Gowers et al., 2016)",
               useini="(Useini et al., 2024)"),
}

M24 = (
    "All-atom molecular dynamics simulations were run with GROMACS 2026.3 {gromacs}. "
    "The BPA-PPARG complex was built from the docked structure (PDB: 2PRG, chain A, "
    "residues 207\u2013477) and described with the AMBER99SB-ILDN force field {ff99} and "
    "the TIP3P water model {tip3p}; BPA was parameterized with ACPYPE {acpype} using the "
    "general Amber force field {gaff} with AM1-BCC charges. The system was placed in a "
    "rhombic dodecahedron box with 1.0 nm padding and neutralized with Na\u207a/Cl\u207b "
    "ions to a nominal 0.15 M ionic strength. Long-range electrostatics were treated with "
    "the Particle Mesh Ewald method {pme} (r_coulomb = r_vdw = 1.0 nm) with long-range "
    "dispersion corrections applied to energy and pressure, and bonds involving hydrogen "
    "were constrained with LINCS, allowing a 2 fs timestep. The protocol comprised: "
    "(i) energy minimization (steepest descent, 50,000 steps); (ii) 100 ps NVT "
    "equilibration at 300 K under position restraints on the protein, using the V-rescale "
    "thermostat (time constant 0.1 ps); (iii) 100 ps NPT equilibration at 300 K and 1 bar "
    "with the restraints retained, using the C-rescale barostat (time constant 2.0 ps); "
    "and (iv) a 50 ns NPT production run at 300 K and 1 bar with frames written every "
    "10 ps. The equilibration and production input files (em.mdp, nvt.mdp, npt.mdp, "
    "md.mdp, bpa.itp, complex.top) are provided in the supplementary materials. "
    "Trajectory analysis was performed using MDTraj (version 1.11) {mdtraj} and "
    "MDAnalysis (version 2.9.0) {mdanal}."
)

M24B = (
    "As a control on the apo receptor, the PPARG ligand-binding domain without ligand was "
    "also simulated for 3.077 ns in the NPT ensemble with GROMACS 2021.4 and the same "
    "protein force field, using a Reaction-Field treatment of long-range electrostatics. "
    "That run predates the 50 ns complex protocol described above, differs from it in "
    "engine version, electrostatic scheme and length, and is consequently reported "
    "separately in Supplementary Figure S4; it is not used to support any conclusion in "
    "this work."
)

S37_ADD = (
    "<strong>Reconciliation with the crystallographic site.</strong> The 50 ns trajectory "
    "resolves much of the discrepancy between the docked H11 pose and the crystallographic "
    "bisphenol site. BPA begins in the H11 sub-pocket with exactly the Thr447/Glu448 "
    "hydrogen bonds predicted by docking, but after approximately 4 ns it migrates to a "
    "second surface region lined by Met252, Met256, Leu255, Val277, Glu259, Arg280 and "
    "Asn253, where a hydrogen bond to Glu259 becomes the dominant interaction "
    "(Section 3.8). That second region lies on the \u03a9-loop/H3 face \u2014 the same face "
    "as the C285-adjacent site occupied by BPA and bisphenol B in the co-crystal "
    "structures {useini}. The two descriptions are therefore not mutually exclusive: a "
    "single trajectory samples both the docking-predicted H11 site and the "
    "crystallographic H3/C285 region, with the latter dominating on this timescale. Which "
    "site is populated in cells, and whether occupancy of either is sufficient to alter "
    "co-activator recruitment, has to be settled experimentally."
)

S38 = (
    "The BPA-PPARG complex was simulated for 50 ns in explicit TIP3P solvent at 300 K and "
    "1 bar after 100 ps NVT and 100 ps NPT equilibration (GROMACS 2026.3, "
    "AMBER99SB-ILDN; 5001 frames at 10 ps intervals; Supplementary Table S7). The system "
    "was stable throughout: the backbone RMSD reached a plateau of 2.26 \u00b1 0.31 \u00c5 "
    "within approximately 3 ns and remained flat across five consecutive 10-ns blocks "
    "(2.12, 2.59, 2.29, 2.13 and 2.19 \u00c5), the radius of gyration stayed at "
    "19.28 \u00b1 0.15 \u00c5, the solvent-accessible surface area at 144.2 \u00b1 "
    "2.8 nm\u00b2, and the secondary-structure content (59.5 % helix, 4.6 % sheet, 35.5 % "
    "coil) did not change over the run. Temperature (299.99 \u00b1 1.61 K), pressure "
    "(0.53 \u00b1 135 bar) and density (1023.1 \u00b1 2.4 kg m\u207b\u00b3) behaved as "
    "expected (Figure 5A, C; Supplementary Table S7)."
    "</p>\n\n<p>\n"
    "Per-residue C\u03b1 RMSF averaged 1.08 \u00c5 across the ligand-binding domain, the "
    "highest value (4.14 \u00c5) being at the N-terminus. The ligand-binding helices were "
    "uniformly rigid: H3 (281\u2013305) 0.82 \u00c5, H5 (340\u2013352) 0.82 \u00c5 and "
    "H11 (434\u2013448) 0.86 \u00c5, with appreciable motion confined to H12 "
    "(462\u2013476; 1.60 \u00c5) (Figure 5B). The H11 sub-pocket occupied by the docked "
    "pose is therefore a structurally well-defined and rigid surface on the 50 ns "
    "timescale, not a transient feature of a static receptor."
    "</p>\n\n<p>\n"
    "BPA remained in contact with the protein (any heavy-atom pair < 3.5 \u00c5) for "
    "75.3 % of the trajectory, with a minimum BPA-protein distance of 2.14 \u00b1 0.30 "
    "\u00c5 over those frames. The trajectory resolves into two distinct contact "
    "populations. During the first 4.1 ns the ligand occupies the docked H11 site, "
    "contacting Gln444 (96.5 % of those frames), Thr447 (83.6 %), Arg443 (75.7 %), "
    "Thr440 (60.6 %) and Glu448 (42.6 %) \u2014 reproducing the Thr447/Glu448 "
    "hydrogen-bond pair predicted by docking. After approximately 4 ns it leaves this "
    "site and does not return to it. It then associates with a second region lined by "
    "Met252, Met256, Leu255, Val277, Glu259, Arg280 and Asn253, which accounts for "
    "66.6 % of the run; there the persistent interaction is a hydrogen bond to Glu259 "
    "(44.2 % of frames), followed by Arg280 (19.3 %) and Asn253 (17.6 %). For 24.7 % of "
    "the trajectory the ligand is fully detached from the protein, chiefly between 4 and "
    "14 ns (Figure 5D; Supplementary Figure S4)."
    "</p>\n\n<p>\n"
    "Three conclusions follow. First, the receptor is dynamically well behaved and the "
    "pocket is rigid, so the docking pose is not an artefact of a frozen receptor. "
    "Second, the H11 pose is a genuine locally favourable binding mode \u2014 it is "
    "reproduced with the predicted hydrogen bonds and persists for several nanoseconds "
    "\u2014 but it is not the dominant state on this surface, since the H3/\u03a9-loop "
    "region retains the ligand for most of the remainder of the trajectory. Third, "
    "repeated complete dissociation implies low affinity, consistent with the docking "
    "score, with the absence of any structure-activity trend among the 28 analogues "
    "(Section 3.9) and with the micromolar cellular potencies reported for BPA at PPARG. "
    "We therefore describe BPA as a weak, multi-site peripheral ligand of PPARG rather "
    "than as a stable occupant of a single sub-pocket."
    "</p>\n\n<p>\n"
    "Two limitations apply. No binding free energy is derived from this trajectory: a "
    "single 50 ns run in which the ligand exchanges between two sites and fully "
    "dissociates cannot support a converged end-state free-energy estimate, so only "
    "geometric and occupancy quantities are reported. The 100 ns multi-replica "
    "MD/MM-GBSA study of experimental PPARG\u2013bisphenol complexes {useini}, which "
    "reports total binding free energies of about \u221220 to \u221231 kcal/mol, "
    "therefore remains the appropriate thermodynamic reference for bisphenol binding to "
    "PPARG. A separate 3.077 ns control simulation of the apo receptor, run under an "
    "earlier protocol, is reported in Supplementary Figure S4 and is not directly "
    "comparable with the data above."
)

ABS_OLD = ("; a brief MD simulation (apo 3.077 ns; complex 100 ps, qualitative only) "
           "was consistent with H11 sub-pocket rigidity.")
ABS_NEW = ("; a 50 ns simulation of the complex showed that the H11 sub-pocket is rigid "
           "but that BPA exchanges between the H11 site and a second site on the "
           "H3/\u03a9-loop face.")

FIG5_NEW = (
    "<strong>Figure 5. Molecular Dynamics of the BPA-PPARG Complex.</strong> (A) Protein "
    "backbone RMSD over the 50 ns NPT production run; the bold line is the running "
    "average (window = 10 % of the trajectory). (B) Per-residue C\u03b1 RMSF with the "
    "ligand-binding helices H3, H5, H11 and H12 and the \u03a9-loop highlighted; the "
    "domain is uniformly rigid (mean 1.08 \u00c5) and H11 (434\u2013448) remains at "
    "0.86 \u00c5. (C) Radius of gyration over the run (19.28 \u00b1 0.15 \u00c5). "
    "(D) Minimum BPA-protein heavy-atom distance; the background marks the ligand state "
    "\u2014 orange, the docked H11 pose (0\u20134.1 ns); blue, the second site on the "
    "H3/\u03a9-loop face; unshaded, no contact. Per-residue contact occupancies, "
    "hydrogen-bond occupancies and the apo control simulation are given in Supplementary "
    "Table S7 and Supplementary Figure S4."
)

HL_OLD = "- Molecular dynamics was consistent with PPARG H11 sub-pocket rigidity"
HL_NEW = "- 50 ns MD: rigid H11 pocket, but BPA migrates to a second H3 site"


def replace_once(h, old, new, label):
    n = h.count(old)
    if n != 1:
        raise SystemExit("  !! %-46s expected 1, found %d" % (label, n))
    print("   ok  %-44s" % label)
    return h.replace(old, new)


def rewrite(path, cit):
    h = open(path, encoding="utf-8").read()
    print("--", os.path.relpath(path, BASE))
    n0 = len(h)

    # ---- 1. §2.4 methods block
    i = h.index("All-atom molecular dynamics simulations were run with")
    j = h.index("no simulated or placeholder data were used.", i)
    j = h.index("</p>", j) + 4
    print("   replacing §2.4 block (%d chars)" % (j - i))
    h = h[:i] + "<p class=\"no-indent\">\n" + M24.format(**cit) + "\n</p>\n\n<p>\n" \
        + M24B + "\n</p>" + h[j:]

    # ---- 2. §3.7
    h = replace_once(h, "(residues 438\u2013458)", "(residues 434\u2013448)",
                     "§3.7 H11 range 438-458 -> 434-448")
    h = replace_once(
        h,
        "Which peripheral site is populated in cells remains to be established experimentally.",
        S37_ADD.format(**cit),
        "§3.7 reconciliation paragraph")

    # ---- 3. §3.8 whole section
    a = h.index("<h3>3.8 Molecular Dynamics Simulation")
    b = h.index("<h3>3.9 Virtual Screening")
    print("   replacing §3.8 (%d chars)" % (b - a))
    h = h[:a] + ("<h3>3.8 Molecular Dynamics of the BPA-PPARG Complex</h3>\n"
                 "<p class=\"no-indent\">\n" + S38.format(**cit) + "\n</p>\n\n") + h[b:]

    # ---- 4. abstract clause
    h = replace_once(h, ABS_OLD, ABS_NEW, "abstract MD clause")

    # ---- 5. Figure 5 legend
    a = h.index("<strong>Figure 5. Molecular Dynamics Simulation")
    b = h.index("</p>", a)
    print("   replacing Figure 5 legend (%d chars)" % (b - a))
    h = h[:a] + FIG5_NEW + h[b:]

    open(path, "w", encoding="utf-8", newline="").write(h)
    print("   length %d -> %d" % (n0, len(h)))


def drop_ff19sb_and_renumber(path, numbered):
    h = open(path, encoding="utf-8").read()
    if numbered:
        pat = re.compile(r"<li>\[23\] C\. Tian.*?</li>\s*", re.S)
    else:
        pat = re.compile(r"<li>Tian C.*?</li>\s*", re.S)
    m = pat.search(h)
    assert m, "Tian/ff19SB reference entry not found"
    print("   removed ff19SB reference entry (%d chars)" % len(m.group(0)))
    h = h[:m.start()] + h[m.end():]
    open(path, "w", encoding="utf-8", newline="").write(h)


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
    print("   references renumbered to 1..%d" % len(new_items))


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
    print("   references re-sorted (%d entries)" % len(items))


def main():
    print("=" * 74)
    print("1. CBI manuscript")
    print("=" * 74)
    rewrite(CBI, CIT["num"])
    drop_ff19sb_and_renumber(CBI, True)
    renumber_cbi()
    print()
    print("=" * 74)
    print("2. TAP manuscript")
    print("=" * 74)
    rewrite(TAP, CIT["ay"])
    drop_ff19sb_and_renumber(TAP, False)
    realpha_tap()
    print()
    print("=" * 74)
    print("3. Highlights")
    print("=" * 74)
    s = open(HL, encoding="utf-8").read()
    assert s.count(HL_OLD) == 1
    s = s.replace(HL_OLD, HL_NEW)
    open(HL, "w", encoding="utf-8", newline="\n").write(s)
    for line in s.splitlines():
        if line.startswith("- "):
            print("   [%3d] %s" % (len(line[2:]), line[2:]))


if __name__ == "__main__":
    main()
