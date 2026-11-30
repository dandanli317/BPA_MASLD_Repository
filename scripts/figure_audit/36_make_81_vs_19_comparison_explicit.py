# -*- coding: utf-8 -*-
"""Make the 81-vs-19 gene comparison self-contained in the body text."""
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

OLD = ('returned <em>more</em> significantly enriched pathways, not fewer '
       '(139 at p.adjust &lt; 0.05), and only four of the ten top-ranked terms were shared')
OLD2 = ('returned <em>more</em> significantly enriched pathways, not fewer '
        '(139 at p.adjust < 0.05), and only four of the ten top-ranked terms were shared')
NEW = ('returned <em>more</em> significantly enriched pathways, not fewer '
       '(139 at p.adjust < 0.05, compared with 111 for the curated 19-gene set), '
       'and only four of the ten top-ranked terms were shared')

for p in [r'CBI_submission/manuscript/CBI_manuscript.html',
          r'TAP_submission/manuscript/TAP_manuscript_trimmed.html']:
    h = open(p, encoding='utf-8').read()
    n = h.count(OLD) or h.count(OLD2)
    src = OLD if h.count(OLD) else OLD2
    print('%-58s occurrences: %d' % (p, n))
    assert n == 1, (p, n)
    h = h.replace(src, NEW)
    open(p, 'w', encoding='utf-8', newline='').write(h)
    print('   patched; "compared with 111 for the curated 19-gene set":',
          h.count('compared with 111 for the curated 19-gene set'))
