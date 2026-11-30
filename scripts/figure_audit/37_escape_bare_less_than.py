# -*- coding: utf-8 -*-
"""
Escape the bare '<' characters that were written literally in the manuscript HTML
(e.g. "p < 0.05").  They are tolerated by browsers but break naive tag-stripping
and strict HTML validation, so emit &lt; instead.
"""
import re, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

TAG = re.compile(r'</?[a-zA-Z!][^<>]*>|<!--.*?-->', re.S)

for p in [r'CBI_submission/manuscript/CBI_manuscript.html',
          r'TAP_submission/manuscript/TAP_manuscript_trimmed.html']:
    h = open(p, encoding='utf-8').read()
    stripped = TAG.sub('', h)
    before = len(re.findall(r'<', stripped))
    # only the "space < space" form occurs; escape exactly those
    h2, n = re.subn(r'(?<=\s)<(?=\s)', '&lt;', h)
    open(p, 'w', encoding='utf-8', newline='').write(h2)
    stripped2 = TAG.sub('', h2)
    after = len(re.findall(r'<', stripped2))
    print('%-58s raw < before %2d -> after %2d  (escaped %d)'
          % (p, before, after, n))

print()
print('--- confirm the sentences are now contiguous ---')
for p in [r'CBI_submission/manuscript/CBI_manuscript.html',
          r'TAP_submission/manuscript/TAP_manuscript_trimmed.html']:
    h = open(p, encoding='utf-8').read()
    t = re.sub(r'</?[a-zA-Z!][^<>]*>', ' ', TAG.sub('', h))
    t = re.sub(r'\s+', ' ', t.replace('&lt;', '<').replace('&gt;', '>')
               .replace('&amp;', '&').replace('&nbsp;', ' '))
    for probe in ['0.01 < p < 0.05', 'compared with 111 for the curated 19-gene set',
                  'p.adjust < 0.05', 'FDR < 0.05']:
        print('  %-52s %s -> %d' % (p.split('/')[0], probe, t.count(probe)))
    print()
