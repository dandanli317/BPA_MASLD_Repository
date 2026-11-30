#!/bin/bash
# ================================================================================
# Robust MD Resume Script - Handles environment resets automatically
# ================================================================================
# This script checks if GROMACS is installed, installs if needed,
# then resumes NPT from the latest checkpoint and continues to 10ns production.
#
# Usage: bash resume_and_run.sh
# ================================================================================

set -e
WORKDIR="/workspace/results/md_simulation/run"
cd $WORKDIR

echo "========================================"
echo "MD Resume Script - $(date)"
echo "========================================"

# Step 1: Ensure GROMACS is available
echo ""
echo "[1/5] Checking GROMACS..."
if ! command -v gmx &> /dev/null; then
    echo "  GROMACS not found. Installing..."
    apt-get update -qq
    apt-get install -y -qq gromacs
    echo "  GROMACS installed."
else
    echo "  GROMACS found: $(gmx --version | head -1)"
fi

# Step 2: Check current NPT status
echo ""
echo "[2/5] Checking NPT status..."
if [ -f npt.gro ] && [ -f npt.cpt ]; then
    # Check if NPT completed (target: 500000 steps)
    LAST_CPT=$(grep "Writing checkpoint" npt.log 2>/dev/null | tail -1 | grep -oP 'step \K\d+' || echo "0")
    if [ "$LAST_CPT" -ge "500000" ] || [ -f npt.gro ]; then
        echo "  NPT appears complete (last checkpoint: step $LAST_CPT)"
        NPT_DONE=1
    else
        echo "  NPT incomplete (last checkpoint: step $LAST_CPT / 500000)"
        NPT_DONE=0
    fi
else
    echo "  NPT files missing!"
    NPT_DONE=0
fi

# Step 3: Resume/Run NPT
echo ""
echo "[3/5] Running NPT equilibration..."
if [ "$NPT_DONE" -eq 0 ]; then
    if [ -f npt.cpt ]; then
        echo "  Resuming NPT from checkpoint..."
        gmx mdrun -deffnm npt -nt 3 -pin on -v
    else
        echo "  ERROR: No NPT checkpoint found. Cannot resume."
        exit 1
    fi
else
    echo "  NPT already complete. Skipping."
fi

# Step 4: Run 10ns Production MD
echo ""
echo "[4/5] Running 10ns production MD..."
if [ ! -f md_10ns.gro ] || [ ! -f md_10ns.xtc ]; then
    echo "  Preparing 10ns production TPR..."
    gmx grompp -f md_10ns_fast.mdp -c npt.gro -t npt.cpt -p topol.top -o md_10ns.tpr -maxwarn 2
    echo "  Starting 10ns production..."
    gmx mdrun -deffnm md_10ns -nt 3 -pin on -v
else
    echo "  10ns production already complete. Skipping."
fi

# Step 5: Trajectory Analysis
echo ""
echo "[5/5] Running trajectory analysis..."
if [ -f md_10ns.xtc ] && [ -f md_10ns.tpr ]; then
    # Create index if needed
    if [ ! -f index.ndx ]; then
        echo "q" | gmx make_ndx -f md_10ns.tpr -o index.ndx
    fi
    
    # RMSD
    echo "  RMSD..."
    echo "Protein" | echo "Protein" | gmx rms -s md_10ns.tpr -f md_10ns.xtc -o rmsd.xvg -n index.ndx || true
    
    # Rg
    echo "  Rg..."
    echo "Protein" | gmx gyrate -s md_10ns.tpr -f md_10ns.xtc -o rg.xvg || true
    
    # RMSF
    echo "  RMSF..."
    echo "C-alpha" | echo "C-alpha" | gmx rmsf -s md_10ns.tpr -f md_10ns.xtc -o rmsf.xvg -res || true
    
    # Convert to CSV
    python3 << 'PYEOF'
import os, numpy as np
wd = "/workspace/results/md_simulation/run"

def xvg_to_csv(xvg, csv):
    if not os.path.exists(xvg): return
    with open(xvg) as f: lines = f.readlines()
    data = [','.join(l.split()) for l in lines if not l.startswith(('#','@')) and l.strip()]
    with open(csv, 'w') as f: f.write('\n'.join(data))
    print(f"  Converted {xvg} -> {csv}")

xvg_to_csv(f'{wd}/rmsd.xvg', f'{wd}/rmsd.csv')
xvg_to_csv(f'{wd}/rg.xvg', f'{wd}/rg.csv')
xvg_to_csv(f'{wd}/rmsf.xvg', f'{wd}/rmsf.csv')

for name in ['rmsd', 'rg']:
    csv = f'{wd}/{name}.csv'
    if os.path.exists(csv):
        data = np.loadtxt(csv, delimiter=',')
        if data.ndim == 1: data = data.reshape(-1, 1)
        t, v = data[:,0], data[:,1]
        print(f"\n{name.upper()}: mean={v.mean():.3f}nm, std={v.std():.3f}nm, range={t[0]:.0f}-{t[-1]:.0f}ps")
PYEOF
else
    echo "  WARNING: No trajectory found for analysis."
fi

echo ""
echo "========================================"
echo "Resume script complete: $(date)"
echo "========================================"
