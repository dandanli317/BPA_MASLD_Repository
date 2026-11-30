# -*- coding: utf-8 -*-
"""
Repair the TAP reference list: 21 of 35 entries carry another reference's DOI.
Match each TAP entry to its CBI counterpart by longest common substring of the
DOI-stripped text, then copy the verified CBI DOI across.
"""
import re, sys, io, difflib
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

def li_items(p):
    h = open(p, encoding='utf-8').read()
    tail = re.split(r'<h2[^>]*>References</h2>', h, maxsplit=1)[1]
    return re.findall(r'<li[^>]*>.*?</li>', tail, re.S)

def plain(it):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', it)).strip()

def doi(t):
    m = re.search(r'doi:\s*(10\.[^\s]+)', t)
    return m.group(1).rstrip('.').rstrip(',') if m else None

CBI_P = r'CBI_submission/manuscript/CBI_manuscript.html'
TAP_P = r'TAP_submission/manuscript/TAP_manuscript_trimmed.html'

cbi_raw = li_items(CBI_P)
tap_raw = li_items(TAP_P)
cbi = [(plain(x), doi(plain(x))) for x in cbi_raw]
tap = [(plain(x), doi(plain(x))) for x in tap_raw]
print('CBI items %d (unique DOI %d) | TAP items %d (unique DOI %d)'
      % (len(cbi), len({d for _, d in cbi}), len(tap), len({d for _, d in tap})))
print('DOI sets identical:', {d for _, d in cbi} == {d for _, d in tap})

def strip_doi(t):
    return re.sub(r'doi:\s*10\.[^\s]+', '', t).strip()

sm = difflib.SequenceMatcher(None, '', '', autojunk=False)

def lcs_len(a, b):
    sm.set_seq1(a)
    sm.set_seq2(b)
    m = sm.find_longest_match(0, len(a), 0, len(b))
    return m.size

print()
print('%-3s %-36s %-36s %s' % ('#', 'TAP DOI now', 'CBI DOI', 'match'))
fixes = []
for i, (tt, td) in enumerate(tap):
    a = strip_doi(tt)
    best, bestj = 0, -1
    for j, (ct, cd) in enumerate(cbi):
        n = lcs_len(a, strip_doi(ct))
        if n > best:
            best, bestj = n, j
    ct, cd = cbi[bestj]
    flag = 'OK' if td == cd else 'FIX'
    print('%-3d %-36s %-36s %s (lcs=%d)' % (i + 1, td, cd, flag, best))
    if td != cd:
        fixes.append((i, td, cd, best))

print()
print('entries to repair:', len(fixes))
print('minimum match length among repairs:', min(f[3] for f in fixes) if fixes else '-')

# apply
out = list(tap_raw)
for i, old, new, _b in fixes:
    it = out[i]
    assert old in it, (old, it[:120])
    out[i] = it.replace('doi:' + old, 'doi:' + new, 1)

# reinsert
h = open(TAP_P, encoding='utf-8').read()
head, heading, tail = re.split(r'(<h2[^>]*>References</h2>)', h, maxsplit=1)
orig = re.findall(r'<li[^>]*>.*?</li>', tail, re.S)
assert len(orig) == len(out)
first = tail.index(orig[0])
last = tail.index(orig[-1]) + len(orig[-1])
newtail = tail[:first] + '\n'.join(out) + tail[last:]
open(TAP_P, 'w', encoding='utf-8', newline='').write(head + heading + newtail)
print('written.')
