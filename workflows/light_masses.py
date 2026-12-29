"""Pion, "eta_s" (connected s-sbar pion) and nucleon masses of every ensemble: inputs of the combined fit and of the decay thresholds.
Not blinded quantities (no R-hadron enters).

    ~/rhadron_venv/bin/python workflows/light_masses.py            -> results/light_masses.json

Windows fixed in physical units from the registered pB754 validation (pion [10,30] at r0/a = 5.16), scaled with r0/a and cut at T/2 - 1; nucleon
[10,18] scaled.  Error: jackknife (bin 2) in quadrature with the shift when t_min moves up by 30 %.  The kaon is not contracted: m_K^2 = (m_pi^2 + m_etas^2)/2 (leading order)."""
import glob
import json
import os
import re
import sys
from concurrent.futures import ProcessPoolExecutor

import h5py
import numpy as np
from scipy.optimize import least_squares

R0 = json.load(open("results/r0_v2.json"))["ensembles"]
D = "/scratch/llee/rhadron/data"
MIN = {"pB700": 281, "dB700": 41, "dB570": 41}
TAGS = ["pB700", "pB727", "pB754", "pB770", "cC540", "cC560", "cA825", "cA800", "dB700", "dB570"]


def fit(C, a, b, T):
    """C: jackknife blocks; T = None: one exponential.  Weights: diagonal errors.  Mean and jackknife error of the mass."""
    t = np.arange(a, b + 1)
    n = len(C)
    m, J = C.mean(0), (C.sum(0) - C) / (n - 1)
    e = np.sqrt((n - 1) / n * ((J - J.mean(0)) ** 2).sum(0))[t]
    f = (lambda p: p[0] * (np.exp(-p[1] * (t - a)) + np.exp(-p[1] * (T - t - a)))) if T else (lambda p: p[0] * np.exp(-p[1] * (t - a)))
    g = lambda y, p0: least_squares(lambda p: (f(p) - y[t]) / e, p0, x_scale=np.abs(p0)).x
    p = g(m, [m[a], np.log(m[a] / m[a + 1])])
    j = np.array([g(y, p)[1] for y in J])
    return p[1], float(np.sqrt((n - 1) / n * ((j - j.mean()) ** 2).sum()))


def one(tag):
    rows = {}
    for f in sorted(glob.glob(f"{D}/{tag}/quark/out/*_quark.h5")):
        s, c = map(int, re.search(r"_s(\d+)_c(\d+)_quark", f).groups())
        if c < MIN.get(tag, 0):
            continue
        with h5py.File(f, "r") as h:
            for k in ("light/l1/pi", "light/s/pi", "light/l1/N"):
                if k in h:
                    rows.setdefault(k, []).append((s, c, h[k][...].real))
    x, out = R0[tag]["r0_a"] / 5.16, {}
    for k, name, w in (("light/l1/pi", "pi", (10, 30)), ("light/s/pi", "etas", (10, 30)), ("light/l1/N", "N", (10, 18))):
        if k not in rows:
            continue
        r = sorted(rows[k], key=lambda q: q[:2])
        A = np.array([q[2] for q in r])
        A = A * np.sign(A[:, 2].mean())
        A = np.array([A[i:i + 2].mean(0) for i in range(0, len(A) - 1, 2)])
        T = A.shape[1] if name != "N" else None
        a, b = round(w[0] * x), min(round(w[1] * x), A.shape[1] // 2 - 1)
        m, e = fit(A, a, b, T)
        m2, _ = fit(A, min(round(1.3 * a), b - 3), b, T)
        out[name] = {"am": round(m, 5), "stat": round(e, 5), "tmin_shift": round(m2 - m, 5), "err": round(float(np.hypot(e, m2 - m)), 5), "window": [a, b], "n": len(r)}
    return tag, out


if __name__ == "__main__":
    with ProcessPoolExecutor(3) as ex:
        res = dict(ex.map(one, sys.argv[1:] or TAGS))
    if not sys.argv[1:]:
        json.dump(res, open("results/light_masses.json", "w"), indent=1)
    for t, o in res.items():
        print(t, {k: "%.4f(%d) shift %.4f %s n=%d" % (v["am"], round(v["err"] * 1e4), v["tmin_shift"], v["window"], v["n"]) for k, v in o.items()})
