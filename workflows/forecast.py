"""Forecast of the error on the physical splitting S from the per-ensemble ERRORS only (no central value is read).

Generalised least squares error of D in  dE = D + c1 (x - x_phys) + c2 (a/r0)^2,  x = (r0 m_pi)^2, for the 8 public ensembles
(the central form of rhadron/analysis/combined.py).  Without the a = 0.135 fm pair: same form, cA825 and cA800 left out.

Planned samples: measured scaling / everything ~ 1/sqrt(n) / window constant.

    python3 workflows/forecast.py            inputs: INPUT below, updated at check-ins when a new blinded M4 exists
"""
import numpy as np

P_SCALE = 0.19  # total error ~ n^-0.19, measured in the synthetic test of Amendment 4 (results/window_weights_test.json)

HBARC, R0 = 197.327, 0.5
# tag: (r0/a, a m_pi, n measured, planned n, stat, window) errors in MeV; n = configurations in the splitting; None = not measured.  pB*: stat includes the extra term of Amendment 5 (12, 8, 8, 9)
INPUT = {
    "pB754": (5.16, 0.1890, 118, 200, 27, 32), "pB770": (5.18, 0.1359, 122, 250, 29, 37), "pB727": (5.02, 0.2622, 200, 200, 25, 19),
    "pB700": (4.84, 0.3218, 199, 200, 19, 16), "cC540": (6.97, 0.2636, 120, 240, 55, 132), "cC560": (7.14, 0.2296, 120, 240, 44, 146),
    "cA825": (3.74, 0.3987, 400, 400, 14, 19), "cA800": (3.64, 0.4559, 400, 400, 17, 51)}


def sigma(err, skip=()):
    t = [k for k in err if k not in skip and err[k] is not None]
    r = np.array([INPUT[k][0] for k in t])
    m = np.array([INPUT[k][1] for k in t])
    A = np.stack([np.ones(len(t)), (r * m) ** 2 - (R0 * 135 / HBARC) ** 2, 1 / r ** 2], 1) / np.array([err[k] for k in t])[:, None]
    return float(np.sqrt(np.linalg.inv(A.T @ A)[0, 0]))


def errors(inp, target=None, window_falls=True, proxy="pB754"):
    """target: {tag: n} overrides of the planned n; None = present samples."""
    out = {}
    for k, (_, _, n, plan, s, w) in inp.items():
        if s is None:
            if target is None:
                out[k] = None
                continue
            n, s, w = inp[proxy][2], inp[proxy][4], inp[proxy][5]
        f = 1.0 if target is None else n / max(n, target.get(k, plan))
        out[k] = float(np.hypot(s, w)) * f ** P_SCALE if window_falls == "measured" else float(np.hypot(s * f ** .5, w * (f ** .5 if window_falls else 1.0)))
    return out


def report(inp, name, target=None):
    cA = ("cA825", "cA800")
    e = [errors(inp, target, f) for f in (("measured", True, False) if target is not None else (True,))]
    print(f"{name:34s} S: " + " / ".join(f"{sigma(x):.0f}" for x in e) + "   without a = 0.135 fm: " + " / ".join(f"{sigma(x, cA):.0f}" for x in e))


if __name__ == "__main__":
    report(INPUT, "present")
    report(INPUT, "planned", {})
    report(INPUT, "pB754 400, pB770 500", {"pB754": 400, "pB770": 500})
    report(INPUT, "+ cC 480", {"pB754": 400, "pB770": 500, "cC540": 480, "cC560": 480})
    report(INPUT, "every public configuration", {"pB754": 450, "pB770": 800, "pB727": 400, "pB700": 369, "cC540": 480, "cC560": 480, "cA825": 800, "cA800": 800})
    # Same, with every n multiplied, and with the fixed-window statistical error alone (workflows/error_scaling.py: 1/sqrt(N) holds there)
    only = {k: (v[0], v[1], v[2], v[3], v[4], 0.0 if v[4] is not None else None) for k, v in INPUT.items()}
    report(only, "statistical part only, present")
    report(only, "statistical part only, planned", {})
