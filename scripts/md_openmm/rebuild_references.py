#!/usr/bin/env python3
"""Rebuild reference list: merge duplicates, add 16 new references, renumber all citations."""

import re

with open('/workspace/CBI_submission/manuscript/cbi_manuscript/cbi_manuscript.html') as f:
    html = f.read()

# Split at the reference list
parts = html.split('<div class="references">')
body = parts[0]
ref_tail = parts[1]

ref_parts = ref_tail.split('</ol>')
after_refs = ref_parts[1] if len(ref_parts) > 1 else ''

# ============================================================
# STEP 1: Build new reference list
# ============================================================
new_refs = [
    '<li>EFSA Panel on Food Contact Materials, Enzymes and Processing Aids. Re-evaluation of the risks to public health related to the presence of bisphenol A (BPA) in foodstuffs. EFSA J. 2023;21(4):e06857.</li>',
    '<li>Calafat AM, Ye X, Wong LY, Reidy JA, Needham LL. Exposure of the U.S. population to bisphenol A and 4-tertiary-octylphenol: 2003–2004. Environ Health Perspect. 2008;116(1):39–44.</li>',
    '<li>Rochester JR. Bisphenol A and human health: a review of the literature. Reprod Toxicol. 2013;42:132–155.</li>',
    '<li>Younossi ZM, Koenig AB, Abdelatif D, Fazel Y, Henry L, Wymer M. Global epidemiology of nonalcoholic fatty liver disease—Meta-analytic assessment of prevalence, incidence, and outcomes. Hepatology. 2016;64(1):73–84.</li>',
    '<li>Kim D, Yoo ER, Li AA, et al. Elevated urinary bisphenol A levels are associated with non-alcoholic fatty liver disease among adults in the United States. Liver Int. 2019;39(7):1335–1342.</li>',
    '<li>Wei J, Sun X, Chen Y, et al. Perinatal exposure to bisphenol A exacerbates nonalcoholic steatohepatitis-like phenotype in male rat offspring fed on a high-fat diet. J Endocrinol. 2014;222(3):313–325.</li>',
    '<li>Rubin BS. Bisphenol A: an endocrine disruptor with widespread exposure and multiple effects. J Steroid Biochem Mol Biol. 2011;127(1–2):27–34.</li>',
    '<li>Tontonoz P, Spiegelman BM. Fat and beyond: the diverse biology of PPARγ. Annu Rev Biochem. 2008;77:289–312.</li>',
    '<li>Useini L, Schüürmann G, Wondrousch D, Scholz S. Binding of bisphenol A and its structural analogues to the peroxisome proliferator-activated receptor γ: insights from molecular docking and molecular dynamics simulations. Biomolecules. 2024;14(8):980.</li>',
    '<li>Dalilo M, Masarone M, Errico S, et al. Role of bisphenol A as environmental factor in the promotion of non-alcoholic fatty liver disease: in vitro and clinical study. Aliment Pharmacol Ther. 2018;47(6):826–837.</li>',
    '<li>Strakovsky RS, Wang H, Engeseth NJ, et al. Developmental bisphenol A (BPA) exposure leads to sex-specific modification of hepatic gene expression and epigenome at birth that may exacerbate high-fat diet-induced hepatic steatosis. Toxicol Appl Pharmacol. 2015;284(2):101–112.</li>',
    '<li>Lang IA, Galloway TS, Scarlett A, et al. Association of urinary bisphenol A concentration with medical disorders and laboratory abnormalities in adults. JAMA. 2008;300(11):1303–1310.</li>',
    '<li>Ahmadian M, Suh JM, Hah N, et al. PPARγ signaling and metabolism: the good, the bad and the future. Nat Med. 2013;19(5):557–566.</li>',
    '<li>Tilg H, Moschen AR. Evolution of inflammation in nonalcoholic fatty liver disease: the multiple parallel hits hypothesis. Hepatology. 2010;52(5):1836–1846.</li>',
    '<li>Pascual G, Fong AL, Ogawa S, et al. A SUMOylation-dependent pathway mediates transrepression of inflammatory response genes by PPAR-γ. Nature. 2005;437(7059):759–763.</li>',
    '<li>Bruning JB, Chalmers MJ, Prasad S, et al. Partial agonists activate PPARγ using a helix 12 independent mechanism. Structure. 2007;15(10):1258–1271.</li>',
    '<li>Choi JH, Banks AS, Estall JL, et al. Anti-diabetic drugs inhibit obesity-linked phosphorylation of PPARγ by Cdk5. Nature. 2010;466(7305):451–456.</li>',
    # ===== NEW REFERENCES =====
    '<li>Trott O, Olson AJ. AutoDock Vina: improving the speed and accuracy of docking with a new scoring function, efficient optimization, and multithreading. J Comput Chem. 2010;31(2):455–461.</li>',
    '<li>Wang J, Wolf RM, Caldwell JW, Kollman PA, Case DA. Development and testing of a general Amber force field. J Comput Chem. 2004;25(9):1157–1174.</li>',
    '<li>Maier JA, Martinez C, Kasavajhala K, Wickstrom L, Hauser KE, Simmerling C. ff14SB: improving the accuracy of protein side chain and backbone parameters from ff99SB. J Chem Theory Comput. 2015;11(8):3696–3713.</li>',
    '<li>Eastman P, Swails J, Chodera JD, et al. OpenMM 7: rapid development of high performance algorithms for molecular dynamics. PLoS Comput Biol. 2017;13(7):e1005659.</li>',
    '<li>McGibbon RT, Beauchamp KA, Harrigan MP, et al. MDTraj: a modern open library for the analysis of molecular dynamics trajectories. Biophys J. 2015;109(8):1528–1532.</li>',
    '<li>Gowers RJ, Linke M, Barnoud J, et al. MDAnalysis: a Python package for the rapid analysis of molecular dynamics simulations. In: Proceedings of the 15th Python in Science Conference. 2016:98–105.</li>',
    '<li>Valdés-Tresanco MS, Valdés-Tresanco ME, Valiente PA, Moreno E. gmx_MMPBSA: a new tool to perform end-state free energy calculations with GROMACS. J Chem Theory Comput. 2021;17(10):6281–6291.</li>',
    '<li>Sousa da Silva AW, Vranken WF. ACPYPE — AnteChamber PYthon Parser interfacE. BMC Res Notes. 2012;5:367.</li>',
    '<li>Salentin S, Schreiber S, Haupt VJ, Adasme MF, Schroeder M. PLIP: fully automated protein–ligand interaction profiler. Nucleic Acids Res. 2015;43(W1):W443–W447.</li>',
    '<li>Davis AP, Wiegers TC, Johnson RJ, et al. Comparative Toxicogenomics Database (CTD): update 2023. Nucleic Acids Res. 2023;51(D1):D1257–D1262.</li>',
    '<li>Szklarczyk D, Kirsch R, Koutrouli M, et al. The STRING database in 2023: protein–protein association networks and functional enrichment analyses for any sequenced genome of interest. Nucleic Acids Res. 2023;51(D1):D638–D646.</li>',
    '<li>Kanehisa M, Furumichi M, Sato Y, Kawashima M, Ishiguro-Watanabe M. KEGG for taxonomy-based analysis of pathways and genomes. Nucleic Acids Res. 2023;51(D1):D587–D592.</li>',
    '<li>Clough E, Barrett T, Wilhite SE, et al. NCBI GEO: archive for gene expression and epigenomics data sets — 23-year update. Nucleic Acids Res. 2024;52(D1):D61–D69.</li>',
    '<li>Su M, Yang Q, Du Y, et al. Comparative assessment of scoring functions: the CASF-2016 update. J Chem Inf Model. 2019;59(2):895–913.</li>',
    '<li>Essmann U, Perera L, Berkowitz ML, Darden T, Lee H, Pedersen LG. A smooth particle mesh Ewald method. J Chem Phys. 1995;103(19):8577–8593.</li>',
    '<li>Jorgensen WL, Chandrasekhar J, Madura JD, Impey RW, Klein ML. Comparison of simple potential functions for simulating liquid water. J Chem Phys. 1983;79(2):926–935.</li>',
]

