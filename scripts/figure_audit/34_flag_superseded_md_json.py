# -*- coding: utf-8 -*-
"""Insert an explicit warning key into every copy of the pre-PBC md_analysis_results.json."""
import json, os, sys, io, glob
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ROOT = os.path.dirname(os.path.abspath(__file__))

WARN = ('SUPERSEDED — this file is the raw MDAnalysis output computed BEFORE the '
        'periodic-boundary imaging artefact was corrected. Its RMSF values are '
        'inflated by the imaging artefact (e.g. 45.24 A at residue 207) and its '
        'Rg/RMSD differ from the values reported in the paper. The authoritative '
        'PBC-corrected values are in pbc_corrected/md_summary_pbc_corrected.json '
        '(apo backbone RMSD 1.67 +/- 0.23 A, Rg 19.22 +/- 0.08 A, max C-alpha '
        'RMSF 2.77 A). Do not quote numbers from this file.')

paths = []
for dp, dn, fn in os.walk(ROOT):
    if any(s in dp for s in ('__pycache__', '.git', '_backup_before_refix')):
        continue
    for f in fn:
        if f == 'md_analysis_results.json':
            paths.append(os.path.join(dp, f))

for p in paths:
    with open(p, encoding='utf-8') as fh:
        d = json.load(fh)
    if d.get('_warning') == WARN:
        print('already patched:', os.path.relpath(p, ROOT))
        continue
    new = {'_warning': WARN}
    new.update(d)
    with open(p, 'w', encoding='utf-8', newline='\n') as fh:
        json.dump(new, fh, ensure_ascii=False, indent=2)
    print('patched:', os.path.relpath(p, ROOT), '| top keys:', list(new)[:6])

print()
print('copies found:', len(paths))
