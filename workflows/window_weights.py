"""Synthetic test of the window weights (docs/precision_plan.md, Amendment 4).  Prints and stores errors, coverage and bias; no real central value.

    PYTHONPATH=<repo> python3 workflows/window_weights.py <tag> <MeV per lattice unit> <min cfg> <out.json> [--check]   (rhadron-gen image)"""
import glob
import json
import sys
from multiprocessing import Pool

import numpy as np
from scipy.stats import chi2 as chi2dist

from rhadron.analysis.fits import shrink
from rhadron.analysis.gluelump import binned, fit_windows, plateau_onset, principal_correlator
from rhadron.analysis.m3 import exceptional_configs, sn_tmax
from rhadron.analysis.m4 import BIN, GLUE_SN_MIN, load_glue, load_quark
from rhadron.analysis.resample import jackknife_samples

RULES = ("W0", "W1", "W2", "W3")


def fast_windows(s, tmax, floor):
    """gluelump.fit_windows with all jackknife samples fitted at once (same chi2, amplitude eliminated)."""
    n, jk, mean = len(s), jackknife_samples(s), s.mean(0)
    cov, out = np.cov(s, rowvar=False) / n, []
    Y0 = np.vstack([mean, jk])
    for a in range(max(2, floor), tmax - 1):
        for b in range(a + 2, tmax + 1):
            t = np.arange(a, b + 1)
            if np.any(mean[t] <= 0) or np.any(mean[t] < 2 * np.sqrt(np.diag(cov)[t])):
                continue
            Ci, x, Y = np.linalg.inv(shrink(cov[np.ix_(t, t)])), (t - a).astype(float), Y0[:, t]
            with np.errstate(all="ignore"):
                E, A, ok = np.log(Y[:, 0] / Y[:, 1]), Y[:, 0].copy(), False
                E = np.where(np.isfinite(E), E, .5)
                for _ in range(60):  # Gauss-Newton in (A, E)
                    g = np.exp(-E[:, None] * x)
                    J1, J2, r = g, -A[:, None] * x * g, Y - A[:, None] * g
                    M1, M2 = J1 @ Ci, J2 @ Ci
                    p, q, u, v, w = (M1 * J1).sum(1), (M1 * J2).sum(1), (M2 * J2).sum(1), (M1 * r).sum(1), (M2 * r).sum(1)
                    d = p * u - q * q
                    dA, dE = (u * v - q * w) / d, (p * w - q * v) / d
                    A, E = A + dA, E + np.clip(dE, -.3, .3)
                    if np.nanmax(np.abs(dE)) < 1e-8:
                        ok = True
                        break
                r = Y[0] - A[0] * np.exp(-E[0] * x)
            if not ok or not np.all(np.isfinite(E)) or E[0] <= 0:
                continue
            out.append(dict(tmin=a, tmax=b, E=E[0], Ej=E[1:], chi2=float(r @ Ci @ r), dof=len(t) - 2, k=2, n=len(t)))
    return out


def weights(W, rule):
    a = np.array([w["chi2"] + 2 * w["k"] - 2 * w["n"] for w in W])
    s = np.array([np.sqrt((len(w["Ej"]) - 1) / len(w["Ej"]) * ((w["Ej"] - w["Ej"].mean()) ** 2).sum()) for w in W])
    if rule == "W3":
        w = chi2dist.sf([w["chi2"] for w in W], [w["dof"] for w in W]) / s ** 2
    else:
        w = np.exp(-.5 * (a - a.min())) / s ** {"W0": 0, "W1": 1, "W2": 2}[rule]
    return w / w.sum()


def windows(s, sn, fit=fast_windows):
    tm = max(4, min(s.shape[1] - 1, sn_tmax(s, s.shape[1] - 1, sn)))
    fl = min(plateau_onset(s, 2, max(5, tm - 1)), max(2, tm - 3))
    return fit(s, tm, fl) if fit is fast_windows else fit(s, 1, tm, tmin_floor=fl)


def average(W, w):
    E = np.array([x["E"] for x in W])
    m = w @ E
    return m, w @ np.array([x["Ej"] for x in W]), np.sqrt(w @ (E - m) ** 2)


