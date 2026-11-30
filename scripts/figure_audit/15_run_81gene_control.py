#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Run the 81-gene CTD control enrichment that Section 3.3 refers to.

WHY THIS FILE EXISTS
--------------------
The manuscript (Section 3.3, "Control analysis with the 81-gene CTD intersection")
reports that a parallel KEGG enrichment on the full 81-gene CTD intersection gave
"18 vs. 111" significantly enriched pathways compared with the curated 19-gene
set, with the top terms shifting to xenobiotic metabolism
("Metabolism of Xenobiotics by Cytochrome P450, p = 1.5 x 10^-4"),
chemical carcinogenesis and glutathione metabolism.

The 19-gene side of that comparison IS reproducible from the repository
(results/enrichment/kegg_results*.csv, 111 significant pathways, also recorded in
ENRICHMENT_RUN_LOG.md).  The 81-gene side is NOT: no output file for the 81-gene
run exists anywhere in the repository.  The mechanistic rationale is verifiable
offline -- CYP1A2, CYP2E1, GSTA1, GSTM1, GSTP1, GSTT1, NQO1, ALDH2, ADH1B, ADH4,
AHR and ABCC2 are all present in shared_genes_full_81.txt -- but the counts and
the quoted p-value are not.

WHY IT COULD NOT BE RUN IN THE PREPARATION ENVIRONMENT
------------------------------------------------------
gseapy calls the Enrichr web service.  In the environment where this package was
assembled there is no outbound HTTPS: maayanlab.cloud (Enrichr) and
version-12-0.string-db.org (STRING) both fail to connect.  The script therefore
stops with a clear message instead of producing a half-result.

HOW TO RUN IT (on any machine with internet access)
---------------------------------------------------
    pip install gseapy pandas
    python 15_run_81gene_control.py

It writes, and touches NOTHING else:

    results/enrichment/control_81/kegg_81gene_full.csv
    results/enrichment/control_81/kegg_81gene_significant.csv
    results/enrichment/control_81/kegg_19gene_recheck.csv
    results/enrichment/control_81/RUN_LOG.md

The 19-gene set is re-run in the same session on purpose, so that the two numbers
placed side by side in the manuscript were produced by the same Enrichr library
version on the same day.  The existing results/enrichment/*.csv files are left
untouched -- the main pipeline script hardcodes its input to
results/ctd/shared_genes.txt and would otherwise overwrite them.

AFTER RUNNING
-------------
1. Read the printed summary.  Update the two values in Section 3.3 if they differ
   from "18 vs. 111" and "p = 1.5 x 10^-4".
2. Copy kegg_81gene_significant.csv into CBI_submission/data/enrichment/ (and the
   TAP equivalent) so the claim is backed by a file in the submission.
3. Add a line to CBI_submission/data/enrichment/ENRICHMENT_RUN_LOG.md recording
   the run date and the two counts.
"""

import os
import sys

BASE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                    "..", "..", ".."))
GENES_81 = os.path.join(BASE, "CBI_submission", "data", "ctd",
                        "shared_genes_full_81.txt")
GENES_19 = os.path.join(BASE, "results", "ctd", "shared_genes.txt")
OUTDIR = os.path.join(BASE, "results", "enrichment", "control_81")
LIBRARY = "KEGG_2021_Human"       # same library as the main run


def read_genes(path):
    with open(path, encoding="utf-8") as fh:
        return [ln.strip() for ln in fh if ln.strip()]


def enrich(genes, label, n_input):
    import gseapy as gp
    print("\n%s\n%s enrichment (%d input genes)\n%s" % ("=" * 70, label, n_input, "=" * 70))
    res = gp.enrichr(gene_list=genes, gene_sets=LIBRARY, organism="human",
                     cutoff=0.05, outdir=None, no_plot=True)
    df = res.results
    if df is None or len(df) == 0:
        print("  no result returned")
        return None, None
    df = df.sort_values("Adjusted P-value")
    sig = df[df["Adjusted P-value"] < 0.05]
    print("  total terms returned : %d" % len(df))
    print("  significant (p.adj<0.05): %d" % len(sig))
    print("  top 10 by adjusted p-value:")
    for _, row in df.head(10).iterrows():
        print("    %-56s p.adj=%.3g  %s"
              % (str(row["Term"])[:56], row["Adjusted P-value"], row["Overlap"]))
    return df, sig


def main():
    try:
        import pandas as pd  # noqa: F401
        import gseapy  # noqa: F401
    except ImportError as exc:
        sys.exit("Missing dependency (%s). Run: pip install gseapy pandas" % exc)

    if not os.path.exists(GENES_81):
        sys.exit("81-gene list not found: %s" % GENES_81)
    g81 = read_genes(GENES_81)
    if len(g81) != 81:
        print("WARNING: expected 81 genes, found %d" % len(g81))

    try:
        df81, sig81 = enrich(g81, "81-gene CTD intersection (control)", len(g81))
        g19 = read_genes(GENES_19)
        df19, sig19 = enrich(g19, "19-gene curated set (recheck)", len(g19))
    except Exception as exc:                       # noqa: BLE001
        sys.exit("\nEnrichr call failed: %s\n"
                 "This machine appears to have no outbound access to "
                 "maayanlab.cloud. Re-run on a networked machine." % exc)

    os.makedirs(OUTDIR, exist_ok=True)
    if df81 is not None:
        df81.to_csv(os.path.join(OUTDIR, "kegg_81gene_full.csv"), index=False)
        sig81.to_csv(os.path.join(OUTDIR, "kegg_81gene_significant.csv"), index=False)
    if df19 is not None:
        df19.to_csv(os.path.join(OUTDIR, "kegg_19gene_recheck.csv"), index=False)

    n81 = 0 if sig81 is None else len(sig81)
    n19 = 0 if sig19 is None else len(sig19)
    log = [
        "# 81-gene control enrichment run",
        "",
        "Library: %s (Enrichr, via gseapy)" % LIBRARY,
        "81-gene set : %s (%d genes)" % (GENES_81, len(g81)),
        "19-gene set : %s (recheck, %d genes)" % (GENES_19, len(read_genes(GENES_19))),
        "",
        "Significant KEGG pathways (p.adjust < 0.05):",
        "  19-gene curated set : %d" % n19,
        "  81-gene control set : %d" % n81,
        "",
        "Manuscript Section 3.3 currently states: 18 vs. 111.",
        "Top 81-gene terms:",
    ]
    if sig81 is not None:
        for _, row in sig81.head(10).iterrows():
            log.append("  %-58s p.adj=%.3g" % (str(row["Term"])[:58],
                                               row["Adjusted P-value"]))
    log += ["", "Outputs written to: %s" % OUTDIR]
    with open(os.path.join(OUTDIR, "RUN_LOG.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(log) + "\n")

    print("\n%s\nSUMMARY\n%s" % ("=" * 70, "=" * 70))
    print("  19-gene curated set : %d significant pathways" % n19)
    print("  81-gene control set : %d significant pathways" % n81)
    print("  manuscript currently states: 18 vs. 111")
    print("\nOutputs written to: %s" % OUTDIR)


if __name__ == "__main__":
    main()