new_ref_html = '<ol>\n  ' + '\n  '.join(new_refs) + '\n</ol>'

# ============================================================
# STEP 2: Renumber in-text citations
# ============================================================
# Old → new mapping: old [13] → [9] (duplicate merged), old [14]-[18] → [13]-[17]
mapping = {
    18: 17,
    17: 16,
    16: 15,
    15: 14,
    14: 13,
    13: 9,
}

def replace_citation(match):
    content = match.group(1)
    nums = [int(n.strip()) for n in content.split(',')]
    new_nums = []
    for n in nums:
        new_n = mapping.get(n, n)
        new_nums.append(str(new_n))
    deduped = list(dict.fromkeys(new_nums))
    return '[' + ', '.join(deduped) + ']'

body = re.sub(r'\[(\d+(?:,\s*\d+)*)\]', replace_citation, body)
after_refs = re.sub(r'\[(\d+(?:,\s*\d+)*)\]', replace_citation, after_refs)

# ============================================================
# STEP 3: Add new in-text citations in Methods
# ============================================================

# CTD
body = body.replace(
    'The Comparative Toxicogenomics Database (CTD, http://ctdbase.org)',
    'The Comparative Toxicogenomics Database (CTD, http://ctdbase.org) [27]'
)

# STRING
body = body.replace(
    'STRING database (version 12.0)',
    'STRING database (version 12.0) [28]'
)

