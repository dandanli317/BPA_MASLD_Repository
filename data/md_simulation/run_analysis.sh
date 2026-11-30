#!/bin/bash
# ============================================================
#  run_analysis.sh  --  GROMACS Trajectory Analysis Pipeline
#  Purpose : Automated analysis of MD simulation trajectories
#  Usage   : bash run_analysis.sh <trajectory> <topology> <index>
#  Example : bash run_analysis.sh md.xtc topol.tpr index.ndx
#
#  Prerequisites: GROMACS 2020+ with MPI support
# ============================================================

set -euo pipefail

# ----------------------------------------------------------
# Configuration
# ----------------------------------------------------------
TRAJ=${1:-"md.xtc"}
TPR=${2:-"topol.tpr"}
NDX=${3:-"index.ndx"}
OUTPUT_DIR="analysis_output"
PREFIX="analysis"

# GROMACS executable (adjust if using MPI version)
GMX="gmx"
# For MPI: GMX="gmx_mpi"

echo "============================================"
echo "  GROMACS Trajectory Analysis Pipeline"
echo "============================================"
echo "Trajectory : ${TRAJ}"
echo "Topology   : ${TPR}"
echo "Index      : ${NDX}"
echo "Output dir : ${OUTPUT_DIR}"
echo ""

# Create output directory
mkdir -p ${OUTPUT_DIR}

# ----------------------------------------------------------
# 1. Root Mean Square Deviation (RMSD)
# ----------------------------------------------------------
echo "[1/8] Computing RMSD..."
${GMX} rms -s ${TPR} -f ${TRAJ} -n ${NDX} -o ${OUTPUT_DIR}/${PREFIX}_rmsd.xvg \
    <<EOF
Protein_Ligand
Protein_Ligand
EOF

echo "[1/8] Computing backbone RMSD..."
${GMX} rms -s ${TPR} -f ${TRAJ} -n ${NDX} -o ${OUTPUT_DIR}/${PREFIX}_rmsd_bb.xvg \
    <<EOF
Backbone
Backbone
EOF

# ----------------------------------------------------------
# 2. Root Mean Square Fluctuation (RMSF)
# ----------------------------------------------------------
echo "[2/8] Computing RMSF..."
${GMX} rmsf -s ${TPR} -f ${TRAJ} -n ${NDX} -o ${OUTPUT_DIR}/${PREFIX}_rmsf.xvg \
    -od ${OUTPUT_DIR}/${PREFIX}_rmsf_perres.xvg -res \
    <<EOF
Protein
C-alpha
EOF

# ----------------------------------------------------------
# 3. Radius of Gyration (Rg)
# ----------------------------------------------------------
echo "[3/8] Computing Radius of Gyration..."
${GMX} gyrate -s ${TPR} -f ${TRAJ} -n ${NDX} -o ${OUTPUT_DIR}/${PREFIX}_rg.xvg \
    <<EOF
Protein
EOF

echo "[3/8] Computing Rg for protein-ligand complex..."
${GMX} gyrate -s ${TPR} -f ${TRAJ} -n ${NDX} -o ${OUTPUT_DIR}/${PREFIX}_rg_complex.xvg \
    <<EOF
Protein_Ligand
EOF

# ----------------------------------------------------------
# 4. Hydrogen Bond Analysis
# ----------------------------------------------------------
echo "[4/8] Analyzing hydrogen bonds (protein-ligand)..."
${GMX} hbond -s ${TPR} -f ${TRAJ} -n ${NDX} \
    -num ${OUTPUT_DIR}/${PREFIX}_hbond_num.xvg \
    -dist ${OUTPUT_DIR}/${PREFIX}_hbond_dist.xvg \
    <<EOF
Protein
Ligand
EOF

echo "[4/8] Analyzing intra-protein hydrogen bonds..."
${GMX} hbond -s ${TPR} -f ${TRAJ} -n ${NDX} \
    -num ${OUTPUT_DIR}/${PREFIX}_hbond_intra_num.xvg \
    <<EOF
Protein
Protein
EOF

# ----------------------------------------------------------
# 5. Contact Analysis (minimum distance)
# ----------------------------------------------------------
echo "[5/8] Computing minimum distance (protein-ligand)..."
${GMX} mindist -s ${TPR} -f ${TRAJ} -n ${NDX} \
    -od ${OUTPUT_DIR}/${PREFIX}_mindist.xvg \
    -on ${OUTPUT_DIR}/${PREFIX}_mindist_num.xvg \
    <<EOF
Protein
Ligand
EOF

echo "[5/8] Computing contact map..."
${GMX} select -s ${TPR} -f ${TRAJ} -n ${NDX} \
    -on ${OUTPUT_DIR}/${PREFIX}_contacts.xvg \
    -os ${OUTPUT_DIR}/${PREFIX}_contacts_sum.xvg \
    "group 'Protein' and group 'Ligand' and distance from group 'Ligand' < 0.35"

# ----------------------------------------------------------
# 6. Secondary Structure (DSSP)
# ----------------------------------------------------------
echo "[6/8] Computing secondary structure..."
${GMX} do_dssp -s ${TPR} -f ${TRAJ} \
    -o ${OUTPUT_DIR}/${PREFIX}_ss.xpm \
    -sc ${OUTPUT_DIR}/${PREFIX}_ss_count.xvg \
    <<EOF
Protein
EOF

# ----------------------------------------------------------
# 7. Solvent Accessible Surface Area (SASA)
# ----------------------------------------------------------
echo "[7/8] Computing SASA..."
${GMX} sasa -s ${TPR} -f ${TRAJ} -n ${NDX} \
    -o ${OUTPUT_DIR}/${PREFIX}_sasa.xvg \
    -oa ${OUTPUT_DIR}/${PREFIX}_sasa_atom.xvg \
    -or ${OUTPUT_DIR}/${PREFIX}_sasa_res.xvg \
    <<EOF
Protein
Ligand
EOF

# ----------------------------------------------------------
# 8. Energy Components
# ----------------------------------------------------------
echo "[8/8] Extracting energy components..."
echo "Potential" | ${GMX} energy -f ener.edr \
    -o ${OUTPUT_DIR}/${PREFIX}_potential.xvg
echo "Temperature" | ${GMX} energy -f ener.edr \
    -o ${OUTPUT_DIR}/${PREFIX}_temperature.xvg
echo "Pressure" | ${GMX} energy -f ener.edr \
    -o ${OUTPUT_DIR}/${PREFIX}_pressure.xvg
echo "Density" | ${GMX} energy -f ener.edr \
    -o ${OUTPUT_DIR}/${PREFIX}_density.xvg
echo "Volume" | ${GMX} energy -f ener.edr \
    -o ${OUTPUT_DIR}/${PREFIX}_volume.xvg
echo "Box-X Box-Y Box-Z" | ${GMX} energy -f ener.edr \
    -o ${OUTPUT_DIR}/${PREFIX}_box.xvg

# ----------------------------------------------------------
# Summary
# ----------------------------------------------------------
echo ""
echo "============================================"
echo "  Analysis Complete!"
echo "============================================"
echo "Results saved to: ${OUTPUT_DIR}/"
echo ""
echo "Output files:"
ls -1 ${OUTPUT_DIR}/
echo ""
echo "To visualize, use Grace (xmgrace) or gnuplot:"
echo "  xmgrace ${OUTPUT_DIR}/${PREFIX}_rmsd.xvg"
echo "  xmgrace ${OUTPUT_DIR}/${PREFIX}_rg.xvg"
echo "  xmgrace ${OUTPUT_DIR}/${PREFIX}_hbond_num.xvg"
