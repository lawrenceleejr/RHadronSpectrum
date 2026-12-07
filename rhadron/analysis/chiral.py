"""Chiral extrapolation of R-hadron splittings to the physical pion mass, linear in (r0 m_pi)^2.

Correlated fit: the splittings at the light kappas share configurations, so their covariance is
estimated from the stored jackknife samples (dE_jk, same bins for every channel) and the fit uses the
full inverse covariance; the statistical error of the extrapolated value is the jackknife spread of the
refits.  The fit-window systematic (dE_syst) is propagated as fully correlated across kappa (the
extrapolation weights applied to the vector of systematics) and added in quadrature.
Usage: python -m rhadron.analysis.chiral <M4 json> <M3 json> <r0/a> <out json>
"""
import json
import re
import sys
from collections import defaultdict

import numpy as np

XPHYS = 0.35 ** 2          # (r0 m_pi,phys)^2 with r0 = 0.5 fm, m_pi = 138 MeV


def jk_cov(S):
    """S[k, n] jackknife samples for k quantities -> covariance [k, k]."""
    n = S.shape[1]
    D = S - S.mean(axis=1, keepdims=True)
    return (n - 1) / n * D @ D.T


def fit_line(x, y, Cinv):
    A = np.vstack([np.ones_like(x), x]).T
    M = np.linalg.inv(A.T @ Cinv @ A)
    p = M @ A.T @ Cinv @ y
    W = M @ A.T @ Cinv            # p = W y
    return p, W


def run(m4_path, m3_path, r0a, out=None, families=("rmeson_x", "rbaryon_x")):
    m4, m3 = json.load(open(m4_path)), json.load(open(m3_path))
    mpi = {l: v["pi"]["E"] for l, v in m3["light"].items() if "pi" in v}
    groups = defaultdict(dict)
    for k, v in m4["channels"].items():
        m = re.match(r"HYP2/(\w+)/(l\d)/(.*)", k)
        if not m or m.group(1) not in families or not v.get("ok", True) or "dE_jk" not in v:
            continue
        groups[(m.group(1), m.group(3))][m.group(2)] = v
    res = []
    for (fam, ch), d in groups.items():
        ls = sorted(l for l in d if l in mpi)
        if len(ls) < 3:
            continue
        x = np.array([(mpi[l] * r0a) ** 2 for l in ls])
        S = np.array([np.asarray(d[l]["dE_jk"]) * r0a for l in ls])          # [k, n] in r0 units
        y = S.mean(axis=1)
        C = jk_cov(S)
        if np.ptp(y) < 1e-12:  # no light valence quark (e.g. ss): kappa-independent, report as is
            n = S.shape[1]
            stat = float(np.sqrt(C[0, 0]))
            res.append({"family": fam, "channel": ch, "dE_r0": float(y[0]), "stat_r0": stat,
                        "syst_r0": float(d[ls[0]]["dE_syst"] * r0a), "err_r0": float(np.hypot(stat, d[ls[0]]["dE_syst"] * r0a)),
                        "chi2": 0.0, "dof": 0, "uncorrelated": {"dE_r0": float(y[0]), "err_r0": float(np.hypot(stat, d[ls[0]]["dE_syst"] * r0a))},
                        "corr_offdiag": [], "points": {}, "x": [], "note": "no light valence quark"})
            continue
        Cinv = np.linalg.inv(C)
        p, W = fit_line(x, y, Cinv)
        u = np.array([1.0, XPHYS])
        y_phys = float(u @ p)
        jk = np.array([u @ (W @ S[:, j]) for j in range(S.shape[1])])
        n = len(jk)
        stat = float(np.sqrt((n - 1) / n * np.sum((jk - jk.mean()) ** 2)))
        syst_vec = np.array([d[l]["dE_syst"] * r0a for l in ls])
        syst = float(abs(u @ W @ syst_vec))
        r = y - np.vstack([np.ones_like(x), x]).T @ p
        chi2 = float(r @ Cinv @ r)
        # uncorrelated fit for comparison
        Cu = np.diag(np.diag(C) + syst_vec ** 2)
        pu, Wu = fit_line(x, y, np.linalg.inv(Cu))
        eu = float(np.sqrt(u @ (Wu @ Cu @ Wu.T) @ u))
        corr = C / np.sqrt(np.outer(np.diag(C), np.diag(C)))
        res.append({"family": fam, "channel": ch, "dE_r0": y_phys, "stat_r0": stat, "syst_r0": syst,
                    "err_r0": float(np.hypot(stat, syst)), "chi2": chi2, "dof": len(ls) - 2,
                    "uncorrelated": {"dE_r0": float(u @ pu), "err_r0": eu},
                    "corr_offdiag": [float(corr[i, j]) for i in range(len(ls)) for j in range(i + 1, len(ls))],
                    "points": {l: [float(y[i]), float(np.sqrt(C[i, i]))] for i, l in enumerate(ls)},
                    "x": [float(v) for v in x]})
    res.sort(key=lambda r: r["dE_r0"])
    if out:
        json.dump(res, open(out, "w"), indent=1)
    return res


if __name__ == "__main__":
    MeV = 197.327 / 0.5
    for r in run(sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4] if len(sys.argv) > 4 else None):
        print(f"{r['family']:10s} {r['channel']:10s} {r['dE_r0']:+.3f}({r['stat_r0']*1e3:.0f})({r['syst_r0']*1e3:.0f}) r0"
              f" = {r['dE_r0']*MeV:+5.0f} ± {r['err_r0']*MeV:3.0f} MeV  chi2/dof {r['chi2']:.1f}/{r['dof']}"
              f"  [uncorr {r['uncorrelated']['dE_r0']*MeV:+5.0f} ± {r['uncorrelated']['err_r0']*MeV:3.0f}]"
              f"  corr {['%.2f' % c for c in r['corr_offdiag']]}")
