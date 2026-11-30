#!/bin/bash
# ================================================================================
# 50ns MD Auto-Resume Pipeline
# Handles environment resets, auto-installs GROMACS, resumes from checkpoint
# After 50ns production: runs RMSD/Rg/RMSF analysis
# ================================================================================
set -e
WORKDIR="/workspace/results/md_simulation/run"
cd $WORKDIR

echo "========================================"
echo "50ns MD Pipeline - $(date '+%Y-%m-%d %H:%M:%S')"
echo "========================================"

# Step 1: Ensure GROMACS
echo "[1/4] Checking GROMACS..."
if ! command -v gmx &> /dev/null; then
    echo "  Installing GROMACS..."
    apt-get update -qq && apt-get install -y -qq gromacs
fi
echo "  GROMACS: $(gmx --version | head -1)"

# Step 2: Check 50ns status
echo "[2/4] Checking 50ns production status..."
MD_DONE=0
TARGET=25000000
if [ -f md_50ns.cpt ]; then
    LAST=$(grep "Writing checkpoint" md_50ns.log 2>/dev/null | tail -1 | grep -oP 'step \K\d+' || echo "0")
    echo "  Last checkpoint: step $LAST / $TARGET ($(echo "scale=1; $LAST*100/$TARGET" | bc)%)"
    if [ "$LAST" -ge "$TARGET" ]; then
        MD_DONE=1
    fi
else
    echo "  No checkpoint yet. Starting fresh."
    LAST=0
fi

# Step 3: Run 50ns production
echo "[3/4] Running 50ns production MD..."
if [ "$MD_DONE" -eq 0 ]; then
    echo "  Starting mdrun (2.4 ns/day estimated, ~21 days total)..."
    gmx mdrun -deffnm md_50ns -nt 2 -pin on -v 2>&1
    echo "  mdrun exited."
else
    echo "  50ns already complete. Skipping."
fi

# Step 4: Analysis
echo "[4/4] Running trajectory analysis..."
if [ -f md_50ns.xtc ] && [ -f md_50ns.tpr ]; then
    # RMSD
    echo "  Computing RMSD..."
    echo "Protein" | echo "Protein" | gmx rms -s md_50ns.tpr -f md_50ns.xtc -o rmsd_50ns.xvg -n index.ndx 2>/dev/null || true
    
    # Rg
    echo "  Computing Rg..."
    echo "Protein" | gmx gyrate -s md_50ns.tpr -f md_50ns.xtc -o rg_50ns.xvg 2>/dev/null || true
    
    # RMSF
    echo "  Computing RMSF..."
    echo "C-alpha" | echo "C-alpha" | gmx rmsf -s md_50ns.tpr -f md_50ns.xtc -o rmsf_50ns.xvg -res 2>/dev/null || true
    
    # Convert to CSV
    python3 << 'PYEOF'
import os, numpy as np
wd = "/workspace/results/md_simulation/run"
for name in ['rmsd_50ns', 'rg_50ns', 'rmsf_50ns']:
    xvg = f'{wd}/{name}.xvg'
    csv = f'{wd}/{name}.csv'
    if not os.path.exists(xvg): 
        print(f"  WARNING: {xvg} not found")
        continue
    with open(xvg) as f: lines = f.readlines()
    data = [','.join(l.split()) for l in lines if not l.startswith(('#','@')) and l.strip()]
    with open(csv, 'w') as f: f.write('\n'.join(data))
    print(f"  {name}.csv: {len(data)} rows")

# Summary
for name in ['rmsd_50ns', 'rg_50ns']:
    csv = f'{wd}/{name}.csv'
    if os.path.exists(csv):
        d = np.loadtxt(csv, delimiter=',')
        if d.ndim == 1: d = d.reshape(-1, 1)
        t, v = d[:,0], d[:,1]
        print(f"\n{name}: mean={v.mean():.3f}, std={v.std():.3f}, range={t[0]:.0f}-{t[-1]:.0f}ps ({t[-1]/1000:.1f}ns)")
PYEOF
    
    echo "  Analysis complete!"
else
    echo "  WARNING: No trajectory found for analysis."
fi

echo "========================================"
echo "Pipeline finished: $(date '+%Y-%m-%d %H:%M:%S')"
echo "========================================"