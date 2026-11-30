# -*- coding: utf-8 -*-
"""Fix the nested </p> and tidy the duplicate Figure S3 pointer."""
import re, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

P = r'CBI_submission/manuscript/CBI_manuscript.html'
h = open(P, encoding='utf-8').read()

start = h.index('<p>\n<strong>MM-PBSA binding free energy calculations.</strong>')
end = h.index('</p>', h.index('not as binding affinities.')) + len('</p>')
para = h[start:end]
before = h[:start]
after = h[end:]
print('before tail :', repr(before[-60:]))
print('after  head :', repr(after[:60]))

# before ends with "...used.\n\n" (no </p> yet); after begins with the orphan "</p>"
assert before.rstrip().endswith('used.'), repr(before[-60:])
assert after.lstrip().startswith('</p>'), repr(after[:60])

after2 = after.lstrip()
after2 = after2[len('</p>'):]

h2 = before.rstrip() + '\n</p>\n\n' + para + after2
open(P, 'w', encoding='utf-8', newline='').write(h2)

# --- fix 2: merge the duplicate pointer in Discussion
h = open(P, encoding='utf-8').read()
old = 'was not significant (p = 0.431) (Supplementary Figure S3).'
new = 'was not significant (p = 0.431; Supplementary Figure S3).'
print('fix2 count:', h.count(old))
if h.count(old) == 1:
    h = h.replace(old, new)
    open(P, 'w', encoding='utf-8', newline='').write(h)

# --- verify
h = open(P, encoding='utf-8').read()
i = h.index('Trajectory analysis was performed using MDTraj')
print()
print('CONTEXT AFTER FIX:')
print(re.sub(r'\s+', ' ', h[i-160:i+820]))
print()
print('nested </p> </p>:', len(re.findall(r'</p>\s*</p>', h)))
print('Supplementary Figure S3 count:', h.count('Supplementary Figure S3'))
print('<p> opens:', h.count('<p>'), ' </p> closes:', h.count('</p>'))
