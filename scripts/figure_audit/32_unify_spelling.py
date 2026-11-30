# -*- coding: utf-8 -*-
"""Unify the handful of British spellings to American in all four HTML sources."""
import re, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

FILES = [r'CBI_submission/manuscript/CBI_manuscript.html',
         r'TAP_submission/manuscript/TAP_manuscript_trimmed.html',
         r'CBI_submission/supplementary/supplementary_materials.html',
         r'TAP_submission/supplementary/supplementary_materials.html']

PAIRS = [('characterisation', 'characterization'),
         ('characterised', 'characterized'),
         ('Characterisation', 'Characterization'),
         ('Characterised', 'Characterized'),
         ('localised', 'localized'),
         ('localise', 'localize'),
         ('behaviour', 'behavior'),
         ('behaviours', 'behaviors'),
         ('centred', 'centered'),
         ('modelling', 'modeling'),
         ('signalling', 'signaling'),
         ('labelled', 'labeled'),
         ('utilised', 'utilized'),
         ('utilise', 'utilize'),
         ('recognised', 'recognized'),
         ('organised', 'organized'),
         ('summarised', 'summarized'),
         ('hypothesised', 'hypothesized'),
         ('minimised', 'minimized'),
         ('optimise', 'optimize'),
         ('coloured', 'colored')]

for p in FILES:
    h = open(p, encoding='utf-8').read()
    n0 = len(h)
    total = 0
    for a, b in PAIRS:
        pat = r'\b' + a
        cnt = len(re.findall(pat, h, re.I))
        # case-sensitive replace of the exact form plus its inflections
        h2 = re.sub(r'\b' + a + r'\b', b, h)
        if h2 != h:
            total += len(re.findall(pat, h, re.I))
            h = h2
            print('   %-24s -> %-24s (%d)' % (a, b, cnt))
    open(p, 'w', encoding='utf-8', newline='').write(h)
    print('%s : %d chars -> %d' % (p, n0, len(h)))
    print()

print('--- re-scan for any remaining British forms in the manuscripts ---')
BR = r'\b\w+(?:isation|ised|ise|ising|our|ours|centre|centred|modelling|signalling)\b'
for p in FILES[:2]:
    h = open(p, encoding='utf-8').read()
    b = re.split(r'<h2[^>]*>References</h2>', h)[0]
    t = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', b))
    hits = sorted({m.group(0) for m in re.finditer(BR, t, re.I)})
    print(p, '->', hits[:25])
