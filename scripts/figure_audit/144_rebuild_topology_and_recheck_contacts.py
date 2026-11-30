#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""144_rebuild_topology_and_recheck_contacts.py

The deposited per-residue tables disagree with the deposited global distance series: during
the frames labelled "site B" the ligand's minimum distance to the protein has a median of
2.14 A, yet every per-residue mean minimum distance in site_timeline.npz is 17.6 A or larger
and no residue is anywhere near contact.  That combination cannot both be right, and the
residue list in Section 3.8 (Met252, Met256, Leu255, Val277, Glu259, Arg280) depends on it.

This script rebuilds a topology from complex.top plus bpa.itp, loads the trajectory with it,
images the molecules, and recomputes the per-residue minimum distances for the site-A and
site-B frames.  The rebuilt topology is written as PDB so the check is reproducible.
"""

import io
import os
import re
import sys

import numpy as np

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

import mdtraj as md

BASE = r"D:\DSH Desktop\BPA与MASLD"
TOP = os.path.join(BASE, "BPA_MASLD_Repository", "inputs", "md", "complex.top")
ITP = os.path.join(BASE, "BPA_MASLD_Repository", "inputs", "md", "bpa.itp")
XTC = os.path.join(BASE, "BPA_MASLD_Repository", "raw", "md", "complex_50ns.xtc")
OUTPDB = os.path.join(BASE, "results", "md50", "topology_from_top.pdb")
os.makedirs(os.path.dirname(OUTPDB), exist_ok=True)


def parse_atoms(path, section_only=True):
    txt = open(path, encoding="utf-8", errors="replace").read()
    atoms = []
    inside = False
    for line in txt.splitlines():
        s = line.strip()
        if s.startswith("["):
            inside = s.replace(" ", "").lower() == "[atoms]"
            continue
        if not inside or not s or s.startswith(";"):
            continue
        f = s.split()
        if len(f) < 6:
            continue
        try:
            atoms.append((int(f[0]), int(f[2]), f[3], f[4], float(f[7]) if len(f) > 7 else 0.0))
        except ValueError:
            continue
    return atoms


def element_of(name):
    n = re.sub(r"^[0-9]+", "", name)
    c = n[0].upper()
    if n[:2].upper() in ("CL", "NA", "MG", "ZN"):
        return n[:2].upper()
    return c


prot = parse_atoms(TOP)
bpa = parse_atoms(ITP)
print("protein atoms: %d ; BPA atoms: %d" % (len(prot), len(bpa)))

lines = []
serial = 0


def emit(resname, resi, name, chain="A", het=False):
    global serial
    serial += 1
    el = element_of(name)
    line = ("%-6s%5d %-4s%1s%3s %1s%4d%1s   %8.3f%8.3f%8.3f%6.2f%6.2f          %2s"
            % ("HETATM" if het else "ATOM", serial, name[:4], " ", resname[:3], chain,
               resi, " ", 0.0, 0.0, 0.0, 1.0, 0.0, el))
    lines.append(line)


for _nr, resnr, resn, atom, _mass in prot:
    emit(resn, resnr, atom, "A")
for _nr, resnr, resn, atom, _mass in bpa:
    emit("BPA", 1, atom, "B", het=True)
# water and ions: constant residue numbers keep every column inside its field; their identity
# does not matter here because only the protein and the ligand are analysed
for i in range(12788):
    for nm in ("O", "H1", "H2"):
        emit("SOL", 1, nm, "C", het=True)
for i in range(44):
    emit("NA", 1, "NA", "D", het=True)
for i in range(39):
    emit("CL", 1, "CL", "E", het=True)
lines.append("END")
open(OUTPDB, "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")
print("wrote %s with %d atoms" % (OUTPDB, serial))

print("loading the trajectory against the rebuilt topology (stride 10)...")
# mdtraj's XTC reader needs an ASCII path; the workspace path contains non-ASCII characters,
# so both files are copied to a temporary ASCII directory first
import shutil
import tempfile
tmpdir = os.path.join(tempfile.gettempdir(), "bpa_md")
os.makedirs(tmpdir, exist_ok=True)
xtc_ascii = os.path.join(tmpdir, "complex_50ns.xtc")
pdb_ascii = os.path.join(tmpdir, "topology_from_top.pdb")
if not os.path.exists(xtc_ascii) or os.path.getsize(xtc_ascii) != os.path.getsize(XTC):
    print("  copying the trajectory to %s (ASCII path)..." % xtc_ascii)
    shutil.copy2(XTC, xtc_ascii)
shutil.copy2(OUTPDB, pdb_ascii)
t = md.load(xtc_ascii, top=pdb_ascii, stride=10)
print("  %d frames, %d atoms" % (t.n_frames, t.n_atoms))
t.image_molecules(inplace=True)

lig = t.topology.select("resname BPA")
prot_sel = t.topology.select("protein")
print("  ligand atoms %d ; protein atoms %d" % (len(lig), len(prot_sel)))

# residue-level minimum distances per frame
prot_res = [a.residue for a in t.topology.atoms if a.index in set(prot_sel.tolist())]
res_ids = sorted({(r.resSeq, r.name) for r in prot_res})
print("  protein residues: %d (first %s, last %s)"
      % (len(res_ids), res_ids[0], res_ids[-1]))

atom_of_res = {}
for a in t.topology.atoms:
    if a.index in set(prot_sel.tolist()):
        atom_of_res.setdefault(a.residue.index, []).append(a.index)

keys = sorted(atom_of_res)
mind_global = []
per_res = []
for f in range(t.n_frames):
    L = t.xyz[f, lig, :]
    dmin_res = np.empty(len(keys))
    for k, ri in enumerate(keys):
        P = t.xyz[f, atom_of_res[ri], :]
        # mdtraj works in nanometres; the deposited tables are in angstrom
        dmin_res[k] = 10.0 * np.min(np.linalg.norm(P[:, None, :] - L[None, :, :], axis=2))
    per_res.append(dmin_res)
    mind_global.append(float(dmin_res.min()))
per_res = np.array(per_res)
mind_global = np.array(mind_global)

times = t.time / 1e6
print("\nrecomputed global minimum distance: median %.2f A, min %.2f, max %.2f"
      % (np.median(mind_global), mind_global.min(), mind_global.max()))

bound = np.where(mind_global <= 4.0)[0]
print("frames with the ligand within 4 A: %d of %d (%.1f %%)"
      % (len(bound), t.n_frames, 100.0 * len(bound) / t.n_frames))

# per-residue contact occupancy over bound frames
occ = (per_res[bound] <= 4.0).mean(axis=0)
order = np.argsort(-occ)[:12]
res_info = {}
for a in t.topology.atoms:
    if a.residue.index in atom_of_res:
        res_info[a.residue.index] = (a.residue.resSeq, a.residue.name)
print("\nresidues in contact during bound frames (recomputed)")
print("%-10s %8s %10s" % ("residue", "occupancy", "mean d / A"))
for i in order:
    ri = keys[i]
    seq, nm = res_info[ri]
    mean_d = float(per_res[bound, i].mean())
    print("%-10s %8.3f %10.2f" % ("%s%d" % (nm, seq), occ[i], mean_d))

out = os.path.join(BASE, "results", "md50", "contacts_recomputed.csv")
with open(out, "w", encoding="utf-8", newline="") as fh:
    fh.write("resid,resname,occupancy_bound,mean_min_dist_bound_A\n")
    for i in np.argsort(-occ):
        ri = keys[i]
        seq, nm = res_info[ri]
        fh.write("%d,%s,%.4f,%.3f\n"
                 % (seq, nm, occ[i], float(per_res[bound, i].mean())))
print("\nwrote %s" % out)
