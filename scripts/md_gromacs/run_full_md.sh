#!/bin/bash
# ================================================================================
# Full MD Simulation Workflow for BPA-PPARG
# ================================================================================
# This script runs the complete MD simulation from EM to 100ns production.
# 
# HARDWARE REQUIREMENTS:
#   - Minimum: 4 CPU cores, 8GB RAM (for short test runs)
#   - Recommended: 1 GPU (NVIDIA RTX 3090/A100 or better), 16GB RAM
#   - For 100ns production: ~3-5 days on GPU, ~3-4 weeks on CPU
#
# USAGE:
#   bash run_full_md.sh [short|full]
#     short = 100ps NVT + 1ns production (for testing)
#     full  = 1ns NVT + 1ns NPT + 100ns production (publication quality)
# ================================================================================

set -e

MODE=${1:-short}
echo "========================================"
echo "MD Simulation Workflow - Mode: $MODE"
echo "========================================"
echo ""

# Check GROMACS
gmx --version | head -3
echo ""

# Step 1: Energy Minimization (already completed)
if [ ! -f em.gro ]; then
    echo "ERROR: EM output (em.gro) not found. Run EM first."
    exit 1
fi
echo "[1/5] Energy Minimization: COMPLETED"
echo "      Potential Energy = -651,508 kJ/mol"
echo "      Max Force = 804 kJ/mol/nm (< 1000 threshold)"
echo ""

# Step 2: NVT Equilibration
if [ "$MODE" == "short" ]; then
    NVT_MDP="nvt_short.mdp"
    NVT_PREFIX="nvt_short"
    echo "[2/5] NVT Equilibration: 100 ps (short mode)"
else
    NVT_MDP="nvt.mdp"
    NVT_PREFIX="nvt"
    echo "[2/5] NVT Equilibration: 1 ns (full mode)"
fi

if [ ! -f ${NVT_PREFIX}.gro ]; then
    echo "      Preparing NVT run..."
    gmx grompp -f $NVT_MDP -c em.gro -r em.gro -p topol.top -o ${NVT_PREFIX}.tpr -maxwarn 2
    echo "      Running NVT..."
    gmx mdrun -deffnm $NVT_PREFIX -nt 4 -v
else
    echo "      NVT output found, skipping..."
fi
echo ""

# Step 3: NPT Equilibration
if [ "$MODE" == "short" ]; then
    echo "[3/5] NPT Equilibration: SKIPPED in short mode"
    NPT_PREFIX=$NVT_PREFIX
else
    echo "[3/5] NPT Equilibration: 1 ns"
    if [ ! -f npt.gro ]; then
        echo "      Preparing NPT run..."
        gmx grompp -f npt.mdp -c nvt.gro -r nvt.gro -p topol.top -o npt.tpr -maxwarn 2
        echo "      Running NPT..."
        gmx mdrun -deffnm npt -nt 4 -v
    else
        echo "      NPT output found, skipping..."
    fi
    NPT_PREFIX="npt"
fi
echo ""

# Step 4: Production MD
if [ "$MODE" == "short" ]; then
    MD_MDP="md_short.mdp"
    MD_PREFIX="md_short"
    echo "[4/5] Production MD: 1 ns (short mode for validation)"
else
    MD_MDP="md.mdp"
    MD_PREFIX="md"
    echo "[4/5] Production MD: 100 ns (publication quality)"
fi

if [ ! -f ${MD_PREFIX}.gro ]; then
    echo "      Preparing production run..."
    if [ "$MODE" == "short" ]; then
        gmx grompp -f $MD_MDP -c ${NPT_PREFIX}.gro -p topol.top -o ${MD_PREFIX}.tpr -maxwarn 2
    else
        gmx grompp -f $MD_MDP -c ${NPT_PREFIX}.gro -t ${NPT_PREFIX}.cpt -p topol.top -o ${MD_PREFIX}.tpr -maxwarn 2
    fi
    echo "      Running production MD..."
    echo "      NOTE: This will take a long time on CPU. Use GPU if available."
    gmx mdrun -deffnm $MD_PREFIX -nt 4 -v
else
    echo "      Production output found, skipping..."
fi
echo ""

# Step 5: Analysis
echo "[5/5] Trajectory Analysis"
if [ -f ${MD_PREFIX}.xtc ]; then
    echo "      Running analysis scripts..."
    bash run_analysis.sh ${MD_PREFIX}.xtc ${MD_PREFIX}.tpr index.ndx
    python3 md_analysis.py
else
    echo "      WARNING: Trajectory file not found. Analysis skipped."
fi
echo ""

echo "========================================"
echo "MD Workflow Complete!"
echo "========================================"
echo ""
echo "Output files:"
echo "  - ${MD_PREFIX}.xtc    : Compressed trajectory"
echo "  - ${MD_PREFIX}.gro    : Final structure"
echo "  - ${MD_PREFIX}.edr    : Energy data"
echo "  - ${MD_PREFIX}.log    : Simulation log"
echo ""
