#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""47_md50_analysis_v2.py — 50 ns BPA-PPARG complex: definitive analysis.

Input   BPA-md-50ns/{md.gro, md.xtc}
        5001 frames x 10 ps = 50.0 ns
        42 902 atoms = protein 271 res (207-477) + BPA 33 + 44 Na+ + 39 Cl- + 12 788 H2O
Output  results_md50/{derived.npz, summary.json, summary.csv, contacts.csv,
                       hbonds.csv, episodes.csv, ANALYSIS_LOG.txt}

Two facts established before this script was written
----------------------------------------------------
1. Trajectory.image_molecules() IS required: without it the backbone RMSD is
   32.6 A and Rg 35.7 A because the protein is split across the periodic
   boundary.  After imaging: RMSD 2.27 A, Rg 19.28 A.
2. BPA really does leave and re-enter the pocket (distances up to 26.7 A).  This
   is not an imaging artefact: the minimum-image-corrected and the stored
   distances agree to 0.05 A.  Bound-like frames (< 4 A) are therefore treated
   as a separate population for the ligand-specific observables.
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

STRIDE_SS = 5
STRIDE_SASA = 10
BOUND_A = 4.0
HB_A = 3.5

H3 = (281, 305)
H5 = (340, 352)
H11 = (434, 448)
H12 = (462, 476)


