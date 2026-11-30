# -*- coding: utf-8 -*-
"""
Stage 1 — CBI manuscript:
  1. add the missing MM-PBSA Methods paragraph (cites gmx_MMPBSA, ref 34)
  2. replace the stray author-year "(Su et al., 2019)" with a numbered citation (ref 32)
  3. add the missing "(Supplementary Figure S3)" pointer
  4. renumber every reference in order of first citation
  5. rebuild the reference list in that order
"""
import re, sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

P = r'CBI_submission/manuscript/CBI_manuscript.html'
h = open(P, encoding='utf-8').read()
orig_len = len(h)

head, heading, tail = re.split(r'(<h2[^>]*>References</h2>)', h, maxsplit=1)
tail = heading + tail

# ---------------------------------------------------------------- safety scan
cands = re.findall(r'\[[0-9][^\]]{0,24}\]', head)
print('bracket tokens found in body:', len(cands), sorted(set(cands))[:12])

# ---------------------------------------------------------------- edit 1
anchor = ('Trajectory analysis was performed using MDTraj (version 1.11) [25] '
          'and MDAnalysis (version 2.9.0) [26]. All data derive from real trajectory '
          'analysis; no simulated or placeholder data were used.')
assert head.count(anchor) == 1, 'anchor for MM-PBSA paragraph not unique'

MMPBSA = (
    '\n\n<p>\n'
    '<strong>MM-PBSA binding free energy calculations.</strong> End-state binding '
    'free energies were estimated with gmx_MMPBSA (version 1.6.5) @@G:34@@ using a '
    'single-trajectory protocol: the receptor and ligand topologies were extracted '
    'from the solvated complex, and 80 evenly spaced frames of the 100 ps '
    'BPA-PPARG complex trajectory were used for the complex, receptor and ligand '
    'calculations at 298.15 K. The generalized Born model (igb = 5) with LCPO '
    'surface-area terms and the Poisson-Boltzmann solver implemented in sander were '
    'both applied, and the per-term energy decomposition (van der Waals, '
    'electrostatic, polar and non-polar solvation) is reported. Because a '
    'single-trajectory protocol cancels the intramolecular contributions of receptor '
    'and ligand, the resulting free energies describe only the intermolecular '
    'difference between the bound and unbound states sampled along one trajectory; '
    'they carry no configurational entropy term and are reported for qualitative '
    'comparison only, not as binding affinities.'
    '</p>'
)
head = head.replace(anchor, anchor + MMPBSA)
print('edit 1: MM-PBSA methods paragraph inserted ->', head.count('gmx_MMPBSA') == 1)

# ---------------------------------------------------------------- edit 2
su_old = '(±2 kcal/mol; Su et al., 2019)'
assert head.count(su_old) == 1, 'Su et al. anchor count = %d' % head.count(su_old)
head = head.replace(su_old, '(±2 kcal/mol) @@G:32@@')
print('edit 2: author-year -> numbered citation, Su et al. remaining =',
      head.count('Su et al., 2019'))

# ---------------------------------------------------------------- edit 3
figs3_old = 'whereas the corresponding trend for CRP was not significant (p = 0.431).'
assert head.count(figs3_old) == 1, 'Figure S3 anchor count = %d' % head.count(figs3_old)
head = head.replace(
    figs3_old,
    'whereas the corresponding trend for CRP was not significant (p = 0.431) '
    '(Supplementary Figure S3).')
print('edit 3: Supplementary Figure S3 pointer ->',
      head.count('(Supplementary Figure S3)'))

# ---------------------------------------------------------------- edit 4
def to_group(m):
    return '@@G:' + re.sub(r'\s+', '', m.group(1)) + '@@'

head = re.sub(r'\[(\d+(?:\s*,\s*\d+)*)\]', to_group, head)
print('groups encoded:', head.count('@@G:'))

# order of first appearance
order = []
for m in re.finditer(r'@@G:([0-9,]+)@@', head):
    for n in m.group(1).split(','):
        n = int(n)
        if n not in order:
            order.append(n)
print('first-citation order (old numbers):')
print('  ', order)
print('  distinct refs cited:', len(order))

missing = sorted(set(range(1, 36)) - set(order))
extra = sorted(set(order) - set(range(1, 36)))
print('  listed but never cited:', missing)
print('  cited but not listed  :', extra)
assert not missing and not extra, 'citation set mismatch'

mapping = {old: new for new, old in enumerate(order, start=1)}
print('  renumber map (old->new):')
print('  ', {o: mapping[o] for o in sorted(mapping)})

def from_group(m):
    nums = sorted(mapping[int(x)] for x in m.group(1).split(','))
    return '[%s]' % ', '.join(str(n) for n in nums)

head = re.sub(r'@@G:([0-9,]+)@@', from_group, head)

# ---------------------------------------------------------------- edit 5
items = re.findall(r'<li[^>]*>.*?</li>', tail, re.S)
print('reference <li> count:', len(items))
byold = {}
for it in items:
    m = re.search(r'\[(\d+)\]', it)
    assert m, it[:80]
    byold[int(m.group(1))] = it

new_items = []
for old in sorted(byold, key=lambda o: mapping[o]):
    it = byold[old]
    it = re.sub(r'\[(\d+)\]', '[%d]' % mapping[old], it, count=1)
    new_items.append(it)

m0 = re.search(r'<ol[^>]*>', tail)
print('list container:', m0.group(0) if m0 else 'NONE (li-only)')
if m0:
    newtail = tail[:m0.end()] + '\n' + '\n'.join(new_items) + '\n' + tail[tail.rindex('</ol>'):]
else:
    first = tail.index(items[0])
    last = tail.index(items[-1]) + len(items[-1])
    newtail = tail[:first] + '\n'.join(new_items) + tail[last:]

out = head + newtail
open(P, 'w', encoding='utf-8', newline='').write(out)
print()
print('written. length %d -> %d' % (orig_len, len(out)))
