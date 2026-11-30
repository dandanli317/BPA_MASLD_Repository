#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""40_rewrite_md_methods_to_gromacs.py

Rewrite the MD description so that it matches the simulations that were actually
run and delivered.  Evidence for every change:

  results/md_simulation/run/md_50ns.log      GROMACS 2021.4-Ubuntu-2021.4-2
  results/md_simulation/run/mdout.mdp        integrator=md, Reaction-Field, V-rescale,
                                             Parrinello-Rahman, nstxout-compressed=5000
  results/md_simulation/run/nvt.log / npt.log  PME, 500000 steps (1 ns) each
  results/md_simulation/run/topol.top        amber99sb-ildn.ff + tip3p.itp
  results/md_simulation/run/solv_ions.gro    rhombic dodecahedron box
  results/md_simulation/mmpbsa/tleap.in      ff19SB + GAFF2 (source leaprc.gaff2)
  results/md_simulation/mmpbsa/BPA.acpype/acpype.log   -a gaff2, antecamber -c bcc
  results/md_simulation/run/md_50ns.log      started Jul 8 02:10:29, last checkpoint
                                             step 1538375 at Jul 9 03:10:30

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
SUPP = [R("CBI_submission", "supplementary", "supplementary_materials.html"),
        R("TAP_submission", "supplementary", "supplementary_materials.html")]

# ---------------------------------------------------------------------------
# per-flavour citation strings
# ---------------------------------------------------------------------------
NUM = dict(gromacs="[19]", pme="[20]", ff99="[21]", tip3p="[22]",
           ff19="[99]", gaff="[23]", acpype="[24]")
AY = dict(gromacs="(Abraham et al., 2015)", pme="(Essmann et al., 1995)",
          ff99="(Lindorff-Larsen et al., 2010)", tip3p="(Jorgensen et al., 1983)",
          ff19="(Tian et al., 2020)", gaff="(Wang et al., 2004)",
          acpype="(Sousa da Silva and Vranken, 2012)")

PARA1 = (
    "All-atom molecular dynamics simulations were run with GROMACS 2021.4 {gromacs}. "
    "Long-range electrostatics were treated with the Particle Mesh Ewald (PME) method "
    "{pme} with a 1.2 nm real-space cut-off during equilibration, and with a "
    "Reaction-Field cut-off (r_coulomb = r_vdw = 1.2 nm, with long-range dispersion "
    "corrections applied to energy and pressure) during production; the switch to a "
    "cut-off scheme was a deliberate trade-off for CPU-only hardware and is recorded "
    "as a limitation below. The apo PPARG system was built from the PPARG "
    "ligand-binding domain (PDB: 2PRG, chain A, residues 207\u2013477) and described "
    "with the AMBER99SB-ILDN force field {ff99} and the TIP3P water model {tip3p}. "
    "The BPA\u2013PPARG complex was prepared separately in tleap, with the receptor "
    "described by ff19SB {ff19} and BPA by the GAFF2 parameter set (an extension of "
    "the general Amber force field {gaff}) carrying AM1-BCC charges generated with "
    "ACPYPE {acpype}; the resulting topology was converted to GROMACS format. Each "
    "system was placed in a rhombic dodecahedron box with 1.0 nm padding and "
    "neutralized with Na\u207a/Cl\u207b ions to a nominal 0.15 M ionic strength."
)

PARA2 = (
    "Two simulation systems were prepared: (i) <strong>apo PPARG</strong> \u2014 the "
    "PPARG LBD without ligand, and (ii) <strong>BPA-PPARG complex</strong> \u2014 the "
    "ligand-bound system. The protocol comprised: (i) energy minimization (steepest "
    "descent); (ii) 1 ns NVT equilibration at 300 K under position restraints on the "
    "protein, using the V-rescale thermostat (time constant 1.0 ps); (iii) 1 ns NPT "
    "equilibration at 300 K and 1 bar with the restraints retained, using the "
    "Parrinello\u2013Rahman barostat (time constant 5.0 ps); and (iv) unrestrained NPT "
    "production at 300 K and 1 bar with the leapfrog integrator, a 2 fs timestep, "
    "LINCS constraints on bonds to hydrogen, and frames written every 10 ps. The "
    "production run was configured for 50 ns but, owing to CPU-only hardware "
    "constraints, 3.077 ns (308 frames) was completed for the apo system; the "
    "equilibration and production input files are provided in the supplementary "
    "materials (nvt.mdp, npt.mdp, md_50ns.mdp)."
)

