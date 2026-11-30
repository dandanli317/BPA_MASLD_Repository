#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""65_add_weak_binding_argument.py

Adds one Discussion paragraph explaining why transient, low-affinity, multi-site binding
does not exclude a functional effect on PPARG, and tying it to the second binding site
seen in the 50 ns trajectory.

Every factual claim is anchored to a reference already in the list:
  * Bruning et al. 2007 - partial agonists activate PPARG through a
    helix-12-independent mechanism from peripheral sub-pockets
  * Choi et al. 2010  - Cdk5 phosphorylates PPARG at Ser245 in the Omega-loop and
    anti-diabetic ligands inhibit it
  * Pascual et al. 2005 - PPARG activity is additionally regulated by SUMOylation
The paragraph deliberately does NOT claim activation, and ends with a falsifiable test.
"""
import os
import re
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                    "..", "..", ".."))

TEXT = (
    "<strong>Why transient, low-affinity binding does not exclude a functional "
    "effect.</strong> Three observations make the behaviour seen in the 50 ns trajectory "
    "compatible with a biological effect on PPARG. First, affinity and efficacy are "
    "separable for this receptor: partial agonists activate PPARG through a "
    "helix-12-independent mechanism and can do so from peripheral sub-pockets rather than "
    "from the central cavity @@B3031@@, so stable orthosteric occupancy is not a "
    "prerequisite for transcriptional modulation. Second, the second site identified here "
    "lies on the \u03a9-loop/H3 face. That face contains Ser245, the residue whose "
    "Cdk5-dependent phosphorylation is inhibited by anti-diabetic PPARG ligands and is "
    "thought to underlie the separation of insulin sensitization from classical agonism "
    "@@B31@@; PPARG activity is in addition regulated post-translationally by SUMOylation "
    "@@B29@@, so the transcriptional output of the receptor can be modulated without full "
    "agonism. A ligand that repeatedly engages this face is therefore positioned to "
    "perturb co-factor recruitment or post-translational regulation \u2014 a more "
    "plausible route to a functional effect than a requirement for stable occupancy of "
    "the central cavity. Third, BPA is in contact with the protein for three quarters of "
    "the trajectory; for a ligand with a micromolar dissociation constant, a substantial "
    "fraction of receptor sites is expected to be occupied at the concentrations used in "
    "cell-based studies, even though no single pose dominates. None of this demonstrates "
    "activation, and we do not claim that it does. It does, however, generate a "
    "falsifiable prediction that the present data cannot test: if BPA acts through this "
    "surface, it should alter Cdk5-dependent phosphorylation of Ser245 and/or the "
    "co-activator recruitment profile of PPARG, both of which are measurable by "
    "reporter-gene assays combined with phospho-Ser245 immunoblotting."
)

CIT = {
    "CBI": {"@@B3031@@": "[30, 31]", "@@B31@@": "[31]", "@@B29@@": "[29]"},
    "TAP": {"@@B3031@@": "(Bruning et al., 2007; Choi et al., 2010)",
            "@@B31@@": "(Choi et al., 2010)", "@@B29@@": "(Pascual et al., 2005)"},
}

FILES = {"CBI": os.path.join(BASE, "CBI_submission", "manuscript", "CBI_manuscript.html"),
         "TAP": os.path.join(BASE, "TAP_submission", "manuscript", "TAP_manuscript_trimmed.html")}

ANCHOR = "it is a hypothesis offered for future investigation."

for tag, path in FILES.items():
    h = open(path, encoding="utf-8").read()
    print("--", os.path.relpath(path, BASE))
    if "Why transient, low-affinity binding does not exclude" in h:
        print("   already present")
        continue
    i = h.index(ANCHOR)
    j = h.index("</p>", i) + len("</p>")
    body_text = TEXT
    for k, v in CIT[tag].items():
        body_text = body_text.replace(k, v)
    para = "\n\n<p>\n" + body_text + "\n</p>"
    h = h[:j] + para + h[j:]
    open(path, "w", encoding="utf-8", newline="").write(h)
    print("   paragraph inserted (%d chars)" % len(para))

    body = re.split(r"<h2[^>]*>References</h2>", h)[0]
    order = []
    for m in re.finditer(r"\[([0-9, ]+)\]", body):
        for n in m.group(1).split(","):
            n = int(n.strip())
            if n not in order:
                order.append(n)
    print("   first-citation order:", order)
    if tag == "CBI":
        print("   ascending 1..34     :", order == list(range(1, 35)))
