#!/bin/bash
# ================================================================================
# Automated MD Pipeline: NPT Resume → 10ns Production → Trajectory Analysis
# ================================================================================
# This script automatically runs the complete MD pipeline.
# It resumes NPT from checkpoint, runs 10ns production, and analyzes results.
#
# Usage: nohup bash auto_pipeline.sh > pipeline.log 2>&1 &
# Monitor: tail -f pipeline.log
# ================================================================================

set -e

WORKDIR="/workspace/results/md_simulation/run"
LOG_FILE="$WORKDIR/pipeline.log"
TIMESTAMP=$(date '+%Y-%m-%d %H:%M:%S')

echo "========================================" | tee -a $LOG_FILE
echo "MD Pipeline Started: $TIMESTAMP" | tee -a $LOG_FILE
echo "Working Directory: $WORKDIR" | tee -a $LOG_FILE
echo "========================================" | tee -a $LOG_FILE

cd $WORKDIR

# Ensure GROMACS is available
export PATH="/usr/bin:$PATH"
source /usr/share/gromacs/gromacs-env.sh 2>/dev/null || true

# ================================================================================
# STEP 1: Resume NPT Equilibration from checkpoint
# ================================================================================
echo "" | tee -a $LOG_FILE
echo "[STEP 1/3] NPT Equilibration (resume from checkpoint)" | tee -a $LOG_FILE
echo "-------------------------------------------" | tee -a $LOG_FILE

if [ -f npt.cpt ]; then
    # Check how far NPT got
    LAST_STEP=$(grep "Writing checkpoint" npt.log 2>/dev/null | tail -1 | grep -oP 'step \K\d+')
    TARGET_STEP=500000
    if [ -n "$LAST_STEP" ] && [ "$LAST_STEP" -ge "$TARGET_STEP" ]; then
        echo "NPT already completed (step $LAST_STEP). Skipping." | tee -a $LOG_FILE
    else
        echo "Resuming NPT from step $LAST_STEP / $TARGET_STEP" | tee -a $LOG_FILE
        echo "Estimated remaining time: ~9 hours" | tee -a $LOG_FILE
        
        NPT_START=$(date +%s)
        gmx mdrun -deffnm npt -nt 3 -pin on -v 2>&1 | tee -a $LOG_FILE
        NPT_END=$(date +%s)
        NPT_TIME=$(( (NPT_END - NPT_START) / 60 ))
        echo "NPT completed in $NPT_TIME minutes" | tee -a $LOG_FILE
        
        # Verify NPT completion
        if [ -f npt.gro ]; then
            echo "NPT output: npt.gro ($(wc -l < npt.gro) lines)" | tee -a $LOG_FILE
        else
            echo "ERROR: NPT did not produce npt.gro!" | tee -a $LOG_FILE
            exit 1
        fi
    fi
else
    echo "ERROR: No NPT checkpoint found. Run NVT first." | tee -a $LOG_FILE
    exit 1
fi

# ================================================================================
# STEP 2: 10ns Production MD
# ================================================================================
echo "" | tee -a $LOG_FILE
echo "[STEP 2/3] 10ns Production MD" | tee -a $LOG_FILE
echo "-------------------------------------------" | tee -a $LOG_FILE

if [ -f md_10ns.xtc ] && [ -f md_10ns.gro ]; then
    echo "10ns production already completed. Skipping." | tee -a $LOG_FILE
else
    echo "Preparing 10ns production run..." | tee -a $LOG_FILE
    gmx grompp -f md_10ns_fast.mdp -c npt.gro -t npt.cpt -p topol.top -o md_10ns.tpr -maxwarn 2 2>&1 | tee -a $LOG_FILE
    
    echo "Starting 10ns production MD..." | tee -a $LOG_FILE
    echo "Estimated time: ~4.3 days" | tee -a $LOG_FILE
    
    MD_START=$(date +%s)
    gmx mdrun -deffnm md_10ns -nt 3 -pin on -v 2>&1 | tee -a $LOG_FILE
    MD_END=$(date +%s)
    MD_TIME=$(( (MD_END - MD_START) / 3600 ))
    echo "10ns production completed in $MD_TIME hours" | tee -a $LOG_FILE
    
    # Verify
    if [ -f md_10ns.gro ] && [ -f md_10ns.xtc ]; then
        echo "Production output: md_10ns.gro, md_10ns.xtc" | tee -a $LOG_FILE
    else
        echo "ERROR: Production did not complete!" | tee -a $LOG_FILE
        exit 1
    fi
fi

# ================================================================================
# STEP 3: Trajectory Analysis
# ================================================================================
echo "" | tee -a $LOG_FILE
echo "[STEP 3/3] Trajectory Analysis (RMSD/Rg/RMSF)" | tee -a $LOG_FILE
echo "-------------------------------------------" | tee -a $LOG_FILE

