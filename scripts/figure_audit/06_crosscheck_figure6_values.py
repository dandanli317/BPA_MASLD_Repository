#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import csv, os
TR = os.path.join('results', 'transcriptomic')
GENES = ['FASN','SCD','GCK','ADIPOQ','SREBF1','AKT1','CASP3','TP53','PPARA','TNF',
         'SOD2','ACACA','LDLR','PPARG','BCL2','NFE2L2','IL1B','CRP','IL6']
for f, lab in [('GSE135251_differential_expression.csv', '135251'),
               ('GSE130970_differential_expression.csv', '130970')]:
    d = {r['Gene']: r for r in csv.DictReader(open(os.path.join(TR, f), encoding='utf-8'))}
    print('==', lab)
    for g in GENES:
        r = d[g]
        print('  %-8s %+7.2f  p=%.4g  sig=%s' % (g, float(r['Log2FC']), float(r['P_value']), r['Significant']))
