#!/usr/bin/env python3
"""Fix missing in-text citations that didn't match in the first pass."""

with open('/workspace/CBI_submission/manuscript/cbi_manuscript/cbi_manuscript.html') as f:
    html = f.read()

# 1. CTD citation [27] - first mention in Methods 2.1.1
html = html.replace(
    'Comparative Toxicogenomics Database (CTD, http://ctdbase.org) via the CTD batchQuery',
    'Comparative Toxicogenomics Database (CTD, http://ctdbase.org) [27] via the CTD batchQuery'
)

# 2. STRING citation [28] - in Methods 2.1.3
html = html.replace(
    'STRING database version 12.0 REST API',
    'STRING database version 12.0 REST API [28]'
)

# 3. STRING citation [28] - in Results 3.2 figure caption
html = html.replace(
    '(STRING v12.0, combined_score ≥ 0.4)',
    '(STRING v12.0 [28], combined_score ≥ 0.4)'
)

# 4. KEGG citation [29] - in Methods 2.1.5
html = html.replace(
    'tested against the KEGG 2021 Human, GO Biological Process 2023',
    'tested against the KEGG 2021 Human [29], GO Biological Process 2023'
)

# 5. KEGG citation [29] - in Results 3.3 figure caption
html = html.replace(
    '(A) Top 15 significantly enriched KEGG pathways.',
    '(A) Top 15 significantly enriched KEGG pathways [29].'
)

# 6. PLIP citation [26] - in Methods 2.3
html = html.replace(
    'Protein-Ligand Interaction Profiler (PLIP) version 3.0.0',
    'Protein-Ligand Interaction Profiler (PLIP) version 3.0.0 [26]'
)

# 7. PME citation [32] - add to Methods 2.4
# The PME is set in the code, but we should cite it in the text
html = html.replace(
    'with the LangevinMiddleIntegrator (2 fs timestep, 1.0 ps⁻¹ friction coefficient, 300 K).',
    'with the LangevinMiddleIntegrator (2 fs timestep, 1.0 ps⁻¹ friction coefficient, 300 K), using the Particle Mesh Ewald (PME) method [32] for long-range electrostatics.'
)

# 8. MDAnalysis - check if it exists in the text
# If not present, add it as a historical note or remove from refs
# Actually, MDAnalysis [23] is properly cited because the text originally had it
# Let me check

# 9. Add CASF-2016 to Discussion too
html = html.replace(
    'Vina scoring function error range (AutoDock Vina scoring power: Pearson',
    'AutoDock Vina scoring function error range (AutoDock Vina scoring power: Pearson'
)

# 10. Add mention of CASF-2016 in Methods 2.2 (docking section)
html = html.replace(
    'AutoDock Vina version 1.2.7 [18] with exhaustiveness',
    'AutoDock Vina version 1.2.7 [18] (scoring power benchmarked at Pearson r ≈ 0.56 on CASF-2016 [31]) with exhaustiveness'
)

# Write back
with open('/workspace/CBI_submission/manuscript/cbi_manuscript/cbi_manuscript.html', 'w') as f:
    f.write(html)

# Verify
import re
body = html.split('<div class="references">')[0]
used = set()
for m in re.findall(r'\[(\d+(?:,\s*\d+)*)\]', body):
    for n in m.split(','):
        used.add(int(n.strip()))
print(f"Used citations: {sorted(used)}")
print(f"Total unique: {len(used)}")
total_refs = 33
missing = [i for i in range(1, total_refs+1) if i not in used]
print(f"Unused references: {missing}")

m = re.search(r'<div class="abstract">.*?<p>(.*?)</p>', html, re.DOTALL)
if m:
    abstract = re.sub(r'<[^>]+>', '', m.group(1))
    words = abstract.split()
    print(f'Abstract word count: {len(words)}')