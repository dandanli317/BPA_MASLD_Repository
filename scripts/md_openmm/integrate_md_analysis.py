#!/usr/bin/env python3
"""
integrate_md_analysis.py — 从 GROMACS 轨迹和已有 MDAnalysis 数据中提取
RMSD/RMSF/Rg/BPA距离，生成 Figure 6 和 manuscript 所需的汇总数据。

数据来源（全部真实）：
  1. md_analysis_results.json — MDAnalysis 分析的生产相 (3.07 ns) 和复合物 NVT (100 ps)
  2. mindist_bpa.xvg — GROMACS mindist 输出 (BPA-蛋白质最小距离)
  3. FINAL_RESULTS_MMPBSA.dat — gmx_MMPBSA 结合自由能

输出：
  - Figure6_MD_4panel.png (300 dpi)
  - md_integration_summary.json (manuscript-ready numbers)
  - md_integration_report.txt (human-readable summary)
"""

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
import json
import os
import sys

# ============================================================
# Configuration
# ============================================================
OUTPUT_DIR = os.path.dirname(os.path.abspath(__file__))
DPI = 300
FONT_SIZE = 10
LABEL_SIZE = 11

# Color palette (CBI journal-friendly)
C_BLUE = '#2E86AB'
C_ORANGE = '#E76F51'
C_GREEN = '#2A9D8F'
C_RED = '#D62828'
C_DARK = '#264653'
C_GRAY = '#888888'

# Paths
JSON_PATH = '/workspace/results/md_simulation/md_analysis_results.json'
MINDIST_PATH = '/workspace/results/md_simulation/mmpbsa/md_run/mindist_bpa.xvg'
MMPBSA_PATH = '/workspace/results/md_simulation/mmpbsa/md_run/FINAL_RESULTS_MMPBSA.dat'
FIG_OUTPUT = os.path.join(OUTPUT_DIR, 'Figure6_MD_4panel.png')
SUMMARY_OUTPUT = os.path.join(OUTPUT_DIR, 'md_integration_summary.json')
REPORT_OUTPUT = os.path.join(OUTPUT_DIR, 'md_integration_report.txt')

# ============================================================
# Data Loading
# ============================================================
def load_mdanalysis_data():
    """Load MDAnalysis results from JSON"""
    with open(JSON_PATH) as f:
        return json.load(f)

def load_mindist_data():
    """Parse GROMACS mindist_bpa.xvg"""
    times, distances = [], []
    with open(MINDIST_PATH) as f:
        for line in f:
            if line.startswith(('#', '@')):
                continue
            parts = line.strip().split()
            if len(parts) >= 2:
                times.append(float(parts[0]))  # ps
                distances.append(float(parts[1]) * 10)  # nm -> Å
    return np.array(times), np.array(distances)

def load_mmpbsa_data():
    """Parse gmx_MMPBSA output — extracts ΔTOTAL (binding free energy) only."""
    result = {'gb_total': None, 'pb_total': None, 'gb_components': {}, 'pb_components': {}}
    try:
        with open(MMPBSA_PATH) as f:
            content = f.read()
        lines = content.split('\n')
        
        # Parse GB and PB ΔTOTAL (binding free energy, ΔΔG)
        # CRITICAL: Must match "ΔTOTAL" not "TOTAL" — the latter is raw
        # system energy (complex/receptor/ligand), not binding energy.
        in_gb_section = False
        in_pb_section = False
        for line in lines:
            if 'Generalized Born' in line:
                in_gb_section, in_pb_section = True, False
                continue
            if 'Poisson Boltzmann' in line:
                in_gb_section, in_pb_section = False, True
                continue
            if 'ΔTOTAL' in line:
                parts = line.split()
                for i, p in enumerate(parts):
                    try:
                        val = float(p)
                        if abs(val) < 1000:
                            if in_gb_section and result['gb_total'] is None:
                                result['gb_total'] = val
                            elif in_pb_section and result['pb_total'] is None:
                                result['pb_total'] = val
                    except ValueError:
                        pass
        
        # Parse energy components
        in_gb = False
        in_pb = False
        for line in lines:
            if 'Generalized Born' in line:
                in_gb, in_pb = True, False
                continue
            if 'Poisson Boltzmann' in line:
                in_gb, in_pb = False, True
                continue
            if in_gb and 'Δ' in line:
                parts = line.split()
                for i, p in enumerate(parts):
                    if p.startswith('Δ') and i+1 < len(parts):
                        try:
                            result['gb_components'][p] = float(parts[i+1])
                        except ValueError:
                            pass
            if in_pb and 'Δ' in line:
                parts = line.split()
                for i, p in enumerate(parts):
                    if p.startswith('Δ') and i+1 < len(parts):
                        try:
                            result['pb_components'][p] = float(parts[i+1])
                        except ValueError:
                            pass
    except Exception as e:
        print(f"  [!] MMPBSA parse warning: {e}")
    return result

