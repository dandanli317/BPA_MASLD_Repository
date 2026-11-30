#!/bin/bash
gmx make_ndx -f nvt.tpr -o index_mmpbsa.ndx << 'EOF'
1
name 20 Receptor
13
name 21 Ligand
q
EOF