def binned_real(tag, lo):
    fs = sorted(glob.glob(f"/scratch/llee/rhadron/data/{tag}/quark/out/*_quark.h5"))
    D = load_quark(fs, exceptional_configs(fs))
    K = sorted(k for k in set.intersection(*[set(v) for v in D.values()]) if k[1] >= lo)
    g = load_glue(tag, K, "HYP2")
    K, out = [k for k in K if k in g], []
    for b in (D["HYP2/rmeson_x/l1/ud/1m"], g):
        C = np.array([b[k] for k in K])
        pc, _ = principal_correlator(.5 * (C + np.conj(C.swapaxes(2, 3))).real, 1, 2)
        out.append(binned(pc.real, [(k[0], k[1], 0.) for k in K], BIN))
    return out


def relative_noise(s):
    m, e = s.mean(0), s.std(0) / len(s) ** .5
    T = next((t for t in range(1, s.shape[1]) if not m[t] > 2.5 * e[t]), s.shape[1])  # beyond the S/N cut of 4, so the cut acts by itself
    return s[:, :T] / m[:T] - 1


def experiment(rng, noise, k, n, r1):
    idx, E, W = rng.integers(0, len(noise[0]), n), (.55, .5), []
    for d, e0, sn in zip(noise, E, (None, GLUE_SN_MIN)):
        t, D1 = np.arange(d.shape[1]), rng.uniform(350, 900) / k
        c = np.exp(-e0 * t) * (1 + rng.uniform(*r1) * np.exp(-D1 * t) + rng.uniform(0, .3) * np.exp(-(D1 + 600 / k) * t))
        W.append(windows(c * (1 + d[idx]), sn))
    if not (W[0] and W[1]):
        return None
    out = []
    for rule in RULES:
        (m, mj, ms), (g, gj, gs) = (average(x, weights(x, rule)) for x in W)
        d = mj - gj
        out.append((m - g - (E[0] - E[1]), np.sqrt((n - 1) / n * ((d - d.mean()) ** 2).sum()), np.hypot(ms, gs)))
    return np.array(out) * k


def chunk(seed, noise, k, n, r1):
    rng = np.random.default_rng(seed)
    return [x for x in (experiment(rng, noise, k, n, r1) for _ in range(25)) if x is not None]


if __name__ == "__main__":
    tag, k, lo, path = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    real = binned_real(tag, lo)
    if "--check" in sys.argv:  # fast fit = production fit on the real correlators (differences only)
        for s, sn in zip(real, (None, GLUE_SN_MIN)):
            a, b = windows(s, sn), windows(s, sn, fit_windows)
            print(tag, "windows", len(a), len(b), "max |dE| %.1e  max |dchi2| %.1e  max |dEj| %.1e" % tuple(
                max(np.max(np.abs(x[q] - y[q])) for x, y in zip(a, b)) for q in ("E", "chi2", "Ej")))
        sys.exit()
    noise, nb, res = [relative_noise(s) for s in real], len(real[0]), {"tag": tag, "bins": len(real[0])}
    for name, n, r1, seed in (("present", nb, (0, .3), 1), ("4n", 4 * nb, (0, .3), 2), ("stress", nb, (.3, .6), 3)):
        with Pool(4) as pool:  # 12 independent chunks of 25 experiments
            R = pool.starmap(chunk, [([seed, sum(map(ord, tag)), i], noise, k, n, r1) for i in range(12)])
        R = np.array(sum(R, []))  # [experiment, rule, (deviation, stat, window)]
        tot = np.hypot(R[..., 1], R[..., 2])
        res[name] = {q: dict(n=len(R), inside=int((np.abs(R[:, i, 0]) <= tot[:, i]).sum()), bias=R[:, i, 0].mean(), rms_dev=(R[:, i, 0] ** 2).mean() ** .5,
                             mean_err=tot[:, i].mean(), rms_err=(tot[:, i] ** 2).mean() ** .5, stat=R[:, i, 1].mean(), window=R[:, i, 2].mean())
                     for i, q in enumerate(RULES)}
        json.dump(res, open(path, "w"), indent=1, default=float)
