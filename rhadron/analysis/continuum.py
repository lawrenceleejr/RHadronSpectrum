"""Quenched continuum limit of physical-point splittings (two lattice spacings, linear in (a/r0)^2).

Inputs: per-spacing chiral-fit outputs (rhadron.analysis.chiral JSON: dE_r0, stat_r0, syst_r0 per channel)
and r0/a.  With two spacings the line is determined exactly:
    y0 = (y1 x2 - y2 x1) / (x2 - x1),   x = (a/r0)^2.
The ensembles are independent, so statistical and systematic errors propagate in quadrature with the
weights w1 = x2/(x2-x1), w2 = -x1/(x2-x1).  Also reports the spacing difference y1 - y2 in sigma.
Usage: python -m rhadron.analysis.continuum <chiral1.json> <r0a_1> <chiral2.json> <r0a_2> <out.json>
"""
import json
import sys

MEV = 197.327 / 0.5      # 1/r0 in MeV (r0 = 0.5 fm)


def run(f1, r1, f2, r2, out=None):
    A = {(r["family"], r["channel"]): r for r in json.load(open(f1))}
    B = {(r["family"], r["channel"]): r for r in json.load(open(f2))}
    x1, x2 = 1.0 / r1 ** 2, 1.0 / r2 ** 2
    w1, w2 = x2 / (x2 - x1), -x1 / (x2 - x1)
    res = []
    for k in sorted(set(A) & set(B)):
        a, b = A[k], B[k]
        y0 = w1 * a["dE_r0"] + w2 * b["dE_r0"]
        st = ((w1 * a["stat_r0"]) ** 2 + (w2 * b["stat_r0"]) ** 2) ** 0.5
        sy = ((w1 * a["syst_r0"]) ** 2 + (w2 * b["syst_r0"]) ** 2) ** 0.5
        d = a["dE_r0"] - b["dE_r0"]
        dsig = abs(d) / ((a["err_r0"] ** 2 + b["err_r0"] ** 2) ** 0.5)
        res.append({"family": k[0], "channel": k[1], "dE_r0": y0, "stat_r0": st, "syst_r0": sy,
                    "err_r0": (st ** 2 + sy ** 2) ** 0.5, "dE_MeV": y0 * MEV, "err_MeV": (st ** 2 + sy ** 2) ** 0.5 * MEV,
                    "spacings": {"x": [x1, x2], "y": [a["dE_r0"], b["dE_r0"]], "err": [a["err_r0"], b["err_r0"]]},
                    "spacing_diff_sigma": dsig})
    res.sort(key=lambda r: r["dE_r0"])
    if out:
        json.dump(res, open(out, "w"), indent=1)
    return res


if __name__ == "__main__":
    for r in run(sys.argv[1], float(sys.argv[2]), sys.argv[3], float(sys.argv[4]), sys.argv[5] if len(sys.argv) > 5 else None):
        y = r["spacings"]["y"]
        print(f"{r['family']:10s} {r['channel']:10s} continuum {r['dE_MeV']:+6.0f} ± {r['err_MeV']:3.0f} MeV"
              f"   [β6.0 {y[0] * MEV:+5.0f}, β6.2 {y[1] * MEV:+5.0f}; diff {r['spacing_diff_sigma']:.1f}σ]")
