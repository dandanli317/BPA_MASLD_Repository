#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Audit of GSE130970_NAS_stratified.csv, the data file behind Figure 6 panel D.

Why this audit exists
---------------------
The manuscript stated, in three places, that NAS-stratified analysis showed
"progressive, severity-dependent induction of TNF, IL1B, and CRP across
histological categories (Kruskal-Wallis p < 0.02)".  The figure audit checked
that claim against ``results/transcriptomic/GSE130970_NAS_stratified.csv`` and
found it is not supported for CRP (P_Kruskal = 0.4313).  That part is fixed in
the manuscript text and figure caption.

This script documents two further problems with the file itself, so that the
decision to keep, soften or recompute the Kruskal-Wallis column is made
knowingly rather than silently.

Finding 1 - the omnibus column contradicts the pairwise columns
---------------------------------------------------------------
Each row reports three Mann-Whitney comparisons of a NAS stratum against the
control group, plus one Kruskal-Wallis omnibus p across all four groups.  The
two cannot disagree in the direction observed here.  Four genes (AKT1, CASP3,
CRP, SCD) have all three pairwise comparisons significant while the omnibus test
is not, and SREBF1 is the reverse case: its omnibus p (0.0067) is an order of
magnitude smaller than any of its pairwise p-values.  For CRP every NAS stratum
mean (8147-10477) is 6-7x the control mean (1440), yet the omnibus p is 0.431.

Finding 2 - the file is not on the same scale as the repository's expression matrix
----------------------------------------------------------------------------------
``GSE130970_differential_expression.csv`` reports Mean_Control = 37.20 for CRP
and Mean_NAFLD = 226.73, and those values are reproducible from
``GSE130970_expression_matrix.csv``.  ``GSE130970_NAS_stratified.csv`` reports
Ctrl_Mean = 1440.36 for the same four control samples.  The ratio is 38.7x for
CRP but 103x for FASN and 110x for SCD, so this is not a single rescaling: the
two files were produced from differently processed matrices, and the matrix used
for the stratified analysis is not in the repository.  The script that generated
the file is also absent.

Finding 3 - the stratified file cannot have come from the committed matrix
--------------------------------------------------------------------------
For all 19 genes the reported Ctrl_Mean exceeds the maximum value present
anywhere in ``GSE130970_expression_matrix.csv`` (e.g. CRP: Ctrl_Mean = 1440.36
vs. matrix maximum 996.00; SCD: 23492.72 vs. 1659.55).  It is therefore
arithmetically impossible for those four control samples to have been drawn from
the committed matrix.  Re-running the stratification is not a matter of
re-executing a committed script: the input matrix itself is missing.

Consequence
-----------
The P_Kruskal column cannot currently be reproduced or verified from the
repository, and the input matrix used to produce it is absent.  Two options:
(a) recover the original matrix and script from the environment that produced
the file and recompute; or (b) keep the conservative wording that quotes the
file's per-gene values verbatim and states explicitly that CRP is not
significant.  Option (b) is what the current manuscript does.

Usage
-----
    python 03_audit_nas_stratified.py
"""

import csv
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
TR = os.path.join(ROOT, 'results', 'transcriptomic')

STRAT = os.path.join(TR, 'GSE130970_NAS_stratified.csv')
DE = os.path.join(TR, 'GSE130970_differential_expression.csv')
MATRIX = os.path.join(TR, 'GSE130970_expression_matrix.csv')


def read_csv(path):
    with open(path, encoding='utf-8') as fh:
        return list(csv.DictReader(fh))


def main():
    strat = read_csv(STRAT)
    de = {r['Gene']: r for r in read_csv(DE)}

    print('=' * 78)
    print('Finding 1: omnibus Kruskal-Wallis vs the three pairwise comparisons')
    print('=' * 78)
    print('%-8s %8s %8s %8s %10s  %s'
          % ('gene', 'p(1-2)', 'p(3-4)', 'p(5-6)', 'p(Kruskal)', 'pattern'))
    inconsistent = []
    for row in strat:
        pw = [float(row['P_NAS=1-2']), float(row['P_NAS=3-4']), float(row['P_NAS=5-6'])]
        kw = float(row['P_Kruskal'])
        n_sig = sum(p < 0.05 for p in pw)
        flag = ''
        if n_sig == 3 and kw >= 0.05:
            flag = 'all 3 pairwise significant but omnibus NOT'
        elif n_sig == 0 and kw < 0.05:
            flag = 'no pairwise significant but omnibus IS'
        if flag:
            inconsistent.append(row['Gene'])
        print('%-8s %8.4f %8.4f %8.4f %10.4f  %s'
              % (row['Gene'], pw[0], pw[1], pw[2], kw, flag))
    print('\ninternally inconsistent genes (%d/19): %s'
          % (len(inconsistent), ', '.join(inconsistent)))

    print()
    print('=' * 78)
    print('Finding 2: Ctrl_Mean is not on the same scale as the expression matrix')
    print('=' * 78)
    print('%-8s %14s %14s %10s' % ('gene', 'DE Mean_Control', 'NAS Ctrl_Mean', 'ratio'))
    for gene in ('CRP', 'FASN', 'SCD', 'TNF', 'IL6', 'ACACA'):
        row = next(r for r in strat if r['Gene'] == gene)
        de_ctrl = float(de[gene]['Mean_Control'])
        nas_ctrl = float(row['Ctrl_Mean'])
        print('%-8s %14.2f %14.2f %10.1fx'
              % (gene, de_ctrl, nas_ctrl, nas_ctrl / de_ctrl))
    print('\nA single constant rescaling would give one ratio for every gene; the')
    print('ratios span ~17x to ~110x, so the two files come from different matrices.')

    if os.path.exists(MATRIX):
        with open(MATRIX, encoding='utf-8') as fh:
            rdr = csv.reader(fh)
            next(rdr)
            matrix = {row[0]: [float(x) for x in row[1:]] for row in rdr}
    else:
        matrix = {}

    print()
    print('=' * 78)
    print('Finding 3: the stratified file cannot come from the committed matrix')
    print('=' * 78)
    print('%-8s %14s %12s  %s' % ('gene', 'NAS Ctrl_Mean', 'matrix max', 'possible?'))
    impossible = 0
    for row in strat:
        gene = row['Gene']
        ctrl = float(row['Ctrl_Mean'])
        vals = matrix.get(gene)
        if not vals:
            continue
        mx = max(vals)
        ok = ctrl <= mx
        if not ok:
            impossible += 1
        print('%-8s %14.2f %12.2f  %s' % (gene, ctrl, mx, 'yes' if ok else 'NO - impossible'))
    print()
    print('%d of %d genes report a control mean above the maximum value present' % (impossible, len(strat)))
    print('anywhere in the committed expression matrix, so the input matrix used for')
    print('the stratification is not in the repository.')
    print('the script that produced %s is also absent.'
          % os.path.relpath(STRAT, ROOT))

    print()
    print('=' * 78)
    print('Verdict')
    print('=' * 78)
    print('The P_Kruskal column is not reproducible from the committed data, is')
    print('internally inconsistent with its own pairwise columns, and both its input')
    print('matrix and its generating script are absent. The manuscript quotes the')
    print('per-gene values verbatim from this file (TNF 0.0074, IL1B 0.0002, CRP 0.431')
    print('and explicitly non-significant) -- the conservative option. Recovering the')
    print('original matrix and script is a prerequisite for any stronger claim.')


if __name__ == '__main__':
    main()
