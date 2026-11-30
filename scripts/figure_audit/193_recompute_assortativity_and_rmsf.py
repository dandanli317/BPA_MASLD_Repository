#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""193_recompute_assortativity_and_rmsf.py -- the two remaining recomputable claims.

A. degree assortativity of the 18-node STRING network
   The deposited null-model script computes
       p = (number of null values <= observed) / iterations
   which is a lower-tail probability, and the manuscript reports 0.954 as if it were a two-sided
   p value. Here the same null model is rerun and both tails are computed, giving the correct
   two-sided p and the z score.

B. which part of the domain actually moves
   The manuscript says "the only mobile element of the domain is H12", while Table S7B gives the
   Omega-loop a higher mean RMSF than H12. Per-residue C-alpha RMSF is recomputed from the
   trajectory and aggregated over the regions of that table.
"""

import csv
import io
import os
import shutil
import sys
import tempfile

import numpy as np

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = r"D:\DSH Desktop\BPA与MASLD"

# ---------------------------------------------------------------- A. assortativity
print("=" * 82)
print("A. degree assortativity, 18-node STRING network")
E = os.path.join(BASE, "results", "string", "string_network_edges.csv")
N = os.path.join(BASE, "results", "string", "string_network_nodes.csv")
edges = list(csv.DictReader(open(E, encoding="utf-8-sig")))
nodes = list(csv.DictReader(open(N, encoding="utf-8-sig")))
print("   columns:", list(edges[0].keys()))
print("   %d edges, %d nodes" % (len(edges), len(nodes)))


def pick(d, *names):
    for n in names:
        if n in d:
            return d[n]
    return None


a_col = "preferredName_A"
b_col = "preferredName_B"
print("   using columns %r and %r" % (a_col, b_col))

names = [pick(r, "preferredName", "node", "gene", "Gene") for r in nodes]
idx = {n: i for i, n in enumerate(names)}
E_pairs = [(idx[pick(r, a_col)], idx[pick(r, b_col)]) for r in edges]
n = len(names)
print("   graph: %d nodes, %d edges" % (n, len(E_pairs)))


def degrees(pairs):
    d = np.zeros(n, int)
    for i, j in pairs:
        d[i] += 1
        d[j] += 1
    return d


def assortativity(pairs, deg):
    # Pearson correlation of the degrees at the two ends of each edge (Newman)
    x, y = [], []
    for i, j in pairs:
        x.append(deg[i])
        y.append(deg[j])
        x.append(deg[j])
        y.append(deg[i])
    x, y = np.array(x, float), np.array(y, float)
    if x.std() == 0:
        return 0.0
    return float(np.corrcoef(x, y)[0, 1])


deg = degrees(E_pairs)
obs = assortativity(E_pairs, deg)
print("   observed assortativity r = %+.4f ; degree sequence %s" % (obs, sorted(deg.tolist())))

rng = np.random.default_rng(11)
N_ITER = 10000
null = np.empty(N_ITER)
pairs = list(E_pairs)
for it in range(N_ITER):
    # degree-preserving double-edge swap
    for _ in range(20):
        i1, i2 = rng.integers(0, len(pairs), 2)
        (a, b), (c, d) = pairs[i1], pairs[i2]
        if len({a, b, c, d}) < 4:
            continue
        if (a, d) in pairs or (c, b) in pairs:
            continue
        pairs[i1], pairs[i2] = (a, d), (c, b)
    null[it] = assortativity(pairs, deg)

mean, sd = float(null.mean()), float(null.std())
z = (obs - mean) / sd if sd else float("nan")
p_lower = float((null <= obs).mean())
p_upper = float((null >= obs).mean())
p_two = 2 * min(p_lower, p_upper)
print("   null: mean %+.4f sd %.4f" % (mean, sd))
print("   z = %+.2f" % z)
print("   lower tail P(null <= obs) = %.4f   <- this is the 0.954 the manuscript reports" % p_lower)
print("   upper tail P(null >= obs) = %.4f" % p_upper)
print("   two-sided p = %.4f" % min(1.0, p_two))

# ---------------------------------------------------------------- B. RMSF
print()
print("=" * 82)
print("B. per-residue C-alpha RMSF and the region table")
XTC = os.path.join(BASE, "BPA-md-50ns", "md.xtc")
TOPO = os.path.join(BASE, "BPA_MASLD_Repository", "data", "md50", "topology_from_top.pdb")
tmp = tempfile.mkdtemp(prefix="rmsf_")
shutil.copy2(XTC, os.path.join(tmp, "md.xtc"))
shutil.copy2(TOPO, os.path.join(tmp, "top.pdb"))

import mdtraj as md
traj = md.load(os.path.join(tmp, "md.xtc"), top=os.path.join(tmp, "top.pdb"), stride=5)
ca = traj.topology.select("protein and name CA")
sub = traj.atom_slice(ca)
sub.superpose(sub, frame=0)
rmsf = md.rmsf(sub, sub, frame=0) * 10  # nm -> A
resseq = np.array([sub.topology.atom(i).residue.resSeq for i in sub.topology.select("all")])
print("   %d C-alpha atoms, %d frames" % (len(rmsf), sub.n_frames))

REGIONS = {"Omega-loop": (256, 278), "H3": (281, 305), "H4": (318, 336),
           "H5": (340, 352), "H11": (434, 448), "H12": (462, 476)}
TABLE = {"Omega-loop": (0.91, 2.81, 1.81), "H3": (0.62, 1.04, 0.82),
         "H4": (0.63, 1.45, 0.82), "H5": (0.66, 1.08, 0.82),
         "H11": (0.68, 1.01, 0.86), "H12": (1.22, 2.52, 1.60)}
print("   %-11s %7s %7s %7s | %s" % ("region", "min", "max", "mean", "Table S7B min/max/mean"))
for name, (lo, hi) in REGIONS.items():
    m = (resseq >= lo) & (resseq <= hi)
    if not m.any():
        continue
    v = rmsf[m]
    t = TABLE[name]
    print("   %-11s %7.2f %7.2f %7.2f | %.2f / %.2f / %.2f"
          % (name, v.min(), v.max(), v.mean(), t[0], t[1], t[2]))

top = np.argsort(-rmsf)[:6]
print("\n   six most mobile residues:")
for i in top:
    print("     %s%d  RMSF %.2f A" % ("residue ", resseq[i], rmsf[i]))
print("   domain mean %.2f A ; max %.2f A at residue %d"
      % (rmsf.mean(), rmsf.max(), resseq[int(np.argmax(rmsf))]))
