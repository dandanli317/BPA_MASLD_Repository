#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""61_rewrite_discussion_md.py

The §3.8 rewrite left three passages in the Discussion still describing the previous
MD setup (3.077 ns apo + 100 ps NVT complex, "not a primary result"). They are rewritten
for the 50 ns run.
"""
import os
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                    "..", "..", ".."))
CBI = os.path.join(BASE, "CBI_submission", "manuscript", "CBI_manuscript.html")
TAP = os.path.join(BASE, "TAP_submission", "manuscript", "TAP_manuscript_trimmed.html")

# (old, new) with the CBI citation form; the TAP form substitutes (Useini et al., 2024)
EDITS = [
(
 "The MD simulation data are included for methodological completeness but should not be "
 "considered a primary result of this study (see Section 2.4 for limitations). The apo "
 "PPARG simulation (3.077 ns NPT) showed that the H11 helix core (residues 434\u2013448) "
 "remained structurally rigid (mean RMSF 0.79 \u00c5). Independent 100 ns multi-replica "
 "MD/MM-GBSA calculations on experimental PPARG\u2013bisphenol complexes gave total "
 "binding free energies of about \u221220 to \u221231 kcal/mol, depending on the binding "
 "mode {U}; Those values rest on a far longer trajectory, several replicas and a "
 "different free-energy method; no free-energy calculation is attempted on the "
 "trajectories reported here, and no binding affinity is claimed.",
 "The molecular dynamics data are included for methodological completeness and should be "
 "read together with Section 3.8. Over the 50 ns production run the receptor was stable "
 "and the H11 helix core (residues 434\u2013448) remained structurally rigid (mean "
 "C\u03b1 RMSF 0.86 \u00c5), so the docked pose is not an artefact of a frozen receptor. "
 "The same trajectory shows, however, that BPA does not remain in that pose: it occupies "
 "the H11 site for the first 4.1 ns, then migrates to a second site on the H3/\u03a9-loop "
 "face and is fully dissociated for a quarter of the run (Section 3.8). The H11 "
 "sub-pocket should therefore be read as a favourable but not exclusive binding mode. "
 "Independent 100 ns multi-replica MD/MM-GBSA calculations on experimental "
 "PPARG\u2013bisphenol complexes gave total binding free energies of about \u221220 to "
 "\u221231 kcal/mol, depending on the binding mode {U}; those values rest on a far longer "
 "trajectory, several replicas and a different free-energy method, and no free-energy "
 "calculation is attempted on the trajectories reported here."
),
(
 "Fourth, the MD simulation data are limited by the short (100 ps NVT) complex trajectory "
 "and ensemble mismatch (NPT vs. NVT) as detailed in Section 2.4; the MD data are not a "
 "primary result of this study and should be regarded as a qualitative, supplementary "
 "characterization of the docked pose. The 100 ns MD/MM-GBSA study of experimental "
 "PPARG\u2013bisphenol complexes {U}, which reports total binding free energies of about "
 "\u221220 to \u221231 kcal/mol, is the appropriate structural reference for bisphenol "
 "binding to PPARG; the trajectories reported here are far shorter and are used only for "
 "structural characterisation.",
 "Fourth, the 50 ns simulation follows a single trajectory of a weak ligand and provides "
 "no free-energy estimate: a trajectory in which BPA exchanges between two sites and is "
 "fully dissociated for a quarter of its length cannot support a converged end-state "
 "calculation, so only geometric and occupancy quantities are reported. The 100 ns "
 "MD/MM-GBSA study of experimental PPARG\u2013bisphenol complexes {U}, which reports total "
 "binding free energies of about \u221220 to \u221231 kcal/mol, therefore remains the "
 "appropriate thermodynamic reference for bisphenol binding to PPARG."
),
(
 "The MD simulation data are included for methodological transparency but do not "
 "constitute a primary line of evidence and should be considered supplementary "
 "characterization. Future studies with longer MD simulations on GPU-accelerated "
 "hardware, in vitro PPARG reporter gene assays, PPARG ChIP-seq, and BPA dose-response "
 "experiments in hepatocyte models would be valuable for further validating and refining "
 "the dual-pathway hypothesis.",
 "The MD data do not constitute a primary line of evidence, but they do provide the only "
 "direct test of the docked pose, and they show a rigid pocket together with a ligand "
 "that leaves the predicted site. Future studies combining multi-replica free-energy "
 "calculations on GPU-accelerated hardware with in vitro PPARG reporter gene assays, "
 "PPARG ChIP-seq and BPA dose-response experiments in hepatocyte models would be valuable "
 "for further validating and refining the dual-pathway hypothesis."
),
]

CIT = {"CBI": "[32]", "TAP": "(Useini et al., 2024)"}

for path, tag in ((CBI, "CBI"), (TAP, "TAP")):
    h = open(path, encoding="utf-8").read()
    print("--", os.path.relpath(path, BASE))
    for old, new in EDITS:
        o = old.format(U=CIT[tag])
        nw = new.format(U=CIT[tag])
        c = h.count(o)
        print("   passage occurrences: %d  (%s...)" % (c, old[:52]))
        assert c == 1, (tag, old[:60], c)
        h = h.replace(o, nw)
    open(path, "w", encoding="utf-8", newline="").write(h)
    print("   done")
