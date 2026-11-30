#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""106_apply_aclass_corrections.py -- fix the internal inconsistencies (A-class).

Every edit below corrects a statement that the manuscript contradicts by itself or
by its own deposited data.  No new analysis and no new claim is introduced.

  A1  Introduction: a single cohort study was cited as "meta-analyses".
  A2  2.1.2: the hypergeometric tail was reported backwards (p ~ 1.0 and
      "less than expected"), and "~54 exceeds the 92-gene set" is arithmetically
      false.  Observed 81 vs expectation 53.6 gives upper-tail p = 4.3e-10.
  A3  3.1 and 4: the same reversed statement, twice more.
  A4  Exact-p floor: 0.0286 is the 4-versus-4 value; for 4 versus 74 it is
      2/C(78,4) = 1.4e-6.  Five places in the manuscript, two in the supplement.
  A5  3.3 control analysis: three small counts (shared top-10 terms, PPAR rank,
      TNF rank).
  A6  3.5: the obsolete "only a 100 ps NVT trajectory was available" passage,
      the apo/complex RMSF mix-up, and AMPK called the most enriched pathway.
  A7  2.4: the apo control is declared unable to support any conclusion but is
      then used in 3.5; the wording is narrowed instead.
  A8  3.6: H11 given as residues 438-458 while the rest of the paper uses 434-448.
  A9  3.7: "9 polar and 7 hydrophobic" leaves 2 of 18 residues unaccounted for.
  A10 3.8: contact criterion (3.5 A) disagrees with Table S7A and the deposited
      site definition (4 A); "8.6 % of the run" is a frame fraction; the maximal
      RMSF residue is 243, not the N-terminus.
  A11 3.10: nine significant genes but eight named (TP53 missing); "well-balanced"
      contradicts the stated group sizes (1:20.6 versus 1:18.5).
  A12 Abstract: "exchanges between" contradicts 3.8 ("does not return"), and the
      inflammatory-module sentence hides the significant IL6 decrease.
  A13 Abstract word count is restated from the text.