# ---------------------------------------------------------------------------
# reference entries
# ---------------------------------------------------------------------------
REF_CBI = {
    "19": ("M.J. Abraham, T. Murtola, R. Schulz, S. P\u00e1ll, J.C. Smith, B. Hess, "
           "E. Lindahl. GROMACS: high performance molecular simulations through "
           "multi-level parallelism from laptops to supercomputers. SoftwareX. "
           "2015;1\u20132:19\u201325. doi:10.1016/j.softx.2015.06.001."),
    "21": ("K. Lindorff-Larsen, S. Piana, K. Palmo, P. Maragakis, J.L. Klepeis, "
           "R.O. Dror, D.E. Shaw. Improved side-chain torsion potentials for the "
           "Amber ff99SB protein force field. Proteins. 2010;78(8):1950\u20131958. "
           "doi:10.1002/prot.22711."),
    "99": ("C. Tian, K. Kasavajhala, K.A.A. Belfon, L. Raguette, H. Huang, "
           "A.N. Migues, J. Bickel, Y. Wang, J. Pincay, Q. Wu, C. Simmerling. "
           "ff19SB: amino-acid-specific protein backbone parameters trained against "
           "quantum mechanics energy surfaces in solution. J Chem Theory Comput. "
           "2020;16(1):528\u2013552. doi:10.1021/acs.jctc.9b00591."),
}
REF_TAP = {
    "19": ("Abraham MJ, Murtola T, Schulz R, P\u00e1ll S, Smith JC, Hess B, Lindahl E. "
           "GROMACS: high performance molecular simulations through multi-level "
           "parallelism from laptops to supercomputers. SoftwareX. "
           "2015;1\u20132:19\u201325. doi:10.1016/j.softx.2015.06.001."),
    "21": ("Lindorff-Larsen K, Piana S, Palmo K, Maragakis P, Klepeis JL, Dror RO, "
           "Shaw DE. Improved side-chain torsion potentials for the Amber ff99SB "
           "protein force field. Proteins. 2010;78(8):1950\u20131958. "
           "doi:10.1002/prot.22711."),
    "99": ("Tian C, Kasavajhala K, Belfon KAA, Raguette L, Huang H, Migues AN, "
           "Bickel J, Wang Y, Pincay J, Wu Q, Simmerling C. ff19SB: "
           "amino-acid-specific protein backbone parameters trained against quantum "
           "mechanics energy surfaces in solution. J Chem Theory Comput. "
           "2020;16(1):528\u2013552. doi:10.1021/acs.jctc.9b00591."),
}


def replace_once(h, old, new, label):
    n = h.count(old)
    if n != 1:
        raise SystemExit("  !! %-42s expected 1 occurrence, found %d" % (label, n))
    print("   ok  %-44s" % label)
    return h.replace(old, new)


