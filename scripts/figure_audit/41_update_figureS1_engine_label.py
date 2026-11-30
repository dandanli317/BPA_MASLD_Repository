# -*- coding: utf-8 -*-
"""Point the workflow schematic (Figure S1) at the engine that actually ran."""
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

P = r'manuscript/generate_figures.py'
s = open(P, encoding='utf-8').read()

OLD_COMMENT = (
    '    #   * box D previously read "GROMACS 2021.4 / 5 ns NPT, TIP3P", which reported\n'
    '    #     the *configured* production length as if it had been achieved.  The\n'
    '    #     delivered simulation is OpenMM 8.x, 3.07 ns NPT (apo) + 100 ps NVT\n'
    '    #     (complex); see Section 2.4, Figure 5 and Supplementary Table S7.'
)
NEW_COMMENT = (
    '    #   * box D labels the engine and force fields that actually produced the\n'
    '    #     delivered trajectories (results/md_simulation/run/md_50ns.log:\n'
    '    #     GROMACS 2021.4; topol.top: amber99sb-ildn.ff; mmpbsa/tleap.in: ff19SB +\n'
    '    #     GAFF2).  Production was configured for 50 ns and 3.077 ns (308 frames)\n'
    '    #     was completed for the apo system; the complex has only a 100 ps NVT\n'
    '    #     trajectory.  See Section 2.4 and Supplementary Table S7.'
)

OLD_LABEL = ("'D. MD Simulation\\nOpenMM 8.x (Amber14SB)\\n3.07 ns NPT (apo)\\n"
             "100 ps NVT (complex)\\nMM-PBSA (gmx_MMPBSA)'")
NEW_LABEL = ("'D. MD Simulation\\nGROMACS 2021.4\\nAMBER99SB-ILDN / ff19SB\\n"
             "3.077 ns NPT (apo)\\n100 ps NVT + MM-PBSA'")

for old, new, name in ((OLD_COMMENT, NEW_COMMENT, 'comment block'),
                       (OLD_LABEL, NEW_LABEL, 'box D label')):
    n = s.count(old)
    print('%-14s occurrences: %d' % (name, n))
    assert n == 1, name
    s = s.replace(old, new)

open(P, 'w', encoding='utf-8', newline='').write(s)
print()
print('OpenMM remaining :', s.count('OpenMM'))
print('GROMACS 2021.4   :', s.count('GROMACS 2021.4'))
print('3.077 ns         :', s.count('3.077'))
