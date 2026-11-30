#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate PBC-corrected RMSD / RMSF / Rg values and figures from the raw
GROMACS production trajectory md_50ns.xtc (apo PPARG, 3.07 ns NPT).

PBC fix: MDTraj image_molecules() (equivalent to `gmx trjconv -pbc mol`)
followed by C-alpha superposition before computing RMSD/RMSF.
"""
import os, json
import numpy as np
import mdtraj as md

RUN = r"D:\DSH Desktop\BPA与MASLD\results\md_simulation\run"
OUT = r"D:\DSH Desktop\BPA与MASLD\results\md_simulation\pbc_corrected"
os.chdir(RUN)
os.makedirs(OUT, exist_ok=True)

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# ---------------------------------------------------------------------------
# Load + PBC fix
# ---------------------------------------------------------------------------
traj = md.load("md_50ns.xtc", top="solv_ions.gro")
topo = traj.topology
prot = topo.select("protein")
ca = topo.select("protein and name CA")
resseq = np.array([topo.atom(i).residue.resSeq for i in ca])

traj_img = traj.image_molecules(inplace=False)   # PBC fix
n_frames = traj.n_frames
dt_ps = 10.0
time_ns = np.arange(n_frames) * dt_ps / 1000.0

# ---------------------------------------------------------------------------
# Compute PBC-corrected metrics
# ---------------------------------------------------------------------------
rmsd = md.rmsd(traj_img, traj_img, frame=0, atom_indices=ca) * 10.0          # Å
aligned = traj_img.superpose(traj_img, frame=0, atom_indices=ca)
rmsf = md.rmsf(aligned, aligned, frame=0, atom_indices=ca) * 10.0            # Å
rg = md.compute_rg(traj_img.atom_slice(prot)) * 10.0                          # Å

rmsd_mean, rmsd_std = float(rmsd.mean()), float(rmsd.std())
rmsf_mean, rmsf_max = float(rmsf.mean()), float(rmsf.max())
rmsf_max_res = int(resseq[int(np.argmax(rmsf))])
rg_mean, rg_std = float(rg.mean()), float(rg.std())

# core = exclude flexible N-terminus + known flexible loops
flex = ((resseq <= 211) | ((resseq >= 307) & (resseq <= 316)) |
        ((resseq >= 398) & (resseq <= 433)) | ((resseq >= 457) & (resseq <= 475)))
rmsf_core = rmsf[~flex]
rmsf_core_mean, rmsf_core_std = float(rmsf_core.mean()), float(rmsf_core.std())

# ---------------------------------------------------------------------------
# Save CSVs + JSON summary
# ---------------------------------------------------------------------------
with open(os.path.join(OUT, "rmsd_pbc_corrected.csv"), "w") as f:
    f.write("Time_ns,RMSD_Angstrom\n")
    for t, v in zip(time_ns, rmsd):
        f.write(f"{t:.3f},{v:.4f}\n")

with open(os.path.join(OUT, "rmsf_pbc_corrected.csv"), "w") as f:
    f.write("Residue,RMSF_Angstrom\n")
    for r, v in zip(resseq, rmsf):
        f.write(f"{int(r)},{v:.4f}\n")

with open(os.path.join(OUT, "rg_pbc_corrected.csv"), "w") as f:
    f.write("Time_ns,Rg_Angstrom\n")
    for t, v in zip(time_ns, rg):
        f.write(f"{t:.3f},{v:.4f}\n")

summary = {
    "_note": "PBC-corrected values (image_molecules + C-alpha superposition) from md_50ns.xtc. "
             "Previous manuscript values RMSD 8.61 A / RMSF max 45.24 A were PBC imaging artifacts.",
    "trajectory": "results/md_simulation/run/md_50ns.xtc (apo PPARG, 3.07 ns NPT, 308 frames @ 10 ps)",
    "pbc_fix": "MDTraj image_molecules (equivalent to gmx trjconv -pbc mol)",
    "rmsd_mean_A": round(rmsd_mean, 2),
    "rmsd_std_A": round(rmsd_std, 2),
    "rmsf_mean_A": round(rmsf_mean, 2),
    "rmsf_max_A": round(rmsf_max, 2),
    "rmsf_max_residue": rmsf_max_res,
    "rmsf_core_mean_A": round(rmsf_core_mean, 2),
    "rmsf_core_std_A": round(rmsf_core_std, 2),
    "rg_mean_A": round(rg_mean, 2),
    "rg_std_A": round(rg_std, 2),
    "old_manuscript_rmsd_mean_A": 8.61,
    "old_manuscript_rmsf_max_A": 45.24,
}
with open(os.path.join(OUT, "md_summary_pbc_corrected.json"), "w", encoding="utf-8") as f:
    json.dump(summary, f, indent=2)

# ---------------------------------------------------------------------------
# Figures
# ---------------------------------------------------------------------------
C_BLUE = "#2E86AB"; C_RED = "#D62828"; C_GRAY = "#888888"; C_ORANGE = "#E76F51"

# --- RMSD ---
fig, ax = plt.subplots(figsize=(9, 4))
ax.plot(time_ns, rmsd, color=C_BLUE, alpha=0.5, lw=0.6, label="PBC-corrected RMSD")
w = max(1, n_frames // 10)
run = np.convolve(rmsd, np.ones(w)/w, mode="valid")
ax.plot(time_ns[w-1:], run, color=C_BLUE, lw=2, label=f"Running avg (w={w})")
ax.axhline(rmsd_mean, color=C_RED, ls="--", lw=1, alpha=0.8)
ax.axhline(8.61, color=C_GRAY, ls=":", lw=1)
ax.text(time_ns[-1]*0.98, rmsd_mean+0.15, f"mean {rmsd_mean:.2f} +/- {rmsd_std:.2f} Ang",
        ha="right", fontsize=9, color=C_RED, fontweight="bold")
ax.text(time_ns[-1]*0.98, 8.61+0.15, "old 8.61 Ang (PBC artifact)", ha="right",
        fontsize=8, color=C_GRAY, style="italic")
ax.set_xlabel("Time (ns)"); ax.set_ylabel("C-alpha RMSD (Ang)")
ax.set_title("Apo PPARG production (3.07 ns NPT) — PBC-corrected backbone RMSD")
ax.grid(alpha=0.2); ax.legend(fontsize=8, loc="upper left")
fig.tight_layout(); fig.savefig(os.path.join(OUT, "rmsd_pbc_corrected.png"), dpi=200); plt.close(fig)

# --- RMSF ---
fig, ax = plt.subplots(figsize=(11, 4.5))
ax.bar(resseq, rmsf, color=C_BLUE, alpha=0.7, width=1.0)
h11 = (resseq >= 434) & (resseq <= 448)
ax.bar(resseq[h11], rmsf[h11], color=C_ORANGE, alpha=0.9, width=1.0, label="H11 sub-pocket (434-448)")
ax.axhline(rmsf_core_mean, color=C_RED, ls="--", lw=1)
ax.text(0.99, 0.95, f"core mean {rmsf_core_mean:.2f} Ang\nmax {rmsf_max:.2f} Ang (res {rmsf_max_res})",
        transform=ax.transAxes, ha="right", va="top", fontsize=9,
        bbox=dict(boxstyle="round", fc="white", alpha=0.8))
ax.set_xlabel("Residue number"); ax.set_ylabel("C-alpha RMSF (Ang)")
ax.set_title("Apo PPARG production (3.07 ns NPT) — PBC-corrected per-residue RMSF")
ax.legend(fontsize=8, loc="upper right"); ax.grid(alpha=0.2, axis="y")
fig.tight_layout(); fig.savefig(os.path.join(OUT, "rmsf_pbc_corrected.png"), dpi=200); plt.close(fig)

# --- Rg ---
fig, ax = plt.subplots(figsize=(9, 4))
ax.plot(time_ns, rg, color=C_BLUE, alpha=0.5, lw=0.6, label="Rg (protein)")
run_rg = np.convolve(rg, np.ones(w)/w, mode="valid")
ax.plot(time_ns[w-1:], run_rg, color=C_BLUE, lw=2, label=f"Running avg (w={w})")
ax.axhline(rg_mean, color=C_RED, ls="--", lw=1)
ax.text(time_ns[-1]*0.98, rg_mean+0.15, f"mean {rg_mean:.2f} +/- {rg_std:.2f} Ang",
        ha="right", fontsize=9, color=C_RED, fontweight="bold")
ax.set_xlabel("Time (ns)"); ax.set_ylabel("Radius of gyration (Ang)")
ax.set_title("Apo PPARG production (3.07 ns NPT) — Rg (protein, PBC-invariant)")
ax.grid(alpha=0.2); ax.legend(fontsize=8)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "rg_pbc_corrected.png"), dpi=200); plt.close(fig)

# --- combined dashboard ---
fig, axes = plt.subplots(1, 3, figsize=(16, 4.5))
axes[0].plot(time_ns, rmsd, color=C_BLUE, lw=0.6); axes[0].axhline(rmsd_mean, color=C_RED, ls="--")
axes[0].set_title(f"RMSD: {rmsd_mean:.2f} +/- {rmsd_std:.2f} Ang"); axes[0].set_xlabel("ns"); axes[0].set_ylabel("Ang")
axes[1].bar(resseq, rmsf, color=C_BLUE, width=1.0)
axes[1].bar(resseq[h11], rmsf[h11], color=C_ORANGE, width=1.0)
axes[1].set_title(f"RMSF: max {rmsf_max:.2f} Ang"); axes[1].set_xlabel("residue"); axes[1].set_ylabel("Ang")
axes[2].plot(time_ns, rg, color=C_BLUE, lw=0.6); axes[2].axhline(rg_mean, color=C_RED, ls="--")
axes[2].set_title(f"Rg: {rg_mean:.2f} +/- {rg_std:.2f} Ang"); axes[2].set_xlabel("ns"); axes[2].set_ylabel("Ang")
for a in axes: a.grid(alpha=0.2)
fig.suptitle("PBC-corrected MD metrics (apo PPARG, 3.07 ns NPT)", fontweight="bold")
fig.tight_layout(); fig.savefig(os.path.join(OUT, "md_pbc_corrected_dashboard.png"), dpi=200); plt.close(fig)

print(json.dumps(summary, indent=2))
print(f"\nOutputs written to: {OUT}")
