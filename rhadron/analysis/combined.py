"""Combined chiral-continuum fit of R-hadron splittings (docs/precision_plan.md, Definition of done).

    r0 dE(m_pi, a) = D + c1 (x - x_phys) + c2 (a/r0)^2 [+ c3 (x^1.5 - x_phys^1.5)],   x = (r0 m_pi)^2

Pre-registered forms: lin+a2 (central), lin (c2 = 0), lin+a2 without the heaviest pion mass, and
lin+a2+cubic when >= 4 distinct pion masses enter.  Model average: w ~ exp(-(chi2 + 2 k + 2 N_cut)/2),
N_cut = data points dropped by the form.  Ensembles are independent; the total error of each point (stat and
fit-window in quadrature) sets the weights.  Errors on D: `err_data` from parametric resampling of the
splittings, r0/a and a m_pi (weights held at their central values), `err_form` from the weighted spread
of the forms.  Ensembles with m_pi L < 4 enter only through `fv_variant`.

NOT usable on blinded inputs: blind.offset(tag) differs per ensemble, which scrambles chi2, the slopes and
the weights.  Tests use synthetic data; `load_points` refuses blinded files.
"""
import json

import numpy as np

HBARC = 197.327
M_PI_PHYS = 135.0
UNSTABLE = ("pB754",)  # halves of the run differ by > 2.5 sigma (precision_plan.md, Amendment 7): reported without them, too
R0A_COARSE = 4.5  # below: a > 0.11 fm (beta = 1.83)


def _forms(npi):
    f = [("lin+a2", ("a2",), False), ("lin", (), False), ("lin+a2,drop-heaviest", ("a2",), True)]
    return f + ([("lin+a2+cubic", ("a2", "cub"), False)] if npi >= 4 else [])


def _design(x, a2, terms, xp):
    cols = [np.ones_like(x), x - xp]
    if "a2" in terms:
        cols.append(a2)
    if "cub" in terms:
        cols.append(x ** 1.5 - xp ** 1.5)
    return np.stack(cols, axis=-1)


def _solve(x, a2, y, err, terms, xp):
    A = _design(x, a2, terms, xp) / err[:, None]
    p, _, rank, _ = np.linalg.lstsq(A, y / err, rcond=1e-10)
    return p, float(np.sum((A @ p - y / err) ** 2)), rank


def n_masses(x, tol=0.12):
    """Distinct pion masses: points within a relative tolerance in x count as one."""
    s = np.sort(x)
    return 1 + int(np.sum(np.diff(s) > tol * s[1:]))


