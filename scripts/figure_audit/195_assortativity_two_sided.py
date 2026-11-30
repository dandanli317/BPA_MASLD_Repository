#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""195_assortativity_two_sided.py -- rerun the deposited null model and report the correct tail.

The deposited script computes

    assortativity_p = P(null value <= observed)

and the manuscript reports that number (0.954) as if it were a two-sided p value. For a statistic
whose observed value sits above the null mean, P(null <= observed) is close to one, so a clearly
unremarkable difference looks "almost significant" or "not significant" depending on how it is
read. This script reproduces the deposited procedure exactly (500 degree-preserving switches per
iteration from the observed network, 10,000 iterations) and reports both tails, the z score and
the two-sided p.
"""

import csv
import io
import os
import random
import sys
from collections import defaultdict

import numpy as np

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = r"D:\DSH Desktop\BPA与MASLD"
E = os.path.join(BASE, "results", "string", "string_network_edges.csv")
N = os.path.join(BASE, "results", "string", "string_network_nodes.csv")

nodes = [r["preferredName"] for r in csv.DictReader(open(N, encoding="utf-8-sig"))]
edges = [(r["preferredName_A"], r["preferredName_B"])
         for r in csv.DictReader(open(E, encoding="utf-8-sig"))]
print("network: %d nodes, %d edges" % (len(nodes), len(edges)))


def assortativity(edge_list):
    adj = defaultdict(set)
    for a, b in edge_list:
        adj[a].add(b)
        adj[b].add(a)
    deg = {n: len(adj[n]) for n in nodes}
    m = len(edge_list)
    ski = sum(deg[a] for a, _b in edge_list)
    skj = sum(deg[b] for _a, b in edge_list)
    ski2 = sum(deg[a] ** 2 for a, _b in edge_list)
    skj2 = sum(deg[b] ** 2 for _a, b in edge_list)
    skikj = sum(deg[a] * deg[b] for a, b in edge_list)
    num = skikj - ski * skj / m
    den = np.sqrt(ski2 - ski * ski / m) * np.sqrt(skj2 - skj * skj / m)
    return 0.0 if den == 0 else float(num / den)


def switch_once(edge_list, n_switches):
    curr = list(edge_list)
    for _ in range(n_switches):
        if len(curr) < 2:
            break
        i, j = random.sample(range(len(curr)), 2)
        (a, b), (c, d) = curr[i], curr[j]
        if len({a, b, c, d}) < 4:
            continue
        if random.random() < 0.5:
            e1, e2 = (a, d), (c, b)
        else:
            e1, e2 = (a, c), (b, d)
        pair = {tuple(sorted(e1)), tuple(sorted(e2))}
        existing = {tuple(sorted(x)) for x in curr}
        if pair & existing:
            continue
        curr[i], curr[j] = e1, e2
    return curr


obs = assortativity(edges)
print("observed assortativity r = %+.4f" % obs)

random.seed(20261124)
N_ITER, N_SWITCH = 10000, 500
null = np.empty(N_ITER)
for i in range(N_ITER):
    null[i] = assortativity(switch_once(edges, N_SWITCH))
    if (i + 1) % 2000 == 0:
        print("  %d iterations" % (i + 1))

mean, sd = null.mean(), null.std()
z = (obs - mean) / sd
p_lower = float((null <= obs).mean())
p_upper = float((null >= obs).mean())
p_two = min(1.0, 2 * min(p_lower, p_upper))
print("\nnull: mean %+.4f, sd %.4f, 95 %% interval [%+.4f, %+.4f]"
      % (mean, sd, np.percentile(null, 2.5), np.percentile(null, 97.5)))
print("observed %+.4f, z = %+.2f" % (obs, z))
print("P(null <= observed) = %.4f     <- what the deposited script calls the p value" % p_lower)
print("P(null >= observed) = %.4f" % p_upper)
print("two-sided p = %.3f" % p_two)

out = os.path.join(BASE, "results", "string", "assortativity_two_sided.json")
import json
json.dump({"observed": obs, "null_mean": float(mean), "null_sd": float(sd), "z": float(z),
           "p_lower_tail": p_lower, "p_upper_tail": p_upper, "p_two_sided": p_two,
           "iterations": N_ITER, "switches_per_iteration": N_SWITCH},
          open(out, "w"), indent=1)
print("\nwrote %s" % out)