def rewrite_body(p, cit):
    h = open(p, encoding="utf-8").read()
    print("--", os.path.relpath(p, BASE))

    # paragraph 1
    start = h.index("All-atom molecular dynamics simulations were configured")
    end = h.index("neutralized with Na\u207a/Cl\u207b ions to 0.15 M ionic strength.")
    end += len("neutralized with Na\u207a/Cl\u207b ions to 0.15 M ionic strength.")
    h = h[:start] + PARA1.format(**cit) + h[end:]
    print("   ok  paragraph 1 (engine / electrostatics / force fields / box) replaced")

    # paragraph 2
    start = h.index("Two simulation systems were prepared:")
    end = h.index("(run_md.py).", start)
    end += len("(run_md.py).")
    h = h[:start] + PARA2 + h[end:]
    print("   ok  paragraph 2 (protocol / durations / production) replaced")

    # caveats
    h = replace_once(h,
                     "only for the apo system (3.07 ns, NPT ensemble)",
                     "only for the apo system (3.077 ns, NPT ensemble)",
                     "caveat: 3.07 -> 3.077 ns")
    h = replace_once(h,
                     "which restricted the maximum feasible simulation time to approximately 3 ns",
                     "which restricted the simulation time that could be completed within "
                     "the project timeline to approximately 3 ns",
                     "caveat: wording of the compute limit")
    h = replace_once(h,
                     "the apo NPT production run (3.07 ns) required approximately 14 days of wall-clock time;",
                     "the production segment itself (3.077 ns) required approximately 25 h "
                     "of wall-clock time, and the complete apo workflow \u2014 minimization, "
                     "NVT and NPT equilibration including repeated equilibration restarts, "
                     "and production \u2014 spanned approximately one month;",
                     "caveat: wall-clock time corrected")
    h = replace_once(h,
                     "This introduces two material limitations: (a)",
                     "This introduces three material limitations: (a)",
                     "caveat: two -> three limitations")
    h = replace_once(h,
                     "reflect initial relaxation rather than converged equilibrium sampling.",
                     "reflect initial relaxation rather than converged equilibrium "
                     "sampling; and (c) long-range electrostatics were treated with PME "
                     "during equilibration but with a Reaction-Field cut-off during "
                     "production, so the production ensemble corresponds to a cut-off "
                     "force field rather than to the PME model used to equilibrate it.",
                     "caveat: added electrostatic-scheme limitation")

    # results mention
    h = replace_once(h,
                     "(3.07 ns, NPT ensemble, OpenMM/Amber14SB)",
                     "(3.077 ns, NPT ensemble, GROMACS/AMBER99SB-ILDN)",
                     "results: engine label")

    # data availability
    h = replace_once(h,
                     "the OpenMM production script (run_md.py, configured for 5.0 ns; 3.07 ns completed)",
                     "the GROMACS equilibration and production input files "
                     "(nvt.mdp, npt.mdp, md_50ns.mdp)",
                     "data availability: shipped input files")

    # leftover bare "3.07 ns"
    n = h.count("3.07 ns")
    h = h.replace("3.07 ns", "3.077 ns")
    print("   ok  remaining '3.07 ns' -> '3.077 ns' (%d)" % n)

    for bad in ["OpenMM", "Amber14SB", "run_md.py", "cubic box",
                "Monte Carlo barostat", "every 50 ps", "Generalized Amber Force Field (GAFF) [" ]:
        if bad in h:
            print("   !!  still contains %r" % bad)
    open(p, "w", encoding="utf-8", newline="").write(h)
    return h


def rewrite_refs(p, table):
    h = open(p, encoding="utf-8").read()
    head, sep, tail = re.split(r"(<h2[^>]*>References</h2>)", h, maxsplit=1)
    items = re.findall(r"<li[^>]*>.*?</li>", tail, re.S)
    print("   reference entries before:", len(items))

    out = []
    for it in items:
        m = re.search(r"\[(\d+)\]", it)
        key = m.group(1) if m else None
        if key in table:
            pre = it[:it.index("<li")] if "<li" in it else ""
            new = "<li>" + ("[%s] " % key if key else "") + table[key] + "</li>"
            print("   ok  reference [%s] replaced" % key)
            out.append(new)
        else:
            out.append(it)

    if not any("[99]" in x for x in out):
        out.append("<li>[99] " + table["99"] + "</li>")
        print("   ok  reference [99] appended (ff19SB)")

    first = tail.index(items[0])
    last = tail.index(items[-1]) + len(items[-1])
    newtail = tail[:first] + "\n".join(out) + tail[last:]
    open(p, "w", encoding="utf-8", newline="").write(head + sep + newtail)