def main():
    os.makedirs(OUT, exist_ok=True)
    os.chdir(SRC)

    g = md.load("md.gro")
    top = g.topology
    prot = top.select("protein")
    lig = top.select("resname BPA")
    bb = top.select("protein and backbone")
    ca_all = top.select("protein and name CA")
    keep = np.concatenate([prot, lig])
    npro = len(prot)
    lig_local = np.arange(npro, npro + len(lig))
    bb_local = np.searchsorted(keep, bb)
    ca_local = np.searchsorted(keep, ca_all)

    resseq = np.array([top.atom(i).residue.resSeq for i in prot])
    resname = np.array([str(top.atom(i).residue.name) for i in prot])
    starts = np.concatenate([[0], np.flatnonzero(np.diff(resseq)) + 1])
    uniq_res = resseq[starts]
    uniq_name = resname[starts]
    print("protein %d atoms / %d residues ; ligand %d atoms" % (npro, len(uniq_res), len(lig)))

    log = ["source   : %s" % SRC,
           "frames   : 5001 x 10 ps = 50.0 ns",
           "system   : protein 271 res (207-477) + BPA (33 atoms) + 44 Na+ + 39 Cl- + 12788 water",
           "PBC      : Trajectory.image_molecules() applied before superposition "
           "(required: without it backbone RMSD = 32.6 A, Rg = 35.7 A)"]

    print("loading ...")
    t = md.load_xtc("md.xtc", top="md.gro", atom_indices=keep)
    t.image_molecules(inplace=True)
    time_ns = t.time / 1000.0

    print("superposing on backbone ...")
    t.superpose(t, 0, atom_indices=bb_local)

    rmsd_bb = md.rmsd(t, t, 0, atom_indices=bb_local) * 10.0
    rmsd_lig = md.rmsd(t, t, 0, atom_indices=lig_local) * 10.0

    prot_traj = t.atom_slice(np.arange(npro))
    rg = md.compute_rg(prot_traj) * 10.0

    ca_traj0 = t.atom_slice(ca_local)
    ca_traj = ca_traj0.superpose(ca_traj0, 0)
    rmsf_ca = md.rmsf(ca_traj, ca_traj, 0) * 10.0
    ca_resid = np.array([ca_traj.topology.atom(i).residue.resSeq for i in range(len(ca_local))])
    ca_resnm = np.array([str(ca_traj.topology.atom(i).residue.name) for i in range(len(ca_local))])

    print("ligand contacts ...")
    n_f = t.n_frames
    mind = np.empty(n_f, np.float32)
    res_min = np.empty((n_f, len(uniq_res)), np.float32)
    for f in range(n_f):
        x = t.xyz[f]
        d = np.sqrt(((x[lig_local][:, None, :] - x[:npro][None, :, :]) ** 2).sum(-1))
        mind[f] = d.min() * 10.0
        res_min[f] = np.minimum.reduceat(d, starts, axis=1).min(axis=0) * 10.0
        if f % 1000 == 0:
            print("   %d/%d" % (f, n_f))

    bound = mind < BOUND_A
    print("   bound-like frames: %d / %d (%.1f%%)" % (bound.sum(), n_f, 100 * bound.mean()))

    occ_all = (res_min < BOUND_A).mean(axis=0)
    occ_bound = (res_min[bound] < BOUND_A).mean(axis=0) if bound.any() else occ_all * 0
    meanmin_bound = res_min[bound].mean(axis=0) if bound.any() else res_min.mean(axis=0)

    f0 = [{"resid": int(uniq_res[i]), "name": str(uniq_name[i]),
           "min_dist_A": round(float(res_min[0, i]), 2)}
          for i in np.argsort(res_min[0]) if res_min[0, i] < 5.0]

    lab = np.where(bound, "B", "u")
    episodes = []
    cur, start = lab[0], 0
    for i in range(1, n_f):
        if lab[i] != cur:
            episodes.append((cur, float(time_ns[start]), float(time_ns[i - 1])))
            cur, start = lab[i], i
    episodes.append((cur, float(time_ns[start]), float(time_ns[-1])))
    print("   %d bound/unbound episodes" % len(episodes))

    print("BPA-protein hydrogen bonds (bound frames) ...")
    lig_het = [i for i in lig_local
               if top.atom(int(keep[i])).element.symbol in ("O", "N")]
    prot_het = [i for i in range(npro)
                if top.atom(int(keep[i])).element.symbol in ("O", "N")]
    hb_count = np.zeros(n_f, np.float32)
    hb_pairs = {}
    for f in range(n_f):
        if not bound[f]:
            continue
        x = t.xyz[f]
        d = np.sqrt(((x[lig_het][:, None, :] - x[prot_het][None, :, :]) ** 2).sum(-1)) * 10.0
        close = np.argwhere(d < HB_A)
        hb_count[f] = len(close)
        for a, b in close:
            pidx = prot_het[b]
            ri = int(np.searchsorted(starts, pidx, side="right") - 1)
            key = (int(uniq_res[ri]),
                   str(top.atom(int(keep[pidx])).residue.name),
                   str(top.atom(int(keep[lig_het[a]])).name))
            hb_pairs[key] = hb_pairs.get(key, 0) + 1

    nb = int(bound.sum()) or 1
    with open(os.path.join(OUT, "hbonds.csv"), "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["protein_resid", "protein_resname", "BPA_atom",
                    "frames_with_pair", "occupancy_of_bound_frames"])
        for (r, rn, la), c in sorted(hb_pairs.items(), key=lambda kv: -kv[1]):
            w.writerow([r, rn, la, c, round(c / nb, 3)])

    ts = t[::STRIDE_SS]
    time_ss = ts.time / 1000.0
    print("DSSP ...")
    dssp = md.compute_dssp(ts, simplified=True)
    ss = {k: (dssp == k).mean(axis=1) for k in ("H", "E", "C")}

    print("SASA ...")
    tsa = prot_traj[::STRIDE_SASA]
    time_sasa = tsa.time / 1000.0
    sasa = md.shrake_rupley(tsa, n_sphere_points=480).sum(axis=1)

    print("PCA ...")
    pca_traj = ca_traj[::STRIDE_SS]
    X = pca_traj.xyz.reshape(pca_traj.n_frames, -1).astype(np.float64)
    X -= X.mean(0, keepdims=True)
    evals, evecs = np.linalg.eigh(np.cov(X, rowvar=False))
    o = np.argsort(evals)[::-1]
    evals, evecs = evals[o], evecs[:, o]
    proj = X @ evecs[:, :2]
    var_ratio = evals[:2] / evals.sum()
    time_pca = pca_traj.time / 1000.0
    H2, xe, ye = np.histogram2d(proj[:, 0], proj[:, 1], bins=80)
    P = H2 / H2.sum()
    with np.errstate(divide="ignore"):
        G = -0.0083144621 * 300.0 * np.log(P)
    G -= np.nanmin(G[np.isfinite(G)])

    rmsf_regions = {}
    for name, (lo, hi) in (("H3_281_305", H3), ("H5_340_352", H5),
                           ("H11_434_448", H11), ("H12_462_476", H12)):
        m = (ca_resid >= lo) & (ca_resid <= hi)
        if m.any():
            rmsf_regions[name] = dict(mean=round(float(rmsf_ca[m].mean()), 2),
                                      max=round(float(rmsf_ca[m].max()), 2))

    np.savez_compressed(
        os.path.join(OUT, "derived.npz"),
        time_ns=time_ns.astype(np.float32),
        rmsd_bb=rmsd_bb.astype(np.float32), rmsd_lig=rmsd_lig.astype(np.float32),
        rg=rg.astype(np.float32), mind=mind, bound=bound,
        res_min=res_min.astype(np.float32),
        occ_all=occ_all.astype(np.float32), occ_bound=occ_bound.astype(np.float32),
        meanmin_bound=meanmin_bound.astype(np.float32),
        uniq_res=uniq_res, uniq_name=uniq_name,
        rmsf_ca=rmsf_ca.astype(np.float32), ca_resid=ca_resid, ca_resname=ca_resnm,
        time_ss=time_ss.astype(np.float32),
        ss_H=ss["H"].astype(np.float32), ss_E=ss["E"].astype(np.float32),
        ss_C=ss["C"].astype(np.float32),
        time_sasa=time_sasa.astype(np.float32), sasa=sasa.astype(np.float32),
        time_pca=time_pca.astype(np.float32),
        pc1=proj[:, 0].astype(np.float32), pc2=proj[:, 1].astype(np.float32),
        var_ratio=var_ratio.astype(np.float32),
        fel_G=G.astype(np.float32), fel_xe=xe.astype(np.float32), fel_ye=ye.astype(np.float32),
        hb_count=hb_count,
    )

    def st(a, n=2):
        return dict(mean=round(float(np.mean(a)), n), sd=round(float(np.std(a)), n),
                    min=round(float(np.min(a)), n), max=round(float(np.max(a)), n))

    summary = {
        "system": "BPA-PPARG LBD complex (residues 207-477) + BPA",
        "frames": int(n_f), "length_ns": round(float(time_ns[-1]), 2),
        "backbone_rmsd_A": st(rmsd_bb),
        "rg_A": st(rg), "sasa_nm2": st(sasa),
        "rmsf_ca_A_all": st(rmsf_ca),
        "rmsf_ca_max_resid": int(ca_resid[int(np.argmax(rmsf_ca))]),
        "rmsf_by_region_A": rmsf_regions,
        "ligand_bound_fraction": round(float(bound.mean()), 3),
        "n_episodes": len(episodes),
        "ligand_rmsd_A_all_frames": st(rmsd_lig),
        "ligand_rmsd_A_bound_frames": st(rmsd_lig[bound]) if bound.any() else None,
        "ligand_min_distance_A_all_frames": st(mind),
        "ligand_min_distance_A_bound_frames": st(mind[bound]) if bound.any() else None,
        "hbonds_BPA_protein_bound": st(hb_count[bound], 2) if bound.any() else None,
        "ss_fraction_mean": {"helix": round(float(ss["H"].mean()), 3),
                             "sheet": round(float(ss["E"].mean()), 3),
                             "coil": round(float(ss["C"].mean()), 3)},
        "pca_variance_explained": [round(float(v), 4) for v in var_ratio],
        "blocks_10ns_backbone_rmsd_A": [round(float(rmsd_bb[i * 1000:(i + 1) * 1000].mean()), 2)
                                        for i in range(5)],
        "frame0_contacts_within_5A": f0,
        "top_contact_residues_bound": [
            {"resid": int(uniq_res[i]), "name": str(uniq_name[i]),
             "occupancy_bound": round(float(occ_bound[i]), 3),
             "mean_min_dist_bound_A": round(float(meanmin_bound[i]), 2)}
            for i in np.argsort(occ_bound)[::-1][:20] if occ_bound[i] > 0.05],
    }
    with open(os.path.join(OUT, "summary.json"), "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2, ensure_ascii=False)

    with open(os.path.join(OUT, "summary.csv"), "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["quantity", "mean", "sd", "min", "max", "unit"])
        for k, u in (("backbone_rmsd_A", "A"), ("rg_A", "A"), ("sasa_nm2", "nm^2"),
                     ("rmsf_ca_A_all", "A"), ("ligand_rmsd_A_all_frames", "A"),
                     ("ligand_rmsd_A_bound_frames", "A"),
                     ("ligand_min_distance_A_all_frames", "A"),
                     ("ligand_min_distance_A_bound_frames", "A")):
            if summary[k]:
                s = summary[k]
                w.writerow([k, s["mean"], s["sd"], s["min"], s["max"], u])

    with open(os.path.join(OUT, "contacts.csv"), "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["resid", "resname", "occupancy_all", "occupancy_bound",
                    "mean_min_dist_bound_A"])
        for i in np.argsort(occ_bound)[::-1]:
            if occ_bound[i] <= 0 and occ_all[i] <= 0:
                continue
            w.writerow([int(uniq_res[i]), str(uniq_name[i]),
                        round(float(occ_all[i]), 4), round(float(occ_bound[i]), 4),
                        round(float(meanmin_bound[i]), 3)])

    with open(os.path.join(OUT, "episodes.csv"), "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["state", "start_ns", "end_ns", "duration_ns"])
        for s, a, b in episodes:
            w.writerow(["bound" if s == "B" else "unbound", round(a, 1), round(b, 1),
                        round(b - a, 1)])

    log += ["bound-like   : minimum BPA-protein heavy-atom distance < %.1f A" % BOUND_A,
            "H-bond       : BPA O/N ... protein O/N <= %.1f A (distance criterion)" % HB_A,
            "computed     : backbone RMSD, ligand RMSD, Rg, CA RMSF, per-residue contacts "
            "(all 5001 frames); DSSP, PCA (every %dth frame); SASA (every %dth frame)"
            % (STRIDE_SS, STRIDE_SASA)]
    with open(os.path.join(OUT, "ANALYSIS_LOG.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(log) + "\n")

    print()
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
