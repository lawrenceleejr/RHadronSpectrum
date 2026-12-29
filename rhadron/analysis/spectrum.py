"""Final table of the R-hadron spectrum: combined fit of every channel, static-action and strange-mass systematics, thresholds, Delta_conv.

Works only on UNBLINDED M4 files (combined.load_points refuses others); until then it is tested on synthetic files.  Rules: docs/precision_plan.md
(Definition of done, Amendments 1-8).  Splittings are relative to the R-glueball 1+-.

    python -m rhadron.analysis.spectrum configs/combined_inputs.json results/spectrum.json
"""
import json
import sys

import numpy as np

from rhadron.analysis import combined

M = {"pi": 138.0, "K": 495.6, "eta": 547.9, "N": 938.9}  # MeV, isospin averages (PDG)
MES, BAR = ("0m", "1m", "0p", "1p"), ("8_1o2", "8_3o2", "1_1o2")
CHANNELS = [f"rmeson_x/l1/{f}/{j}" for f in ("ud", "us", "ss") for j in MES] + [f"rbaryon_x/l1/{b}" for b in BAR]
# strong decay to the R-glueball plus the lightest hadron with the same flavour and baryon number
DECAY = {"ud": "pi", "us": "K", "ss": "eta", "rbaryon_x": "N"}
KS = dict(sim=0.13640, phys=0.13663, alt=0.13660)  # kappa_s of the PACS-CS sea, physical (0911.2561), pB754s
KUD_LIGHT = 0.13781  # nearly physical light quark: m_s - m_ud ~ 1/kappa_s - 1/kappa_ud


def ms_fraction():
    """Relative change of m_s - m_ud needed to reach the physical strange mass (negative: the simulated one is too heavy)."""
    return (1 / KS["phys"] - 1 / KS["sim"]) / (1 / KS["sim"] - 1 / KUD_LIGHT)


def difference(ensembles, a, b, action="HYP2"):
    """Points E(a) - E(b): jackknife difference (the R-glueball cancels), window errors in quadrature (an overestimate)."""
    out = []
    for e in ensembles:
        d = json.load(open(e["m4"]))
        if d["blinded"]:
            raise RuntimeError(f"{e['m4']} is blinded")
        A, B = (d["channels"][f"{action}/{c}"] for c in (a, b))
        j = np.array(A["dE_jk"]) - np.array(B["dE_jk"])
        n = len(j)
        stat2 = (n - 1) / n * ((j - j.mean()) ** 2).sum()
        out.append({**e, "aE": A["a_dE_vs_gluelump_blinded"] - B["a_dE_vs_gluelump_blinded"],
                    "aE_err": float(np.sqrt(stat2 + A["dE_syst"] ** 2 + B["dE_syst"] ** 2))})
    return out


def category(x, s):
    """Pre-committed wording: 3 sigma resolved, 2 sigma favoured, otherwise a 95 % bound."""
    r = abs(x) / s
    return "resolved" if r >= 3 else "favoured" if r >= 2 else f"degenerate within {abs(x) + 2 * s:.0f} MeV (95% CL)"


def total(q, *extra):
    return float(np.sqrt(q["err_total_MeV"] ** 2 + sum(x ** 2 for x in extra)))


def run(ensembles, strange=None, channels=CHANNELS, **kw):
    """strange: dict(ref, alt) of ensemble entries differing only in kappa_s (pB754, pB754s)."""
    res, both = {}, {a: {} for a in ("HYP2", "HYP1")}
    for c in channels:
        for a in both:
            both[a][c] = combined.full(combined.load_points(ensembles, c, a), **kw)
    for c in channels:
        q = both["HYP2"][c]
        res[c] = dict(S_MeV=q["D_MeV"], err_fit_MeV=q["err_MeV"], err_scale_MeV=q["err_scale_MeV"], err_fv_MeV=q["err_fv_MeV"],
                      err_action_MeV=abs(both["HYP1"][c]["D_MeV"] - q["D_MeV"]), combined=q)
    f = ms_fraction()
    for c in channels:  # Amendment 8: valence slope times the mistuning, also as the bound of the sea effect
        fam = c.split("/")
        j = fam[3] if fam[0] == "rmeson_x" else "1m"
        ud, us = (f"rmeson_x/l1/{x}/{j}" for x in ("ud", "us"))
        n = 2 if "/ss/" in c else 1
        res[c]["err_strange_MeV"] = abs(f) * n * abs(res[us]["S_MeV"] - res[ud]["S_MeV"]) if us in res and ud in res else 0.0
        if strange:
            (r,), (s,) = (combined.load_points([strange[k]], c) for k in ("ref", "alt"))
            g = (1 / KS["phys"] - 1 / KS["sim"]) / (1 / KS["alt"] - 1 / KS["sim"]) * combined.HBARC / 0.5
            d, e = (s["aE"] * s["r0a"] - r["aE"] * r["r0a"]) * g, float(np.hypot(s["aE_err"] * s["r0a"], r["aE_err"] * r["r0a"])) * g
            res[c]["strange_direct_MeV"] = [d, e]
            if abs(d) > 2 * e:
                res[c]["err_strange_MeV"] = max(res[c]["err_strange_MeV"], abs(d))
        res[c]["err_total_MeV"] = total(res[c]["combined"], res[c]["err_action_MeV"], res[c]["err_strange_MeV"])
        res[c]["vs_glueball"] = category(res[c]["S_MeV"], res[c]["err_total_MeV"])
        x = DECAY[fam[2] if fam[0] == "rmeson_x" else fam[0]]
        gap = res[c]["S_MeV"] - M[x]
        res[c]["threshold"] = dict(channel=f"R-glueball + {x}", gap_MeV=gap, status=("below" if gap < 0 else "above") + ", " + category(gap, res[c]["err_total_MeV"]))
    light = min((c for c in channels if c.startswith("rmeson_x/l1/ud")), key=lambda c: res[c]["S_MeV"], default=None)
    bar = min((c for c in channels if c.startswith("rbaryon_x")), key=lambda c: res[c]["S_MeV"], default=None)
    conv = None
    if light and bar:
        q, h = (combined.full(difference(ensembles, bar, light, a), **kw) for a in ("HYP2", "HYP1"))
        x, e = q["D_MeV"] + M["pi"] - M["N"], total(q, h["D_MeV"] - q["D_MeV"], res[light]["err_strange_MeV"])
        conv = dict(Delta_MeV=x, err_MeV=e, baryon=bar, meson=light, status=category(x, e), favours="R-baryon" if x < 0 else "R-meson")
    lightest = min([("R-glueball", 0.0)] + [(c, r["S_MeV"]) for c, r in res.items()], key=lambda t: t[1])
    return dict(lightest=lightest[0], relative_to_lightest_MeV={"R-glueball": -lightest[1], **{c: r["S_MeV"] - lightest[1] for c, r in res.items()}},
                channels=res, Delta_conv=conv)


if __name__ == "__main__":
    inp = json.load(open(sys.argv[1]))
    r = run(inp["ensembles"], inp.get("strange"))
    json.dump(r, open(sys.argv[2], "w"), indent=1)
    for c, v in r["channels"].items():
        print(f"{c:24s} {v['S_MeV']:+6.0f} +- {v['err_total_MeV']:4.0f} MeV  {v['vs_glueball']}  | {v['threshold']['channel']}: {v['threshold']['status']}")
    print("Delta_conv", r["Delta_conv"])