def fit(points, r0_fm=0.5, nmc=2000, seed=1, min_mpiL=4.0):
    """points: dicts with aE, aE_err, r0a, r0a_err, ampi, ampi_err, L, tag."""
    xp = (r0_fm * M_PI_PHYS / HBARC) ** 2
    P = [p for p in points if p["ampi"] * p["L"] >= min_mpiL]
    g = lambda k: np.array([p[k] for p in P], dtype=float)
    aE, daE, r, dr, m, dm = (g(k) for k in ("aE", "aE_err", "r0a", "r0a_err", "ampi", "ampi_err"))
    x, a2, y, err = (r * m) ** 2, 1 / r ** 2, r * aE, r * daE
    res = []
    for name, terms, drop in _forms(n_masses(x)):
        keep = x < x.max() * 0.88 if drop else np.ones(len(x), bool)
        k = 2 + len(terms)
        if keep.sum() < k:
            continue
        p, chi2, rank = _solve(x[keep], a2[keep], y[keep], err[keep], terms, xp)
        if rank < k:       # e.g. a single lattice spacing cannot determine c2
            continue
        res.append(dict(form=name, terms=terms, keep=keep, D=float(p[0]), par=p.tolist(), chi2=chi2,
                        dof=int(keep.sum() - k), aic=chi2 + 2 * k + 2 * int((~keep).sum())))
    if not res:
        raise ValueError("no form is determined by these ensembles")
    w = np.exp(-0.5 * (np.array([q["aic"] for q in res]) - min(q["aic"] for q in res)))
    w /= w.sum()
    D = np.array([q["D"] for q in res])
    mean = float(w @ D)
    rng = np.random.default_rng(seed)
    S = np.empty(nmc)
    for i in range(nmc):
        ri, mi, ei = (v + dv * rng.standard_normal(len(v)) for v, dv in ((r, dr), (m, dm), (aE, daE)))
        S[i] = sum(wk * _solve((ri * mi)[q["keep"]] ** 2, 1 / ri[q["keep"]] ** 2, (ri * ei)[q["keep"]],
                               err[q["keep"]], q["terms"], xp)[0][0] for wk, q in zip(w, res))
    mev = HBARC / r0_fm
    ed, ef = float(S.std(ddof=1)), float(np.sqrt(w @ (D - mean) ** 2))
    for q, wk in zip(res, w):
        q["weight"], q["D_MeV"] = float(wk), q["D"] * mev
        q["used"] = [p["tag"] for p, u in zip(P, q.pop("keep")) if u]
        q["terms"] = list(q["terms"])
    return dict(D_MeV=mean * mev, err_data_MeV=ed * mev, err_form_MeV=ef * mev,
                err_MeV=float(np.hypot(ed, ef)) * mev, r0_fm=r0_fm, forms=res, ensembles=[p["tag"] for p in P],
                excluded_mpiL=[p["tag"] for p in points if p["ampi"] * p["L"] < min_mpiL])


def full(points, **kw):
    """Central result plus the scale (r0 = 0.47 fm) and finite-volume (all ensembles) variants, and the cross-checks without the coarsest spacing
    and without the ensembles whose run halves disagree."""
    c = fit(points, **kw)
    s = fit(points, **{**kw, "r0_fm": 0.47})
    v = fit(points, **{**kw, "min_mpiL": 0.0}) if c["excluded_mpiL"] else c
    c["err_scale_MeV"], c["err_fv_MeV"] = abs(s["D_MeV"] - c["D_MeV"]), abs(v["D_MeV"] - c["D_MeV"])
    # reported next to the result, never part of the average or of the error
    for key, sub in (("without_coarse", [p for p in points if p["r0a"] >= R0A_COARSE]),
                     ("without_unstable", [p for p in points if p["tag"] not in UNSTABLE])):
        if len(sub) == len(points):
            continue
        try:
            n = fit(sub, **kw)
            c[key] = dict(D_MeV=n["D_MeV"], err_MeV=n["err_MeV"], shift_MeV=n["D_MeV"] - c["D_MeV"], ensembles=n["ensembles"])
        except ValueError as e:
            c[key] = dict(failed=str(e))
    c["err_total_MeV"] = float(np.sqrt(c["err_MeV"] ** 2 + c["err_scale_MeV"] ** 2 + c["err_fv_MeV"] ** 2))
    return c


def load_points(ensembles, channel, action="HYP2"):
    """ensembles: [dict(tag, m4 (json path), r0a, r0a_err, ampi, ampi_err, L[, glue_extra])]; channel e.g. rmeson_x/l1/ud/1m.
    glue_extra: R-glueball error of Amendment 5 in lattice units, added in quadrature (pB* only)."""
    out = []
    for e in ensembles:
        d = json.load(open(e["m4"]))
        if d["blinded"]:
            raise RuntimeError(f"{e['m4']} is blinded: the per-ensemble offset makes a combined fit meaningless")
        c = d["channels"][f"{action}/{channel}"]
        out.append({**e, "aE": c["a_dE_vs_gluelump_blinded"], "aE_err": float(np.sqrt(c["dE_stat"] ** 2 + c["dE_syst"] ** 2 + e.get("glue_extra", 0.0) ** 2))})
    return out
