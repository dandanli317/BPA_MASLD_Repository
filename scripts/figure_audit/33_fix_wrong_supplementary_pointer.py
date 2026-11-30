# -*- coding: utf-8 -*-
"""Fix the wrong supplementary pointer: S4 is the virtual-screening table, not the 19-gene enrichment."""
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

OLD = ('(results for both gene sets are provided in Supplementary Tables S4 and S5).')
NEW = ('(the 81-gene control analysis is given in Supplementary Table S5; the '
       'corresponding 19-gene KEGG results are plotted in Figure 3A and deposited in full).')

for p in [r'CBI_submission/manuscript/CBI_manuscript.html',
          r'TAP_submission/manuscript/TAP_manuscript_trimmed.html']:
    h = open(p, encoding='utf-8').read()
    n = h.count(OLD)
    print('%-58s occurrences: %d' % (p, n))
    assert n == 1, p
    h = h.replace(OLD, NEW)
    open(p, 'w', encoding='utf-8', newline='').write(h)
    print('   replaced. "S4 and S5" remaining:', h.count('S4 and S5'))