"""

import io
import os
import re
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

BASE = r"D:\DSH Desktop\BPA与MASLD"
MSS = [os.path.join(BASE, "CBI_submission", "manuscript", "CBI_manuscript.html"),
       os.path.join(BASE, "TAP_submission", "manuscript", "TAP_manuscript_trimmed.html")]
SUPPS = [os.path.join(BASE, "CBI_submission", "supplementary", "supplementary_materials.html"),
         os.path.join(BASE, "TAP_submission", "supplementary", "supplementary_materials.html")]

EDITS = [
    # ---------------- A1 -------------------------------------------------------
    ("Epidemiological studies have consistently demonstrated positive associations "
     "between urinary BPA concentrations and the risk of MASLD, with meta-analyses "
     "reporting pooled odds ratios of 1.3\u20131.5 for the highest versus lowest BPA "
     "exposure categories [5].",
     "Epidemiological studies have consistently reported positive associations "
     "between urinary BPA concentrations and the risk of MASLD; in the largest US "
     "biomonitoring-based analysis, higher urinary BPA was associated with prevalent "
     "NAFLD after adjustment for covariates [5]."),

    # ---------------- A2 -------------------------------------------------------
    ("The hypergeometric test yielded p \u2248 1.0, indicating that the observed overlap "
     "is not statistically significant and is substantially less than expected by "
     "random chance. This result primarily reflects the massive size of the "
     "BPA-associated gene set (11,663 genes, representing approximately 58% of the "
     "human protein-coding genome) \u2014 the expected overlap under random chance is "
     "approximately 54 genes, which exceeds the 92-gene MASLD set.",
     "The observed overlap (81 genes) is larger than the null expectation of about 54 "
     "genes, with an upper-tail p of 4.3 \u00d7 10\u207b\u00b9\u2070. We report that value for "
     "completeness but do not treat it as evidence for a specific BPA\u2013MASLD "
     "association: the BPA-associated set alone contains 11,663 genes, approximately "
     "58 % of the human protein-coding genome, so almost any disease gene set of this "
     "size overlaps it heavily. The size of the overlap is therefore a property of the "
     "two reference sets rather than a measure of BPA biology."),
    ("Despite the non-significant overlap, CTD was retained as the primary data source",
     "Because that test is uninformative in this setting, CTD was retained as the "
     "primary data source"),

    # ---------------- A3 -------------------------------------------------------
    ("Hypergeometric testing confirmed that this overlap is not statistically "
     "significant (p \u2248 1.0; the 81-gene overlap is substantially less than the ~54 "
     "expected by random chance given the large BPA-associated gene set of 11,663 "
     "genes).",
     "Hypergeometric testing gives an upper-tail p of 4.3 \u00d7 10\u207b\u00b9\u2070 for the "
     "81-gene overlap against an expectation of about 54 genes; because the "
     "BPA-associated set covers 11,663 genes, about 58 % of the protein-coding genome, "
     "that value reflects the size of the reference sets rather than the specificity of "
     "the BPA\u2013MASLD relationship, and the overlap is not treated here as a validated "
     "enrichment."),
    ("As demonstrated by the hypergeometric test (p \u2248 1.0), the BPA and MASLD gene "
     "sets in CTD are dominated by broadly expressed genes,",
     "As the hypergeometric test illustrates (upper-tail p of 4.3 \u00d7 10\u207b\u00b9\u2070 "
     "against a 54-gene expectation, a value driven by the 11,663-gene BPA set), the "
     "BPA and MASLD gene sets in CTD are dominated by broadly expressed genes,"),

    # ---------------- A4 -------------------------------------------------------
    ("With only 4 observations in the control group, the minimum achievable two-sided "
     "exact p-value is 0.0286 (the test is underpowered to detect effects at more "
     "stringent thresholds), and the asymptotic normal approximation \u2014 which the "
     "Mann-Whitney U test relies on for large samples \u2014 may be unreliable when one "
     "group is this small.",
     "With only 4 observations in the control group the exact null distribution is "
     "coarse (the smallest attainable two-sided p-value is 2/C(78,4) \u2248 1.4 \u00d7 "
     "10\u207b\u2076, which is not in itself the limiting factor), but the test is "
     "underpowered to detect modest effects, and the asymptotic normal approximation, "
     "which the Mann-Whitney U test relies on for large samples, may be unreliable when "
     "one group is this small."),
    ("which constrains the statistical power of the Mann-Whitney U test (minimum "
     "achievable two-sided exact p = 0.0286).",
     "which constrains the statistical power of the Mann-Whitney U test (four controls; "
     "the smallest attainable two-sided exact p is \u2248 1.4 \u00d7 10\u207b\u2076, so power "
     "rather than the attainable floor is the limitation)."),
    ("The Mann-Whitney U test with only 4 control observations is underpowered to "
     "detect modest effect sizes, and the minimum achievable two-sided exact p-value of "
     "0.0286 precludes significance testing at more stringent thresholds.",
     "The Mann-Whitney U test with only 4 control observations is underpowered to "
     "detect modest effect sizes; the attainable p-value floor (\u2248 1.4 \u00d7 "
     "10\u207b\u2076) is not the limiting factor, whereas the sampling noise of a "
     "four-sample group is."),
    ("have observed p-values substantially below the 0.0286 threshold; the statistical "
     "power limitation therefore primarily affects",
     "have observed p-values far below any attainable threshold (the exact floor for "
     "four versus 74 samples is \u2248 1.4 \u00d7 10\u207b\u2076); the statistical power "
     "limitation therefore primarily affects"),
    ("(minimum achievable two-sided exact p = 0.0286)",
     "(four controls; the smallest attainable two-sided exact p is \u2248 1.4 \u00d7 "
     "10\u207b\u2076, but power is limited by the group size)"),

    # ---------------- A5 -------------------------------------------------------
    ("only four of the ten top-ranked terms were shared with the 19-gene analysis",
     "only three of the ten top-ranked terms were shared with the 19-gene analysis"),
    ("PPAR signaling (rank 24 vs. 19)", "PPAR signaling (rank 23 vs. 19)"),
    ("TNF signaling (rank 14 vs. 16)", "TNF signaling (rank 13 vs. 16)"),

    # ---------------- A6 -------------------------------------------------------
    ("Preliminary MD simulation of the apo PPARG system (3.077 ns, NPT ensemble, "
     "GROMACS/AMBER99SB-ILDN) showed that the H11 helix core (residues 434\u2013448) "
     "remained structurally rigid (mean RMSF 0.79 \u00c5). For the BPA-PPARG complex, "
     "only a 100 ps NVT trajectory was available (see Section 2.4 for caveats); the BPA "
     "ligand remained in the vicinity of the docked pose during this brief relaxation "
     "period (ligand RMSD: 1.06 \u00b1 0.25 \u00c5; BPA-protein minimum atom distance: "
     "2.20 \u00b1 0.29 \u00c5).",
     "The BPA\u2013PPARG complex was simulated for 50 ns (Section 3.8). The H11 helix core "
     "(residues 434\u2013448) remained structurally rigid (mean C\u03b1 RMSF 0.86 \u00c5), and "
     "BPA began the run in the docked site, where it reproduced the Thr447/Glu448 "
     "hydrogen bonds predicted by docking. It left that site after about 4 ns and "
     "thereafter occupied a second surface region on the H3/\u03a9-loop face, with complete "
     "dissociation for 24.7 % of the run; the docked pose is therefore a locally "
     "favourable but non-exclusive binding mode rather than a stable one. In the apo "
     "control (3.077 ns, NPT ensemble, GROMACS/AMBER99SB-ILDN; Supplementary Figure S5) "
     "the same helix is also rigid (mean RMSF 0.79 \u00c5); that run serves as an apo "
     "reference and is not compared quantitatively with the complex."),
    ("The AMPK signaling cascade (KEGG: p = 1.11 \u00d7 10\u207b\u00b9\u00b9) was identified as "
     "the most significantly enriched pathway among the curated gene set, converging on "
     "SREBF1,",
     "The AMPK signaling cascade (KEGG: p = 1.11 \u00d7 10\u207b\u00b9\u00b9, the third most "
     "significantly enriched pathway in the curated set; Section 3.3) converges on "
     "SREBF1,"),

    # ---------------- A7 -------------------------------------------------------
    ("it is not used to support any conclusion in this work.",
     "it is used only as an apo reference for local structural rigidity and is not "
     "compared quantitatively with the complex run."),

    # ---------------- A8 -------------------------------------------------------
    ("(helices H11: residues 438\u2013458)",
     "(helix H11: residues 434\u2013448, the range used throughout this work)"),

    # ---------------- A9 -------------------------------------------------------
    ("with 9 polar (50%) and 7 hydrophobic residues.",
     "of which 9 are polar (50 %), 7 are hydrophobic, and 2 fall into neither class."),

    # ---------------- A10 ------------------------------------------------------
    ("BPA remained in contact with the protein (any heavy-atom pair &lt; 3.5 \u00c5) for "
     "75.3 % of the trajectory",
     "BPA remained in contact with the protein (minimum BPA\u2013protein heavy-atom "
     "distance \u2264 4 \u00c5, the criterion used in Supplementary Table S7A) for 75.3 % of "
     "the trajectory"),
    ("During the first 4.1 ns (8.6 % of the run)",
     "During the first 4.1 ns (8.6 % of the frames)"),
    ("the highest value (4.14 \u00c5) being at the N-terminus",
     "the highest value (4.14 \u00c5) occurring at residue 243, in the N-terminal segment"),

    # ---------------- A11 ------------------------------------------------------
    ("PPARA was modestly upregulated (Log\u2082FC = +0.26, p = 0.0294). These results "
     "strongly validate",
     "PPARA was modestly upregulated (Log\u2082FC = +0.26, p = 0.0294) and TP53 was "
     "upregulated (Log\u2082FC = +0.50, p = 0.0008). These results strongly validate"),
    ("is a large, well-balanced, histologically characterized cohort, while GSE130970 "
     "(n = 78, 4 controls vs. 74 MASLD; Hoang et al. 2019) is a moderately sized cohort "
     "with extreme group imbalance that limits statistical power.",
     "is the larger and histologically better-characterized cohort, although its "
     "control-to-case ratio (1:20.6) is as imbalanced as that of GSE130970 (n = 78, "
     "4 controls vs. 74 MASLD; Hoang et al. 2019; ratio 1:18.5). GSE135251 nonetheless "
     "provides more controls in absolute terms (10 vs. 4) and about three times the total "
     "sample size, which is why it is weighted more heavily below."),
    ("In contrast, the larger, well-balanced GSE135251 cohort (10 controls vs. 206 MASLD)",
     "In contrast, the larger GSE135251 cohort (10 controls vs. 206 MASLD, ratio 1:20.6)"),

    # ---------------- A12 ------------------------------------------------------
    ("a 50 ns simulation of the complex showed that the H11 sub-pocket is rigid but that "
     "BPA exchanges between the H11 site and a second site on the H3/\u03a9-loop face.",
     "a 50 ns simulation of the complex showed that the H11 sub-pocket is rigid but that "
     "BPA leaves the docked site within about 4 ns and thereafter occupies a second site "
     "on the H3/\u03a9-loop face, with complete dissociation for a quarter of the run."),
    ("but not the inflammatory module, whereas GSE130970",
     "but not the inflammatory module (IL6 was significantly downregulated), whereas "
     "GSE130970"),
]

SUPP_EDITS = [
    ("limits the statistical power of the Mann-Whitney U test; the minimum achievable "
     "two-sided exact p-value is 0.0286.",
     "limits the statistical power of the Mann-Whitney U test; with only four controls "
     "the smallest attainable two-sided exact p is 2/C(78,4) \u2248 1.4 \u00d7 10\u207b\u2076, "
     "so power rather than the attainable floor is the limitation."),
    ("74 cases; minimum achievable two-sided exact p = 0.0286)",
     "74 cases; four controls, smallest attainable two-sided exact p \u2248 1.4 \u00d7 "
     "10\u207b\u2076)"),
]


def apply(path, edits, label):
    s = open(path, encoding="utf-8").read()
    done, missing = 0, []
    for old, new in edits:
        if new in s:
            continue
        n = s.count(old)
        if n != 1:
            missing.append((n, old[:70]))
            continue
        s = s.replace(old, new)
        done += 1
    open(path, "w", encoding="utf-8", newline="").write(s)
    print("%-28s %2d edit(s) applied%s"
          % (label, done, "" if not missing else "  UNMATCHED: %r" % missing[:3]))
    return not missing


ok = True
for p in MSS:
    ok = apply(p, EDITS, os.path.basename(p)) and ok
for p in SUPPS:
    ok = apply(p, SUPP_EDITS, os.path.basename(p)) and ok

# A13: restate the abstract word count from the text
man = open(MSS[0], encoding="utf-8").read()
i = man.find("<h2>Abstract</h2>")
j = man.find("Word count", i)
ab = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", man[i:j])).replace("Abstract", "").strip()
n_words = len(ab.split())
for p in MSS:
    s = open(p, encoding="utf-8").read()
    s = re.sub(r"Word count:\s*\d+", "Word count: %d" % n_words, s, count=1)
    open(p, "w", encoding="utf-8", newline="").write(s)
print("%-28s abstract recounted: %d words" % ("word count", n_words))

print("\nremaining 0.0286 in the manuscript: %d"
      % open(MSS[0], encoding="utf-8").read().count("0.0286"))
print("remaining 0.0286 in the supplement: %d"
      % open(SUPPS[0], encoding="utf-8").read().count("0.0286"))
print("remaining '100 ps NVT trajectory was available': %d"
      % open(MSS[0], encoding="utf-8").read().count("100 ps NVT trajectory was available"))
print("remaining 'p \u2248 1.0': %d" % open(MSS[0], encoding="utf-8").read().count("p \u2248 1.0"))
print("remaining 'well-balanced': %d" % open(MSS[0], encoding="utf-8").read().count("well-balanced"))
print("\n%s" % ("done" if ok else "INCOMPLETE"))