# Create index file if not exists
if [ ! -f index.ndx ]; then
    echo "q" | gmx make_ndx -f md_10ns.tpr -o index.ndx 2>&1 | tail -3 | tee -a $LOG_FILE
fi

# 3a. RMSD Analysis
echo "Running RMSD analysis..." | tee -a $LOG_FILE
echo "Protein" | echo "Protein" | gmx rms -s md_10ns.tpr -f md_10ns.xtc -o rmsd.xvg -n index.ndx 2>&1 | tail -5 | tee -a $LOG_FILE

# 3b. Radius of Gyration
echo "Running Rg analysis..." | tee -a $LOG_FILE
echo "Protein" | gmx gyrate -s md_10ns.tpr -f md_10ns.xtc -o rg.xvg 2>&1 | tail -5 | tee -a $LOG_FILE

# 3c. RMSF Analysis
echo "Running RMSF analysis..." | tee -a $LOG_FILE
echo "C-alpha" | echo "C-alpha" | gmx rmsf -s md_10ns.tpr -f md_10ns.xtc -o rmsf.xvg -res 2>&1 | tail -5 | tee -a $LOG_FILE

# 3d. Secondary Structure
echo "Running secondary structure analysis..." | tee -a $LOG_FILE
gmx do_dssp -f md_10ns.xtc -s md_10ns.tpr -o ss.xpm -sc ss_count.xvg 2>&1 | tail -5 | tee -a $LOG_FILE

# 3e. Convert XVG to CSV for plotting
python3 << 'PYEOF'
import os
workdir = "/workspace/results/md_simulation/run"

def xvg_to_csv(xvg_file, csv_file):
    """Convert GROMACS XVG to CSV"""
    if not os.path.exists(xvg_file):
        print(f"WARNING: {xvg_file} not found")
        return
    with open(xvg_file) as f:
        lines = f.readlines()
    data = []
    for line in lines:
        if not line.startswith(('#', '@')) and line.strip():
            parts = line.split()
            data.append(','.join(parts))
    with open(csv_file, 'w') as f:
        f.write('\n'.join(data))
    print(f"  Converted {xvg_file} -> {csv_file} ({len(data)} rows)")

xvg_to_csv(f'{workdir}/rmsd.xvg', f'{workdir}/rmsd.csv')
xvg_to_csv(f'{workdir}/rg.xvg', f'{workdir}/rg.csv')
xvg_to_csv(f'{workdir}/rmsf.xvg', f'{workdir}/rmsf.csv')

# Generate summary statistics
import numpy as np

for name in ['rmsd', 'rg']:
    csv_file = f'{workdir}/{name}.csv'
    if os.path.exists(csv_file):
        data = np.loadtxt(csv_file, delimiter=',')
        if data.ndim == 1:
            data = data.reshape(-1, 1)
        time_ps = data[:, 0]
        values = data[:, 1]
        print(f"\n{name.upper()} Summary:")
        print(f"  Time range: {time_ps[0]:.0f} - {time_ps[-1]:.0f} ps ({time_ps[-1]/1000:.1f} ns)")
        print(f"  Mean: {values.mean():.3f} nm")
        print(f"  Std: {values.std():.3f} nm")
        print(f"  Min: {values.min():.3f} nm")
        print(f"  Max: {values.max():.3f} nm")
        # Check convergence (last 20% vs overall)
        n20 = int(len(values) * 0.8)
        mean_last20 = values[n20:].mean()
        mean_all = values.mean()
        print(f"  Last 20% mean: {mean_last20:.3f} nm")
        print(f"  Convergence: {abs(mean_last20 - mean_all)/mean_all*100:.1f}% deviation")

print("\nAll analysis complete!")
PYEOF

# ================================================================================
# FINAL SUMMARY
# ================================================================================
echo "" | tee -a $LOG_FILE
echo "========================================" | tee -a $LOG_FILE
echo "MD Pipeline Complete!" | tee -a $LOG_FILE
echo "Timestamp: $(date '+%Y-%m-%d %H:%M:%S')" | tee -a $LOG_FILE
echo "========================================" | tee -a $LOG_FILE
echo "" | tee -a $LOG_FILE
echo "Output files:" | tee -a $LOG_FILE
echo "  Trajectory: md_10ns.xtc" | tee -a $LOG_FILE
echo "  Structure:  md_10ns.gro" | tee -a $LOG_FILE
echo "  RMSD:       rmsd.csv / rmsd.xvg" | tee -a $LOG_FILE
echo "  Rg:         rg.csv / rg.xvg" | tee -a $LOG_FILE
echo "  RMSF:       rmsf.csv / rmsf.xvg" | tee -a $LOG_FILE
echo "  SS:         ss.xpm / ss_count.xvg" | tee -a $LOG_FILE
echo "  Log:        pipeline.log" | tee -a $LOG_FILE
echo "" | tee -a $LOG_FILE