def renumber_cbi():
    p = CBI
    h = open(p, encoding="utf-8").read()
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
    print("   citation order (old numbers):", order)
    print("   reference count:", len(order))

    head = re.sub(r"@@G:([0-9,]+)@@",
                  lambda m: "[%s]" % ", ".join(str(n) for n in
                                               sorted(mapping[int(x)] for x in m.group(1).split(","))),
                  head)

    items = re.findall(r"<li[^>]*>.*?</li>", tail, re.S)
    byold = {}
    for it in items:
        byold[int(re.search(r"\[(\d+)\]", it).group(1))] = it
    assert len(byold) == len(order), (len(byold), len(order))
    new_items = []
    for old in sorted(byold, key=lambda o: mapping[o]):
        new_items.append(re.sub(r"\[(\d+)\]", "[%d]" % mapping[old], byold[old], count=1))

    first = tail.index(items[0])
    last = tail.index(items[-1]) + len(items[-1])
    newtail = tail[:first] + "\n".join(new_items) + "\n" + tail[last:]
    open(p, "w", encoding="utf-8", newline="").write(head + sep + newtail)
    print("   renumbered to 1..%d" % len(new_items))


def realpha_tap():
    import unicodedata
    p = TAP
    h = open(p, encoding="utf-8").read()
    head, sep, tail = re.split(r"(<h2[^>]*>References</h2>)", h, maxsplit=1)
    items = re.findall(r"<li[^>]*>.*?</li>", tail, re.S)
    print("   reference entries:", len(items))

    def key(it):
        t = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", it)).strip()
        t = re.sub(r"^\[\d+\]\s*", "", t)
        return unicodedata.normalize("NFKD", t.split(",")[0]).encode(
            "ascii", "ignore").decode().lower()

    ordered = sorted(items, key=key)
    first = tail.index(items[0])
    last = tail.index(items[-1]) + len(items[-1])
    newtail = tail[:first] + "\n".join(ordered) + tail[last:]
    open(p, "w", encoding="utf-8", newline="").write(head + sep + newtail)
    print("   re-sorted alphabetically:", key(ordered[0]), "->", key(ordered[-1]))


def update_supplementary():
    for p in SUPP:
        h = open(p, encoding="utf-8").read()
        print("--", os.path.relpath(p, BASE))
        h = replace_once(
            h,
            "OpenMM 8.x, Amber14SB (protein) + GAFF (BPA), TIP3P water, 0.15 M NaCl, 300 K, 1 bar. Production: 3.07 ns (apo) NPT; Complex: 100 ps NVT.",
            "GROMACS 2021.4; apo system AMBER99SB-ILDN (protein) + TIP3P water; complex ff19SB (receptor) + GAFF2 (BPA), AM1-BCC charges via ACPYPE. "
            "0.15 M NaCl, 300 K, 1 bar. Production: 3.077 ns (apo) NPT (Reaction-Field, V-rescale, Parrinello-Rahman); complex: 100 ps NVT.",
            "Table S7 note")
        h = replace_once(h,
                         "Apo PPARG (3.07 ns NPT)",
                         "Apo PPARG (3.077 ns NPT)",
                         "Table S7A column header")
        h = replace_once(
            h,
            "OpenMM 8.x (Amber14SB/GAFF), 3.07 ns apo NPT + 100 ps complex NVT",
            "GROMACS 2021.4 (AMBER99SB-ILDN; ff19SB/GAFF2), 3.077 ns apo NPT + 100 ps complex NVT",
            "Figure S1 caption")
        n = h.count("3.07 ns")
        h = h.replace("3.07 ns", "3.077 ns")
        if n:
            print("   ok  remaining '3.07 ns' -> '3.077 ns' (%d)" % n)
        for bad in ["OpenMM", "Amber14SB"]:
            if bad in h:
                print("   !!  still contains %r" % bad)
        open(p, "w", encoding="utf-8", newline="").write(h)


def main():
    print("=" * 74)
    print("1. CBI manuscript body")
    print("=" * 74)
    rewrite_body(CBI, NUM)
    print()
    print("=" * 74)
    print("2. CBI references")
    print("=" * 74)
    rewrite_refs(CBI, REF_CBI)
    renumber_cbi()
    print()
    print("=" * 74)
    print("3. TAP manuscript body")
    print("=" * 74)
    rewrite_body(TAP, AY)
    print()
    print("=" * 74)
    print("4. TAP references")
    print("=" * 74)
    rewrite_refs(TAP, REF_TAP)
    realpha_tap()
    print()
    print("=" * 74)
    print("5. Supplementary materials")
    print("=" * 74)
    update_supplementary()


if __name__ == "__main__":
    main()
