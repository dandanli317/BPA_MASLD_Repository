# -*- coding: utf-8 -*-
"""
Stage 2 — TAP manuscript:
  1. add the missing MM-PBSA Methods paragraph (Valdés-Tresanco et al., 2021)
  2. convert the two stray numeric citations [9] to Harvard author-year
  3. add the missing Supplementary Figure S3 pointer
  4. re-sort the reference list alphabetically by first author
"""
import re, sys, io, unicodedata
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

P = r'TAP_submission/manuscript/TAP_manuscript_trimmed.html'
h = open(P, encoding='utf-8').read()
n0 = len(h)

# ---------------------------------------------------------------- edit 1
anchor = ('Trajectory analysis was performed using MDTraj (version 1.11) '
          '(McGibbon et al., 2015) and MDAnalysis (version 2.9.0) '
          '(Gowers et al., 2016). All data derive from real trajectory analysis; '
          'no simulated or placeholder data were used.')
assert h.count(anchor) == 1, 'MM-PBSA anchor count = %d' % h.count(anchor)

MMPBSA = (
    '</p>\n\n<p>\n'
    '<strong>MM-PBSA binding free energy calculations.</strong> End-state binding '
    'free energies were estimated with gmx_MMPBSA (version 1.6.5) (Valdés-Tresanco '
    'et al., 2021) using a single-trajectory protocol: the receptor and ligand '
    'topologies were extracted from the solvated complex, and 80 evenly spaced '
    'frames of the 100 ps BPA-PPARG complex trajectory were used for the complex, '
    'receptor and ligand calculations at 298.15 K. The generalized Born model '
    '(igb = 5) with LCPO surface-area terms and the Poisson-Boltzmann solver '
    'implemented in sander were both applied, and the per-term energy decomposition '
    '(van der Waals, electrostatic, polar and non-polar solvation) is reported. '
    'Because a single-trajectory protocol cancels the intramolecular contributions '
    'of receptor and ligand, the resulting free energies describe only the '
    'intermolecular difference between the bound and unbound states sampled along '
    'one trajectory; they carry no configurational entropy term and are reported '
    'for qualitative comparison only, not as binding affinities.'
)
h = h.replace(anchor + '\n</p>', anchor + MMPBSA + '\n</p>')
print('edit 1 done:', h.count('gmx_MMPBSA') == 1, '| dup </p>:', len(re.findall(r'</p>\s*</p>', h)))

# ---------------------------------------------------------------- edit 2
for old, new in [('conformation [9].', 'conformation (Useini et al., 2024).'),
                 ('engagement [9];', 'engagement (Useini et al., 2024);')]:
    assert h.count(old) == 1, '%r -> %d' % (old, h.count(old))
    h = h.replace(old, new)
print('edit 2 done: remaining [9] =', len(re.findall(r'\[\d+\]', h)))

# ---------------------------------------------------------------- edit 3
old = 'was not significant (p = 0.431).'
new = 'was not significant (p = 0.431; Supplementary Figure S3).'
assert h.count(old) == 1
h = h.replace(old, new)
print('edit 3 done: Supp Fig S3 =', h.count('Supplementary Figure S3'))

# ---------------------------------------------------------------- edit 4
head, heading, tail = re.split(r'(<h2[^>]*>References</h2>)', h, maxsplit=1)
items = re.findall(r'<li[^>]*>.*?</li>', tail, re.S)
print('reference items:', len(items))

def sortkey(it):
    t = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', it)).strip()
    surname = t.split(',')[0]
    return unicodedata.normalize('NFKD', surname).encode('ascii', 'ignore').decode().lower()

ordered = sorted(items, key=sortkey)
first = tail.index(items[0])
last = tail.index(items[-1]) + len(items[-1])
newtail = tail[:first] + '\n'.join(ordered) + tail[last:]
out = head + heading + newtail
open(P, 'w', encoding='utf-8', newline='').write(out)
print('written %d -> %d' % (n0, len(out)))
print()
print('alphabetical head:')
for it in ordered[:6]:
    print('   ', re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', it)).strip()[:70])
print('alphabetical tail:')
for it in ordered[-4:]:
    print('   ', re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', it)).strip()[:70])
