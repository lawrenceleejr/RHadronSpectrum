"""Sommer scale r0/a from Wilson loops W(r, t) (rhadron wloop outputs).

V(r) = log W(r, t) / W(r, t+1) at t = t_plateau (APE-smeared spatial lines give early plateaus; the
choice is checked by comparing t and t+1).  Cornell fit V(r) = A - B/r + sigma r over r_min..r_max,
r0 from r^2 dV/dr = 1.65  ->  r0 = sqrt((1.65 - B)/sigma).  Jackknife over (binned) configurations.
Usage: python -m rhadron.analysis.r0 <dir with *_wloop.h5> [--t T] [--rmin 2] [--rmax 8] [--bin 2]
"""
import argparse
import glob
import json
import os

import h5py
import numpy as np


def load(d):
    rows = []
    for f in sorted(glob.glob(os.path.join(d, "**", "*_wloop.h5"), recursive=True)):
        with h5py.File(f, "r") as h:
            rows.append(((int(h.attrs.get("stream", 0)), int(h.attrs.get("cfg", 0))), h["W"][...]))
    rows.sort(key=lambda r: r[0])
    return np.array([r[1] for r in rows]), [r[0] for r in rows]


def binned(W, keys, b):
    """Average consecutive configurations of the same stream in bins of b."""
    out, cur, cur_s = [], [], None
    for w, (s, _) in zip(W, keys):
        if cur and (s != cur_s or len(cur) == b):
            out.append(np.mean(cur, axis=0)); cur = []
        cur.append(w); cur_s = s
    if cur:
        out.append(np.mean(cur, axis=0))
    return np.array(out)


def principal(Wm, t0=1):
    """Smearing-matrix loops W[i, j, r, t] -> ground-state principal correlator P[r, t] (GEVP at t0)."""
    L, _, R, T = Wm.shape
    P = np.ones((R, T))
    for r in range(1, R):
        C0 = 0.5 * (Wm[:, :, r, t0] + Wm[:, :, r, t0].T)
        w, v = np.linalg.eigh(C0)
        Bm = v / np.sqrt(np.abs(w))                    # C0^(-1/2) in the eigenbasis
        for t in range(T):
            Ct = 0.5 * (Wm[:, :, r, t] + Wm[:, :, r, t].T)
            P[r, t] = np.linalg.eigvalsh(Bm.T @ Ct @ Bm)[-1]
    return P


def r0_from(Wm, t, rmin, rmax):
    if Wm.ndim == 4:                                # smearing matrix: variational ground state
        Wm = principal(Wm)
    V = np.log(Wm[1:, t] / Wm[1:, t + 1])           # r = 1..
    r = np.arange(1, len(V) + 1, dtype=float)
    sel = (r >= rmin) & (r <= rmax)
    A = np.vstack([np.ones(sel.sum()), -1.0 / r[sel], r[sel]]).T
    (a, B, sig), *_ = np.linalg.lstsq(A, V[sel], rcond=None)
    return float(np.sqrt((1.65 - B) / sig)), float(B), float(sig), V


def run(d, t=None, rmin=2, rmax=8, b=2, min_cfg=0):
    W, keys = load(d)
    ok = [i for i, k in enumerate(keys) if k[1] >= min_cfg]
    W, keys = W[ok], [keys[i] for i in ok]
    Wb = binned(W, keys, b)
    n = len(Wb)
    Wm = Wb.mean(axis=0)
    ts = [t] if t is not None else list(range(2, Wm.shape[-1] - 1))
    res = {"n_cfg": len(W), "n_bins": n, "by_t": {}}
    for tt in ts:
        r0, B, sig, V = r0_from(Wm, tt, rmin, min(rmax, Wm.shape[-2] - 1))
        jk = []
        for i in range(n):
            Wi = (Wm * n - Wb[i]) / (n - 1)
            jk.append(r0_from(Wi, tt, rmin, min(rmax, Wm.shape[-2] - 1))[0])
        jk = np.array(jk)
        err = float(np.sqrt((n - 1) / n * np.sum((jk - jk.mean()) ** 2)))
        res["by_t"][tt] = {"r0_a": r0, "err": err, "B": B, "sigma_a2": sig, "V": [float(v) for v in V]}
    return res


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("dir")
    p.add_argument("--t", type=int)
    p.add_argument("--rmin", type=float, default=2)
    p.add_argument("--rmax", type=float, default=8)
    p.add_argument("--bin", type=int, default=2)
    p.add_argument("--min-cfg", type=int, default=0)
    p.add_argument("--out")
    a = p.parse_args()
    r = run(a.dir, a.t, a.rmin, a.rmax, a.bin, a.min_cfg)
    print("configs", r["n_cfg"], "bins", r["n_bins"])
    for tt, v in r["by_t"].items():
        print(f"t={tt}: r0/a = {v['r0_a']:.3f} +- {v['err']:.3f}   B = {v['B']:.3f}  sigma a^2 = {v['sigma_a2']:.4f}")
    if a.out:
        json.dump(r, open(a.out, "w"), indent=1)
