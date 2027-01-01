"""Write configs/combined_inputs.json for rhadron.analysis.spectrum: which M4 file, r0/a, a m_pi and L enter for each ensemble.  Reads no R-hadron energy.

    ~/rhadron_venv/bin/python workflows/combined_inputs.py

The UNBLINDED files are named results/<tag>_M4_unblinded.json and do not exist before the unblinding; `blinded` names the final blinded fit whose options they repeat."""
import json
import os

FINAL = {"pB700": ("v5", "--min-cfg=281"), "pB727": ("v7", ""), "pB754": ("v9", ""), "pB770": ("v10", ""), "cC540": ("v6", ""), "cC560": ("v7", ""),
         "cA825": ("v3", ""), "cA800": ("v3", "")}  # None: not final yet
L = {"p": 32, "cC": 28, "cA": 16}
# Amendment 5, MeV: sqrt(e8^2 - e2^2) of the R-glueball in window [4,7] at the final sample
EXTRA = {"pB700": 9.0, "pB727": 7.5, "pB754": 8.0, "pB770": 6.1}
r0 = json.load(open("results/r0_v2.json"))["ensembles"]
lm = json.load(open("results/light_masses.json"))
out = []
for t, (v, opt) in FINAL.items():
    r = r0[t]
    e = dict(tag=t, m4=f"results/{t}_M4_unblinded.json", blinded=f"results/{t}_M4_blinded_{v}.json" if v else None, options=opt, r0a=r["r0_a"],
             r0a_err=round((r["stat"] ** 2 + r["plateau_syst"] ** 2) ** .5, 4), ampi=lm[t]["pi"]["am"], ampi_err=lm[t]["pi"]["err"], L=L.get(t[:2], L.get(t[0])))
    if t in EXTRA:
        e["glue_extra"] = None if EXTRA[t] is None else round(EXTRA[t] / (394.654 * r["r0_a"]), 6)
    assert v is None or os.path.exists(e["blinded"]), e["blinded"]
    out.append(e)
json.dump(dict(final=all(FINAL[t][0] for t in FINAL), ensembles=out, strange=None), open("configs/combined_inputs.json", "w"), indent=1)
for e in out:
    print(e["tag"], {k: e[k] for k in ("r0a", "r0a_err", "ampi", "ampi_err", "L")}, "m_pi L = %.1f" % (e["ampi"] * e["L"]), e.get("glue_extra"), e["blinded"])
