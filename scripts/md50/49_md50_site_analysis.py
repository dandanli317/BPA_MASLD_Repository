#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""49_md50_site_analysis.py — classify the BPA binding site along the 50 ns run.

The trajectory starts from the docked pose (contacts at Thr447/Glu448/Gln444/
Gln451 = the H11 sub-pocket) but the ligand later occupies a second site lined by
Glu259/Arg280/Asn253/Val277/Leu255/Met252/Met256, i.e. the Omega-loop / H3
region that the bismhenol crystal structures describe.  This script separates the
two populations so that contact maps and hydrogen bonds are not averaged across
unlike states.

State definition (per frame)
    unbound : minimum BPA-protein heavy-atom distance > 4.0 A
    site A  : bound AND at least one of residues 444-451 within 3.5 A  (H11 pose)
    site B  : bound but not site A                                     (Omega-loop / H3)
Episodes use hysteresis (bound < 3.0 A, unbound > 4.5 A) and drop episodes
shorter than 0.2 ns, which removes the threshold chatter seen with a single
cut-off.

Output: results_md50/{site_timeline.npz, site_summary.json, site_contacts.csv,
                      site_hbonds.csv, site_episodes.csv}
"""
import csv
import json
import os
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

import numpy as np
import mdtraj as md

SRC = r"D:\DSH Desktop\BPA与MASLD\BPA-md-50ns"
OUT = r"D:\DSH Desktop\BPA与MASLD\results_md50"

BOUND_A = 4.0
SITE_A_RES = range(444, 452)      # H11 face used by the docked pose
CONTACT_A = 3.5
HB_A = 3.5
MIN_EPISODE_NS = 0.2


def main():
    os.chdir(SRC)
    g = md.load("md.gro")
    top = g.topology
    prot = top.select("protein")
    lig = top.select("resname BPA")
    keep = np.concatenate([prot, lig])
    npro = len(prot)
    lig_local = np.arange(npro, npro + len(lig))
    resseq = np.array([top.atom(i).residue.resSeq for i in prot])
    resname = np.array([str(top.atom(i).residue.name) for i in prot])
    starts = np.concatenate([[0], np.flatnonzero(np.diff(resseq)) + 1])
    uniq_res = resseq[starts]
    uniq_name = resname[starts]

    print("loading ...")
    t = md.load_xtc("md.xtc", top="md.gro", atom_indices=keep)
    t.image_molecules(inplace=True)
    time_ns = t.time / 1000.0
    n_f = t.n_frames

    lig_het = [i for i in lig_local if top.atom(int(keep[i])).element.symbol in ("O", "N")]
    prot_het = [(i, int(np.searchsorted(starts, i, side="right") - 1))
                for i in range(npro)
                if top.atom(int(keep[i])).element.symbol in ("O", "N")]

    mind = np.empty(n_f, np.float32)
    siteA_mask = np.zeros(n_f, bool)
    res_min = np.empty((n_f, len(uniq_res)), np.float32)
    hb_frames = []          # list of dicts per frame: {(resid, resname, ligatom): 1}
    a_idx = [np.where(uniq_res == r)[0][0] for r in SITE_A_RES if (uniq_res == r).any()]
    a_idx = np.array(a_idx)

    for f in range(n_f):
        x = t.xyz[f]
        d = np.sqrt(((x[lig_local][:, None, :] - x[:npro][None, :, :]) ** 2).sum(-1))
        mind[f] = d.min() * 10.0
        rmin = np.minimum.reduceat(d, starts, axis=1).min(axis=0) * 10.0
        res_min[f] = rmin
        siteA_mask[f] = bool((rmin[a_idx] < CONTACT_A).any())
        if mind[f] <= BOUND_A:
            hh = {}
            # d is indexed by position inside lig_local, so map the heteroatoms
            lig_pos = [int(np.searchsorted(lig_local, a)) for a in lig_het]
            for pos, a_abs in zip(lig_pos, lig_het):
                for pidx, ri in prot_het:
                    if d[pos, pidx] * 10.0 < HB_A:
                        key = (int(uniq_res[ri]), str(uniq_name[ri]),
                               str(top.atom(int(keep[a_abs])).name))
                        hh[key] = hh.get(key, 0) + 1
            hb_frames.append((f, hh))
        if f % 1000 == 0:
            print("   %d/%d" % (f, n_f))

    bound = mind <= BOUND_A
    site = np.full(n_f, "unbound", dtype=object)
    site[bound] = "site B"
    site[bound & siteA_mask] = "site A"

    # hysteresis episodes
    state = []
    cur = "unbound" if mind[0] > 4.5 else ("site A" if siteA_mask[0] else "site B")
    for i in range(n_f):
        if mind[i] > 4.5:
            cur = "unbound"
        elif mind[i] < 3.0:
            cur = "site A" if siteA_mask[i] else "site B"
        state.append(cur)
    state = np.array(state, dtype=object)
    eps = []
    i = 0
    while i < n_f:
        j = i
        while j + 1 < n_f and state[j + 1] == state[i]:
            j += 1
        dur = time_ns[j] - time_ns[i]
        if dur >= MIN_EPISODE_NS:
            eps.append((str(state[i]), float(time_ns[i]), float(time_ns[j]), float(dur)))
        i = j + 1

    print("state occupancy: " + ", ".join(
        "%s %.1f%%" % (s, 100 * (site == s).mean()) for s in ("site A", "site B", "unbound")))

    # per-site contacts and H-bonds
    def agg(mask):
        if not mask.any():
            return np.zeros(len(uniq_res), np.float32), np.zeros(len(uniq_res), np.float32)
        occ = (res_min[mask] < CONTACT_A).mean(axis=0)
        mn = res_min[mask].mean(axis=0)
        return occ, mn

    occA, mnA = agg(site == "site A")
    occB, mnB = agg(site == "site B")

    hbA, hbB = {}, {}
    for f, hh in hb_frames:
        tgt = hbA if site[f] == "site A" else hbB
        for k, v in hh.items():
            tgt[k] = tgt.get(k, 0) + v

    nA = int((site == "site A").sum()) or 1
    nB = int((site == "site B").sum()) or 1

    with open(os.path.join(OUT, "site_contacts.csv"), "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["resid", "resname", "occupancy_siteA", "occupancy_siteB",
                    "mean_min_dist_siteA_A", "mean_min_dist_siteB_A"])
        order = np.argsort(-np.maximum(occA, occB))
        for i in order:
            if max(occA[i], occB[i]) < 0.05:
                continue
            w.writerow([int(uniq_res[i]), str(uniq_name[i]),
                        round(float(occA[i]), 3), round(float(occB[i]), 3),
                        round(float(mnA[i]), 2), round(float(mnB[i]), 2)])

    with open(os.path.join(OUT, "site_hbonds.csv"), "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["protein_resid", "protein_resname", "BPA_atom",
                    "occupancy_siteA", "occupancy_siteB"])
        keys = set(hbA) | set(hbB)
        for k in sorted(keys, key=lambda k: -(hbA.get(k, 0) + hbB.get(k, 0))):
            if hbA.get(k, 0) + hbB.get(k, 0) < 10:
                continue
            w.writerow([k[0], k[1], k[2], round(hbA.get(k, 0) / nA, 3),
                        round(hbB.get(k, 0) / nB, 3)])

    with open(os.path.join(OUT, "site_episodes.csv"), "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["state", "start_ns", "end_ns", "duration_ns"])
        for s, a, b, dd in eps:
            w.writerow([s, round(a, 1), round(b, 1), round(dd, 1)])

    np.savez_compressed(
        os.path.join(OUT, "site_timeline.npz"),
        time_ns=time_ns.astype(np.float32), mind=mind,
        site=np.array([str(s) for s in site]),
        siteA_mask=siteA_mask, uniq_res=uniq_res, uniq_name=uniq_name,
        occA=occA.astype(np.float32), occB=occB.astype(np.float32),
        mnA=mnA.astype(np.float32), mnB=mnB.astype(np.float32),
    )

    summary = {
        "state_occupancy_percent": {s: round(100 * float((site == s).mean()), 1)
                                    for s in ("site A", "site B", "unbound")},
        "site_A_definition": "bound and any of residues 444-451 within 3.5 A (H11 face)",
        "site_B_definition": "bound (min distance <= 4 A) but not site A",
        "episodes_min_length_ns": MIN_EPISODE_NS,
        "top_contacts_siteA": [
            {"resid": int(uniq_res[i]), "name": str(uniq_name[i]),
             "occupancy": round(float(occA[i]), 3), "mean_min_dist_A": round(float(mnA[i]), 2)}
            for i in np.argsort(-occA)[:10] if occA[i] >= 0.1],
        "top_contacts_siteB": [
            {"resid": int(uniq_res[i]), "name": str(uniq_name[i]),
             "occupancy": round(float(occB[i]), 3), "mean_min_dist_A": round(float(mnB[i]), 2)}
            for i in np.argsort(-occB)[:10] if occB[i] >= 0.1],
        "top_hbonds_siteA": [
            {"resid": k[0], "name": k[1], "BPA_atom": k[2],
             "occupancy": round(hbA.get(k, 0) / nA, 3)}
            for k in sorted(hbA, key=lambda k: -hbA[k])[:8]],
        "top_hbonds_siteB": [
            {"resid": k[0], "name": k[1], "BPA_atom": k[2],
             "occupancy": round(hbB.get(k, 0) / nB, 3)}
            for k in sorted(hbB, key=lambda k: -hbB[k])[:8]],
        "episodes": [{"state": s, "start": round(a, 1), "end": round(b, 1),
                      "duration": round(dd, 1)} for s, a, b, dd in eps],
    }
    with open(os.path.join(OUT, "site_summary.json"), "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2, ensure_ascii=False)

    print()
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