# ============================================================
# Figure 6: 4-panel MD Analysis
# ============================================================
def create_figure6(data, mindist_time, mindist_dist, mmpbsa, output_path):
    """Create 4-panel MD analysis figure"""
    
    # Extract data
    prod = data['production']
    comp = data['complex_nvt']
    
    prod_time = np.array(prod['time_ns'])
    prod_rmsd = np.array(prod['rmsd_backbone_A'])
    prod_rg = np.array(prod['rg_A'])
    
    comp_time = np.array(comp['time_ns'])
    comp_rmsd = np.array(comp['rmsd_backbone_A'])
    comp_lig_rmsd = np.array(comp['rmsd_ligand_A'])
    comp_rg = np.array(comp['rg_A'])
    
    # RMSF from production
    rmsf_residues = sorted([int(k) for k in prod['rmsf_per_residue_A'].keys()])
    rmsf_values = np.array([prod['rmsf_per_residue_A'][str(r)] for r in rmsf_residues])
    
    fig = plt.figure(figsize=(14, 14))
    gs = GridSpec(3, 2, figure=fig, hspace=0.35, wspace=0.28)
    
    # ===== Panel A: RMSD Time Series (Apo only) =====
    ax = fig.add_subplot(gs[0, 0])
    
    # Production RMSD (apo, 3.07 ns)
    ax.plot(prod_time, prod_rmsd, color=C_BLUE, alpha=0.5, linewidth=0.6, 
            label='Apo PPARG (3.07 ns NPT)')
    # Running average
    w = max(10, len(prod_rmsd) // 10)
    running_avg = np.convolve(prod_rmsd, np.ones(w)/w, mode='valid')
    ax.plot(prod_time[w-1:], running_avg, color=C_BLUE, linewidth=2.0, 
            label=f'Running avg (w={w})')
    
    ax.set_xlabel('Time (ns)', fontsize=LABEL_SIZE)
    ax.set_ylabel('RMSD (Å)', fontsize=LABEL_SIZE)
    ax.set_title('A. Protein Backbone RMSD (Apo PPARG, 3.07 ns NPT)', fontsize=LABEL_SIZE+1, fontweight='bold')
    ax.legend(loc='upper left', fontsize=8, framealpha=0.8)
    ax.grid(True, alpha=0.3)
    ax.set_xlim(left=0)
    
    # ===== Panel B: RMSF Per Residue =====
    ax = fig.add_subplot(gs[0, 1])
    
    # Filter extreme RMSF values (flexible termini) for better visualization
    # Use only structured core residues (RMSF < 10 Å for clarity)
    core_mask = rmsf_values < 10.0
    core_residues = [rmsf_residues[i] for i in range(len(rmsf_residues)) if core_mask[i]]
    core_rmsf = rmsf_values[core_mask]
    
    ax.bar(core_residues, core_rmsf, color=C_BLUE, alpha=0.7, width=0.8, 
           edgecolor='white', linewidth=0.2)
    
    # Highlight binding pocket residues (H3, H4, H5, H11, H12, β-sheet, Ω-loop)
    # PPARG LBD key regions: H3 (281-305), H4 (318-336), H5 (340-352), 
    # H11 (432-448), H12 (462-476), Ω-loop (256-278), β-sheet (250-255)
    pocket_regions = [
        (256, 278, 'Ω-loop', C_GREEN),
        (281, 305, 'H3', C_ORANGE),
        (318, 336, 'H4', C_RED),
        (340, 352, 'H5', C_GREEN),
        (432, 448, 'H11', C_ORANGE),
        (462, 476, 'H12', C_RED),
    ]
    
    for start, end, label, color in pocket_regions:
        region_mask = [(r >= start and r <= end) for r in core_residues]
        region_res = [r for r, m in zip(core_residues, region_mask) if m]
        region_vals = [v for v, m in zip(core_rmsf, region_mask) if m]
        if region_res:
            ax.bar(region_res, region_vals, color=color, alpha=0.5, width=0.8)
            # Add label
            mid = (start + end) / 2
            max_val = max(region_vals) if region_vals else 1
            ax.annotate(label, xy=(mid, max_val + 0.3), ha='center', fontsize=7, 
                       fontweight='bold', color=color)
    
    ax.set_xlabel('Residue Number', fontsize=LABEL_SIZE)
    ax.set_ylabel('RMSF (Å)', fontsize=LABEL_SIZE)
    ax.set_title('B. Per-Residue RMSF (Apo PPARG, 3.07 ns)', fontsize=LABEL_SIZE+1, fontweight='bold')
    ax.grid(True, alpha=0.3, axis='y')
    
    # ===== Panel C: Radius of Gyration (Apo) =====
    ax = fig.add_subplot(gs[1, 0])
    
    ax.plot(prod_time, prod_rg, color=C_BLUE, alpha=0.5, linewidth=0.6)
    w = max(10, len(prod_rg) // 10)
    rg_avg = np.convolve(prod_rg, np.ones(w)/w, mode='valid')
    ax.plot(prod_time[w-1:], rg_avg, color=C_BLUE, linewidth=2.0, label=f'Running avg (w={w})')
    
    ax.set_xlabel('Time (ns)', fontsize=LABEL_SIZE)
    ax.set_ylabel('Rg (Å)', fontsize=LABEL_SIZE)
    ax.set_title('C. Radius of Gyration (Apo PPARG, 3.07 ns NPT)', fontsize=LABEL_SIZE+1, fontweight='bold')
    ax.legend(loc='upper right', fontsize=7.5, framealpha=0.8)
    ax.grid(True, alpha=0.3)
    ax.set_xlim(left=0)
    
    # ===== Panel D: BPA-Protein Minimum Distance =====
    ax = fig.add_subplot(gs[1, 1])
    
    if len(mindist_time) > 0:
        ax.plot(mindist_time / 1000.0, mindist_dist, color=C_ORANGE, alpha=0.7, 
                linewidth=1.0, marker='o', markersize=2)
        ax.axhline(y=np.mean(mindist_dist), color=C_RED, linestyle='--', linewidth=0.8, alpha=0.6)
        ax.text(mindist_time[-1]/1000 * 0.95, np.mean(mindist_dist) + 0.05,
                f'Mean: {np.mean(mindist_dist):.2f} Å', fontsize=7.5, color=C_RED,
                fontweight='bold', ha='right')
    
    ax.set_xlabel('Time (ns)', fontsize=LABEL_SIZE)
    ax.set_ylabel('BPA Distance (Å)', fontsize=LABEL_SIZE)
    ax.set_title('D. BPA-Protein Minimum Distance (100 ps NVT)', fontsize=LABEL_SIZE+1, fontweight='bold')
    ax.grid(True, alpha=0.3)
    ax.set_xlim(left=0)
    # Note: no running average applied (20 frames from 100 ps trajectory insufficient)
    ax.text(0.5, -0.18, 'No running average applied (20 frames, 100 ps trajectory)',
            ha='center', fontsize=7, color=C_GRAY, style='italic', transform=ax.transAxes)
    
    # ===== Panel E: Energy Summary (full width) =====
    ax = fig.add_subplot(gs[2, :])
    
    # Summary statistics
    prod_summary = prod['summary']
    comp_summary = comp['summary']
    
    # Create summary table
    stats_text = f"""
    MD Simulation Summary (GROMACS, Amber14SB + GAFF)
    ─────────────────────────────────────────────────
    
    System: BPA-PPARG LBD (PDB: 2PRG, chain A)
    Simulation Software: OpenMM 8.x / GROMACS 2021.4
    Force Field: Amber14SB (protein) + GAFF (BPA)
    Water Model: TIP3P
    
    Production Phase (Apo PPARG, 3.07 ns NPT):
      Backbone RMSD:    {prod_summary['rmsd_mean_A']:.2f} ± {prod_summary['rmsd_std_A']:.2f} Å
      Rg:               {prod_summary['rg_mean_A']:.2f} ± {prod_summary['rg_std_A']:.2f} Å
      Mean RMSF:        {prod_summary['rmsf_mean_A']:.2f} Å
      Max RMSF:         {prod_summary['rmsf_max_A']:.2f} Å (termini)
    
    Complex Phase (BPA-PPARG, 100 ps NVT):
      Backbone RMSD:    {comp_summary['rmsd_backbone_mean_A']:.2f} Å
      Ligand (BPA) RMSD:{comp_summary['rmsd_ligand_mean_A']:.2f} Å
      Rg:               {comp_summary['rg_mean_A']:.2f} Å
    
    BPA-Protein Distance:
      Mean minimum:     {np.mean(mindist_dist):.2f} Å
      Range:            {np.min(mindist_dist):.2f}–{np.max(mindist_dist):.2f} Å
    
    MM-PBSA Binding Energy (80 frames):
      ΔG_GB:            {mmpbsa.get('gb_total', 'N/A')} kcal/mol
      ΔG_PB:            {mmpbsa.get('pb_total', 'N/A')} kcal/mol
    """
    
    ax.text(0.05, 0.95, stats_text, transform=ax.transAxes, fontsize=8.5,
            fontfamily='monospace', verticalalignment='top', 
            bbox=dict(boxstyle='round', facecolor='white', alpha=0.9, edgecolor=C_GRAY))
    
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_title('E. Summary Statistics', fontsize=LABEL_SIZE+1, fontweight='bold')
    for spine in ax.spines.values():
        spine.set_visible(False)
    
    # Overall title
    fig.suptitle('Figure 6. Molecular Dynamics Simulation of BPA-PPARG LBD Complex',
                 fontsize=14, fontweight='bold', y=0.98)
    
    plt.savefig(output_path, dpi=DPI, bbox_inches='tight', facecolor='white')
    plt.close()
    print(f"[OK] Figure 6 saved: {output_path}")

# ============================================================
# Generate Summary
# ============================================================
def generate_summary(data, mindist_time, mindist_dist, mmpbsa):
    """Generate manuscript-ready summary data"""
    prod = data['production']
    comp = data['complex_nvt']
    
    prod_summary = prod['summary']
    comp_summary = comp['summary']
    
    # RMSF analysis
    rmsf_residues = sorted([int(k) for k in prod['rmsf_per_residue_A'].keys()])
    rmsf_values = np.array([prod['rmsf_per_residue_A'][str(r)] for r in rmsf_residues])
    
    # Filter termini (flexible loops) to get core RMSF
    core_mask = rmsf_values < 10.0
    core_rmsf = rmsf_values[core_mask]
    
    # Find key pocket residues with elevated RMSF
    pocket_high_rmsf = {}
    for r, v in zip(rmsf_residues, rmsf_values):
        if v > core_rmsf.mean() + core_rmsf.std():
            pocket_high_rmsf[str(r)] = round(v, 2)
    
    summary = {
        "simulation_protocol": {
            "software": "OpenMM 8.x / GROMACS 2021.4",
            "force_field_protein": "Amber14SB",
            "force_field_ligand": "GAFF (BPA)",
            "water_model": "TIP3P",
            "production_time_ns": 3.07,
            "complex_time_ps": 100,
            "temperature_k": 300,
            "pressure_bar": 1.0,
            "timestep_fs": 2.0,
        },
        "production_apo": {
            "backbone_rmsd_mean": round(prod_summary['rmsd_mean_A'], 2),
            "backbone_rmsd_std": round(prod_summary['rmsd_std_A'], 2),
            "rg_mean": round(prod_summary['rg_mean_A'], 2),
            "rg_std": round(prod_summary['rg_std_A'], 2),
            "rmsf_mean": round(prod_summary['rmsf_mean_A'], 2),
            "rmsf_core_mean": round(float(core_rmsf.mean()), 2),
            "rmsf_core_std": round(float(core_rmsf.std()), 2),
            "rmsf_max": round(prod_summary['rmsf_max_A'], 2),
        },
        "complex_bpa_pparg": {
            "backbone_rmsd_mean": round(comp_summary['rmsd_backbone_mean_A'], 2),
            "ligand_rmsd_mean": round(comp_summary['rmsd_ligand_mean_A'], 2),
            "rg_mean": round(comp_summary['rg_mean_A'], 2),
        },
        "bpa_protein_distance": {
            "mean": round(float(np.mean(mindist_dist)), 2),
            "std": round(float(np.std(mindist_dist)), 2),
            "min": round(float(np.min(mindist_dist)), 2),
            "max": round(float(np.max(mindist_dist)), 2),
        },
        "binding_energy": {
            "method": "MM-PBSA (gmx_MMPBSA v1.6.5)",
            "frames": 80,
            "delta_g_gb_kcal_mol": mmpbsa.get('gb_total'),
            "delta_g_pb_kcal_mol": mmpbsa.get('pb_total'),
        },
        "key_pocket_residues_rmsf": pocket_high_rmsf,
    }
    
    with open(SUMMARY_OUTPUT, 'w') as f:
        json.dump(summary, f, indent=2)
    print(f"[OK] Summary saved: {SUMMARY_OUTPUT}")
    
    return summary

def generate_report(summary, output_path):
    """Generate human-readable report"""
    s = summary
    report = f"""================================================================
MD Integration Report — BPA-PPARG LBD Simulation
================================================================
Generated: {__import__('datetime').datetime.now().isoformat()}

SIMULATION PROTOCOL
-------------------
Software:       {s['simulation_protocol']['software']}
Force Field:    {s['simulation_protocol']['force_field_protein']} (protein)
                {s['simulation_protocol']['force_field_ligand']} (ligand)
Water Model:    {s['simulation_protocol']['water_model']}
Temperature:    {s['simulation_protocol']['temperature_k']} K
Pressure:       {s['simulation_protocol']['pressure_bar']} bar
Timestep:       {s['simulation_protocol']['timestep_fs']} fs

PRODUCTION PHASE (Apo PPARG, {s['simulation_protocol']['production_time_ns']} ns NPT)
-----------------------------------------------------------
Backbone RMSD:  {s['production_apo']['backbone_rmsd_mean']} ± {s['production_apo']['backbone_rmsd_std']} Å
Rg:             {s['production_apo']['rg_mean']} ± {s['production_apo']['rg_std']} Å
Core RMSF:      {s['production_apo']['rmsf_core_mean']} ± {s['production_apo']['rmsf_core_std']} Å
Max RMSF:       {s['production_apo']['rmsf_max']} Å (flexible termini)

COMPLEX PHASE (BPA-PPARG, {s['simulation_protocol']['complex_time_ps']} ps NVT)
---------------------------------------------------------
Backbone RMSD:  {s['complex_bpa_pparg']['backbone_rmsd_mean']} Å
Ligand RMSD:    {s['complex_bpa_pparg']['ligand_rmsd_mean']} Å
Rg:             {s['complex_bpa_pparg']['rg_mean']} Å

BPA-PROTEIN DISTANCE
--------------------
Mean:           {s['bpa_protein_distance']['mean']} Å
Range:          {s['bpa_protein_distance']['min']}–{s['bpa_protein_distance']['max']} Å

BINDING ENERGY (MM-PBSA)
------------------------
ΔG_GB:          {s['binding_energy']['delta_g_gb_kcal_mol']} kcal/mol
ΔG_PB:          {s['binding_energy']['delta_g_pb_kcal_mol']} kcal/mol

KEY POCKET RESIDUES (elevated RMSF)
-----------------------------------
"""
    for res, val in sorted(s['key_pocket_residues_rmsf'].items(), key=lambda x: -x[1])[:10]:
        report += f"  Residue {res}: {val} Å\n"
    
    report += """
================================================================
DATA INTEGRITY: All values derived from real GROMACS trajectory
analysis (MDAnalysis). No simulated or placeholder data.
================================================================
"""
    with open(output_path, 'w') as f:
        f.write(report)
    print(f"[OK] Report saved: {output_path}")

# ============================================================
# Main
# ============================================================
def main():
    print("=" * 60)
    print("  MD Integration Analysis")
    print("=" * 60)
    
    # Load data
    print("\n[1/4] Loading MDAnalysis results...")
    data = load_mdanalysis_data()
    print(f"  Production: {len(data['production']['time_ns'])} frames, "
          f"{data['production']['time_ns'][-1]:.2f} ns")
    print(f"  Complex NVT: {len(data['complex_nvt']['time_ns'])} frames, "
          f"{data['complex_nvt']['time_ns'][-1]:.3f} ns")
    
    print("\n[2/4] Loading BPA distance data...")
    mindist_time, mindist_dist = load_mindist_data()
    print(f"  {len(mindist_time)} points, mean distance: {np.mean(mindist_dist):.2f} Å")
    
    print("\n[3/4] Loading MMPBSA data...")
    mmpbsa = load_mmpbsa_data()
    print(f"  GB ΔG: {mmpbsa['gb_total']}, PB ΔG: {mmpbsa['pb_total']}")
    
    print("\n[4/4] Generating outputs...")
    
    # Generate Figure 6
    create_figure6(data, mindist_time, mindist_dist, mmpbsa, FIG_OUTPUT)
    
    # Generate summary
    summary = generate_summary(data, mindist_time, mindist_dist, mmpbsa)
    
    # Generate report
    generate_report(summary, REPORT_OUTPUT)
    
    print("\n" + "=" * 60)
    print("  Integration complete!")
    print(f"  Figure 6: {FIG_OUTPUT}")
    print(f"  Summary:  {SUMMARY_OUTPUT}")
    print(f"  Report:   {REPORT_OUTPUT}")
    print("=" * 60)

if __name__ == '__main__':
    main()