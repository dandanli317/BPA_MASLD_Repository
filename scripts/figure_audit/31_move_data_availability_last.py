# -*- coding: utf-8 -*-
"""Move the Data Availability section to the very end of both supplementary HTML files."""
import re, sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

FILES = [r'CBI_submission/supplementary/supplementary_materials.html',
         r'TAP_submission/supplementary/supplementary_materials.html']

for p in FILES:
    h = open(p, encoding='utf-8').read()
    n0 = len(h)
    m1 = re.search(r'<h2[^>]*>\s*Data Availability\s*</h2>', h)
    assert m1, p
    m2 = re.search(r'<h2[^>]*>\s*Figure S3', h)
    assert m2 and m2.start() > m1.start(), (p, m1.start(), m2.start())
    block = h[m1.start():m2.start()]
    rest = h[:m1.start()] + h[m2.start():]
    # append at the very end
    out = rest.rstrip() + '\n\n' + block.strip() + '\n'
    open(p, 'w', encoding='utf-8', newline='').write(out)
    print('%s\n   %d -> %d  (block moved: %d chars)' % (p, n0, len(out), len(block)))

print()
for p in FILES:
    h = open(p, encoding='utf-8').read()
    print('=== %s (heading order) ===' % p)
    for m in re.finditer(r'<h([1-4])[^>]*>(.*?)</h\1>', h, re.S):
        txt = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', m.group(2))).strip()
        print('   h%s %s' % (m.group(1), txt[:78]))
    print('   <h2 open %d / close %d | <p %d / </p> %d | <div %d / </div> %d'
          % (len(re.findall(r'<h2[ >]', h)), h.count('</h2>'),
             len(re.findall(r'<p[ >]', h)), h.count('</p>'),
             len(re.findall(r'<div[ >]', h)), h.count('</div>')))
    print()
