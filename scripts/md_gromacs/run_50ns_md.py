#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
run_50ns_md.py — BPA-PPARG 50ns MD本地运行脚本
==================================================
Purpose : 在本地GPU工作站上运行BPA-PPARG复合物的50ns分子动力学模拟，
          从checkpoint断点续跑，完成后自动进行RMSD/Rg/RMSF分析。

Prerequisites:
  - GROMACS 2020+ (gmx 命令可用)
  - Python 3.6+ (numpy)
  - md_50ns.tpr, md_50ns.cpt (或 md_50ns_prev.cpt) 文件
  - md_50ns.mdp 参数文件

Usage:
  python3 run_50ns_md.py                    # 自动检测checkpoint并续跑
  python3 run_50ns_md.py --fresh             # 从头开始（忽略checkpoint）
  python3 run_50ns_md.py --analyze-only      # 仅分析已有轨迹
  python3 run_50ns_md.py --gpu 0             # 指定GPU设备

Author : BPA-MASLD Project
Date   : 2026-07-13
"""

import os
import sys
import subprocess
import argparse
import time
import shutil
import re
from datetime import datetime

# ============================================================
# Configuration
# ============================================================
WORKDIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_DEFNM = "md_50ns"
TARGET_STEPS = 25000000  # 50ns at 2fs timestep
SIMULATION_NAME = "BPA-PPARG 50ns Production MD"

# ============================================================
# Utility Functions
# ============================================================

def run_cmd(cmd, cwd=None, check=True):
    """Run a shell command and return stdout."""
    print(f"  [CMD] {cmd}")
    result = subprocess.run(cmd, shell=True, cwd=cwd or WORKDIR,
                            capture_output=True, text=True)
    if check and result.returncode != 0:
        print(f"  [ERR] Command failed (exit={result.returncode}):")
        print(f"  {result.stderr[-500:]}")
        return None
    return result.stdout.strip()


def get_last_step(logfile):
    """Extract the last checkpoint step from a GROMACS log file."""
    if not os.path.exists(logfile):
        return 0
    try:
        with open(logfile, 'r') as f:
            content = f.read()
        # Pattern: "Writing checkpoint, step XXXX"
        matches = re.findall(r'Writing checkpoint.*?step\s+(\d+)', content)
        if matches:
            return int(matches[-1])
    except Exception:
        pass
    return 0


def run_50ns_production(fresh=False, gpu_id=None):
    """
    Run 50ns production MD with auto-resume from checkpoint.

    Parameters
    ----------
    fresh : bool
        If True, ignore existing checkpoint and start from scratch.
    gpu_id : int or None
        GPU device ID for mdrun.
    """
    tpr_file = os.path.join(WORKDIR, f"{DEFAULT_DEFNM}.tpr")
    cpt_file = os.path.join(WORKDIR, f"{DEFAULT_DEFNM}.cpt")
    prev_cpt = os.path.join(WORKDIR, f"{DEFAULT_DEFNM}_prev.cpt")
    log_file = os.path.join(WORKDIR, f"{DEFAULT_DEFNM}.log")

    # Check TPR exists
    if not os.path.exists(tpr_file):
        print(f"ERROR: {tpr_file} not found. Run grompp first:")
        print(f"  gmx grompp -f {DEFAULT_DEFNM}.mdp -c npt.gro -t npt.cpt "
              f"-p topol.top -o {DEFAULT_DEFNM}.tpr -maxwarn 2")
        return False

    # Check current progress
    last_step = get_last_step(log_file)
    progress_pct = (last_step / TARGET_STEPS) * 100 if TARGET_STEPS > 0 else 0
    print(f"\n{'='*60}")
    print(f"  {SIMULATION_NAME}")
    print(f"{'='*60}")
    print(f"  Target steps : {TARGET_STEPS:,} (50 ns at 2 fs)")
    print(f"  Completed    : {last_step:,} ({progress_pct:.1f}%)")
    print(f"  Remaining    : {TARGET_STEPS - last_step:,} steps")

    if last_step >= TARGET_STEPS and not fresh:
        print(f"\n  ✓ 50ns production already complete!")
        return True

    # Build mdrun command
    mdrun_cmd = f"gmx mdrun -deffnm {DEFAULT_DEFNM}"

    if gpu_id is not None:
        mdrun_cmd += f" -gpu_id {gpu_id}"
    elif shutil.which('nvidia-smi'):
        # Auto-detect GPU
        mdrun_cmd += " -gpu_id 0"
        print("  GPU detected: using GPU acceleration")

    # Resume from checkpoint
    if not fresh and os.path.exists(cpt_file):
        mdrun_cmd += f" -cpi {DEFAULT_DEFNM}.cpt"
        print(f"  Mode: RESUME from checkpoint")

    # For CPU fallback
    if not shutil.which('nvidia-smi'):
        mdrun_cmd += " -nt 4 -pin on"
        print("  Mode: CPU-only (4 threads)")

    mdrun_cmd += " -v"

    print(f"\n  Starting mdrun...")
    print(f"  Command: {mdrun_cmd}")
    print(f"  Start time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    start_time = time.time()

    # Run mdrun (this is blocking)
    result = subprocess.run(mdrun_cmd, shell=True, cwd=WORKDIR)

    elapsed = time.time() - start_time
    elapsed_h = elapsed / 3600
    print(f"\n  mdrun completed in {elapsed_h:.1f} hours ({elapsed:.0f} seconds)")

    if result.returncode != 0:
        print(f"  ERROR: mdrun failed with exit code {result.returncode}")
        return False

    return True


def create_index():
    """Create GROMACS index file if not exists."""
    index_file = os.path.join(WORKDIR, "index.ndx")
    tpr_file = os.path.join(WORKDIR, f"{DEFAULT_DEFNM}.tpr")

    if os.path.exists(index_file):
        print("  index.ndx already exists, skipping.")
        return True

    if not os.path.exists(tpr_file):
        print(f"  WARNING: {tpr_file} not found, cannot create index.")
        return False

    print("  Creating index file...")
    result = run_cmd(f"echo 'q' | gmx make_ndx -f {DEFAULT_DEFNM}.tpr -o index.ndx")
    return os.path.exists(index_file)


def run_trajectory_analysis():
    """
    Run GROMACS trajectory analysis (RMSD, Rg, RMSF) and convert to CSV.
    """
    xtc_file = os.path.join(WORKDIR, f"{DEFAULT_DEFNM}.xtc")
    tpr_file = os.path.join(WORKDIR, f"{DEFAULT_DEFNM}.tpr")
    ndx_file = os.path.join(WORKDIR, "index.ndx")

    if not os.path.exists(xtc_file):
        print(f"  ERROR: {xtc_file} not found. Cannot run analysis.")
        return False
    if not os.path.exists(tpr_file):
        print(f"  ERROR: {tpr_file} not found. Cannot run analysis.")
        return False

    print(f"\n{'='*60}")
    print(f"  Trajectory Analysis: {SIMULATION_NAME}")
    print(f"{'='*60}")

    # Ensure index file
    create_index()

    # 1. RMSD
    print("\n  [1/3] Computing RMSD...")
    if os.path.exists(ndx_file):
        run_cmd(f"printf 'Protein\\nProtein\\n' | gmx rms -s {DEFAULT_DEFNM}.tpr "
                f"-f {DEFAULT_DEFNM}.xtc -o rmsd_50ns.xvg -n index.ndx", check=False)
    else:
        run_cmd(f"printf 'Protein\\nProtein\\n' | gmx rms -s {DEFAULT_DEFNM}.tpr "
                f"-f {DEFAULT_DEFNM}.xtc -o rmsd_50ns.xvg", check=False)

    # 2. Radius of Gyration
    print("  [2/3] Computing Radius of Gyration...")
    run_cmd(f"printf 'Protein\\n' | gmx gyrate -s {DEFAULT_DEFNM}.tpr "
            f"-f {DEFAULT_DEFNM}.xtc -o rg_50ns.xvg", check=False)

    # 3. RMSF
    print("  [3/3] Computing RMSF...")
    if os.path.exists(ndx_file):
        run_cmd(f"printf 'C-alpha\\nC-alpha\\n' | gmx rmsf -s {DEFAULT_DEFNM}.tpr "
                f"-f {DEFAULT_DEFNM}.xtc -o rmsf_50ns.xvg -res -n index.ndx", check=False)
    else:
        run_cmd(f"printf 'C-alpha\\nC-alpha\\n' | gmx rmsf -s {DEFAULT_DEFNM}.tpr "
                f"-f {DEFAULT_DEFNM}.xtc -o rmsf_50ns.xvg -res", check=False)

    # 4. Convert XVG to CSV
    print("\n  Converting XVG to CSV...")
    xvg_to_csv_all()

    # 5. Print summary
    print_summary()

    return True


def xvg_to_csv(xvg_file, csv_file):
    """Convert a single GROMACS XVG file to CSV."""
    if not os.path.exists(xvg_file):
        print(f"    WARNING: {xvg_file} not found")
        return
    with open(xvg_file, 'r') as f:
        lines = f.readlines()
    data = []
    for line in lines:
        stripped = line.strip()
        if stripped and not stripped.startswith('#') and not stripped.startswith('@'):
            data.append(','.join(stripped.split()))
    with open(csv_file, 'w') as f:
        f.write('\n'.join(data))
    print(f"    {os.path.basename(xvg_file)} -> {os.path.basename(csv_file)} "
          f"({len(data)} rows)")


def xvg_to_csv_all():
    """Convert all XVG files to CSV."""
    for name in ['rmsd_50ns', 'rg_50ns', 'rmsf_50ns']:
        xvg_to_csv(os.path.join(WORKDIR, f'{name}.xvg'),
                   os.path.join(WORKDIR, f'{name}.csv'))


def print_summary():
    """Print summary statistics from CSV files."""
    try:
        import numpy as np
    except ImportError:
        print("\n  [SKIP] numpy not installed, cannot compute statistics.")
        print("  Install: pip install numpy")
        return

    print(f"\n{'='*60}")
    print(f"  Summary Statistics")
    print(f"{'='*60}")

    for name in ['rmsd_50ns', 'rg_50ns']:
        csv_file = os.path.join(WORKDIR, f'{name}.csv')
        if not os.path.exists(csv_file):
            continue
        try:
            data = np.loadtxt(csv_file, delimiter=',')
            if data.ndim == 1:
                data = data.reshape(-1, 1)
            time_ps = data[:, 0]
            values = data[:, 1]

            # Exclude first 10% as equilibration
            n_equil = len(values) // 10
            equil_values = values[n_equil:] if n_equil > 0 else values

            print(f"\n  {name.upper()}:")
            print(f"    Time range  : {time_ps[0]:.0f} - {time_ps[-1]:.0f} ps "
                  f"({time_ps[-1]/1000:.1f} ns)")
            print(f"    Mean (all)  : {values.mean():.4f} nm")
            print(f"    Mean (equil): {equil_values.mean():.4f} nm")
            print(f"    Std (equil) : {equil_values.std():.4f} nm")
            print(f"    Min / Max   : {values.min():.4f} / {values.max():.4f} nm")

            # Convergence check
            n20 = int(len(values) * 0.8)
            if n20 > 0 and n20 < len(values):
                mean_last20 = values[n20:].mean()
                mean_all = values.mean()
                if mean_all != 0:
                    deviation = abs(mean_last20 - mean_all) / abs(mean_all) * 100
                    print(f"    Convergence  : last 20% deviates {deviation:.1f}% from overall mean")
        except Exception as e:
            print(f"    Error reading {csv_file}: {e}")


def make_fresh_50ns_tpr(prev_npt_gro="npt.gro", prev_npt_cpt="npt.cpt"):
    """
    Generate a fresh md_50ns.tpr from NPT output using md_50ns.mdp.

    Parameters
    ----------
    prev_npt_gro : str
        Path to NPT output .gro file.
    prev_npt_cpt : str
        Path to NPT checkpoint file.
    """
    gro_file = os.path.join(WORKDIR, prev_npt_gro)
    cpt_file = os.path.join(WORKDIR, prev_npt_cpt)
    mdp_file = os.path.join(WORKDIR, f"{DEFAULT_DEFNM}.mdp")

    if not os.path.exists(gro_file):
        print(f"ERROR: {gro_file} not found.")
        return False
    if not os.path.exists(mdp_file):
        print(f"ERROR: {mdp_file} not found.")
        return False

    print(f"\n  Generating fresh {DEFAULT_DEFNM}.tpr...")
    cmd = (f"gmx grompp -f {DEFAULT_DEFNM}.mdp -c {prev_npt_gro} "
           f"-t {prev_npt_cpt} -p topol.top -o {DEFAULT_DEFNM}.tpr -maxwarn 2")
    result = run_cmd(cmd)
    return os.path.exists(os.path.join(WORKDIR, f"{DEFAULT_DEFNM}.tpr"))


# ============================================================
# Main Pipeline
# ============================================================

def main():
    parser = argparse.ArgumentParser(
        description="BPA-PPARG 50ns MD Local Runner",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python3 run_50ns_md.py                     # Auto-resume from checkpoint
  python3 run_50ns_md.py --fresh              # Start fresh 50ns run
  python3 run_50ns_md.py --analyze-only       # Only analyze existing trajectory
  python3 run_50ns_md.py --gpu 0 --fresh      # Fresh run on GPU 0
  python3 run_50ns_md.py --make-tpr           # Only generate md_50ns.tpr
        """
    )
    parser.add_argument('--fresh', action='store_true',
                        help='Ignore existing checkpoint and start from scratch')
    parser.add_argument('--analyze-only', action='store_true',
                        help='Only run trajectory analysis (skip MD)')
    parser.add_argument('--make-tpr', action='store_true',
                        help='Only generate md_50ns.tpr from NPT checkpoint')
    parser.add_argument('--gpu', type=int, default=None,
                        help='GPU device ID (default: auto-detect)')
    parser.add_argument('--deffnm', type=str, default=DEFAULT_DEFNM,
                        help=f'GROMACS deffnm prefix (default: {DEFAULT_DEFNM})')

    args = parser.parse_args()

    global DEFAULT_DEFNM
    DEFAULT_DEFNM = args.deffnm

    print("=" * 60)
    print(f"  BPA-PPARG 50ns MD — Local Runner")
    print(f"  Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"  Working directory: {WORKDIR}")
    print("=" * 60)

    # Check GROMACS
    gmx_version = run_cmd("gmx --version 2>/dev/null | head -1", check=False)
    if not gmx_version:
        print("\nERROR: GROMACS (gmx) not found in PATH.")
        print("Install GROMACS:")
        print("  Ubuntu/Debian: sudo apt-get install gromacs")
        print("  Conda: conda install -c conda-forge gromacs")
        print("  Source: https://www.gromacs.org/")
        sys.exit(1)
    print(f"\n  GROMACS: {gmx_version}")

    # Check GPU
    if shutil.which('nvidia-smi'):
        gpu_info = run_cmd("nvidia-smi --query-gpu=name --format=csv,noheader | head -1", check=False)
        if gpu_info:
            print(f"  GPU: {gpu_info}")

    # --- Action: make-tpr only ---
    if args.make_tpr:
        success = make_fresh_50ns_tpr()
        if success:
            print(f"\n✓ {DEFAULT_DEFNM}.tpr generated successfully.")
        sys.exit(0 if success else 1)

    # --- Action: analyze only ---
    if args.analyze_only:
        success = run_trajectory_analysis()
        if success:
            print(f"\n✓ Analysis complete. Results in: {WORKDIR}")
        sys.exit(0 if success else 1)

    # --- Action: full pipeline ---
    # Step 1: Generate TPR if needed
    tpr_file = os.path.join(WORKDIR, f"{DEFAULT_DEFNM}.tpr")
    if not os.path.exists(tpr_file) or args.fresh:
        print("\n  TPR file not found, generating from NPT checkpoint...")
        if not make_fresh_50ns_tpr():
            print("ERROR: Failed to generate TPR file.")
            sys.exit(1)

    # Step 2: Run 50ns production
    md_success = run_50ns_production(fresh=args.fresh, gpu_id=args.gpu)
    if not md_success:
        print("\nERROR: Production MD failed or was interrupted.")
        print("Re-run this script to resume from checkpoint.")
        sys.exit(1)

    # Step 3: Trajectory analysis
    run_trajectory_analysis()

    print(f"\n{'='*60}")
    print(f"  Pipeline Complete!")
    print(f"  Finished: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*60}")
    print(f"\n  Output files:")
    for f in ['md_50ns.xtc', 'md_50ns.gro', 'md_50ns.cpt', 'md_50ns.edr',
              'rmsd_50ns.csv', 'rg_50ns.csv', 'rmsf_50ns.csv',
              'rmsd_50ns.xvg', 'rg_50ns.xvg', 'rmsf_50ns.xvg']:
        path = os.path.join(WORKDIR, f)
        if os.path.exists(path):
            size = os.path.getsize(path)
            if size > 1e9:
                size_str = f"{size/1e9:.1f} GB"
            elif size > 1e6:
                size_str = f"{size/1e6:.1f} MB"
            else:
                size_str = f"{size/1024:.1f} KB"
            print(f"    {f:<25s} ({size_str})")
    print()


if __name__ == '__main__':
    main()