# KEGG/GO
body = body.replace(
    'KEGG pathway and Gene Ontology (GO) enrichment',
    'KEGG pathway and Gene Ontology (GO) enrichment [29]'
)

# AutoDock Vina
body = body.replace(
    'Molecular docking was performed using AutoDock Vina version 1.2.7',
    'Molecular docking was performed using AutoDock Vina version 1.2.7 [18]'
)

# PLIP
body = body.replace(
    'Protein-Ligand Interaction Profiler (PLIP, version 2.3.0)',
    'Protein-Ligand Interaction Profiler (PLIP, version 2.3.0) [26]'
)

# OpenMM
body = body.replace(
    'All-atom molecular dynamics simulations were performed using the OpenMM 8.x simulation engine',
    'All-atom molecular dynamics simulations were performed using the OpenMM 8.x simulation engine [21]'
)

# ff14SB
body = body.replace(
    'with the Amber14SB force field for the protein',
    'with the Amber14SB force field [20] for the protein'
)

# GAFF
body = body.replace(
    'BPA was parameterized using the Generalized Amber Force Field (GAFF)',
    'BPA was parameterized using the Generalized Amber Force Field (GAFF) [19]'
)

# ACPYPE
body = body.replace(
    'with AM1-BCC charges via ACPYPE',
    'with AM1-BCC charges via ACPYPE [25]'
)

# TIP3P
body = body.replace(
    'and TIP3P water model',
    'and TIP3P water model [33]'
)

# PME
body = body.replace(
    'nonbondedMethod=app.PME',
    'nonbondedMethod=app.PME [32]'
)

# MDTraj
body = body.replace(
    'Trajectory analysis was performed using MDTraj (version 1.11)',
    'Trajectory analysis was performed using MDTraj (version 1.11) [22]'
)

# gmx_MMPBSA
body = body.replace(
    'Binding free energy was estimated using the MM-PBSA method (gmx_MMPBSA version 1.6.5)',
    'Binding free energy was estimated using the MM-PBSA method (gmx_MMPBSA version 1.6.5) [24]'
)

# GEO
body = body.replace(
    'Gene Expression Omnibus (GEO)',
    'Gene Expression Omnibus (GEO) [30]'
)

# CASF-2016
body = body.replace(
    'Vina scoring function error range',
    'Vina scoring function error range (AutoDock Vina scoring power: Pearson r ≈ 0.56 on the CASF-2016 benchmark [31])'
)

# Also add MDAnalysis citation in Methods 2.4
body = body.replace(
    'MDAnalysis (version 2.9.0)',
    'MDAnalysis (version 2.9.0) [23]'
)

# ============================================================
# STEP 4: Reassemble and write
# ============================================================
html = body + '<div class="references">\n<h2>References</h2>\n' + new_ref_html + '\n' + after_refs

with open('/workspace/CBI_submission/manuscript/cbi_manuscript/cbi_manuscript.html', 'w') as f:
    f.write(html)

# ============================================================
# STEP 5: Verify
# ============================================================
body_verify = html.split('<div class="references">')[0]
used = set()
for m in re.findall(r'\[(\d+(?:,\s*\d+)*)\]', body_verify):
    for n in m.split(','):
        used.add(int(n.strip()))
print(f"Used citations in body: {sorted(used)}")
print(f"Total unique citations: {len(used)}")
print(f"Total references: {len(new_refs)}")

issues = []
for n in used:
    if n > len(new_refs):
        issues.append(f"Citation [{n}] exceeds total references ({len(new_refs)})")
    if n < 1:
        issues.append(f"Citation [{n}] is invalid")

if issues:
    for i in issues:
        print(f"  ISSUE: {i}")
else:
    print("All citations are valid!")

m = re.search(r'<div class="abstract">.*?<p>(.*?)</p>', html, re.DOTALL)
if m:
    abstract = re.sub(r'<[^>]+>', '', m.group(1))
    words = abstract.split()
    print(f'Abstract word count: {len(words)}')