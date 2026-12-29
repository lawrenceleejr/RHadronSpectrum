import json

import numpy as np
import pytest

from rhadron.analysis import spectrum
from tests.unit.test_combined import ENS, HBARC, M_PI_PHYS

TRUE = {"0m": 30.0, "1m": 40.0, "0p": 400.0, "1p": 420.0, "8_1o2": 700.0, "8_3o2": 750.0, "1_1o2": 600.0}


def value(c, action):
    f = c.split("/")
    v = TRUE[f[-1]] + (100.0 * {"ud": 0, "us": 1, "ss": 2}[f[2]] if f[0] == "rmeson_x" else 0)
    return v + (6.0 if action == "HYP1" else 0.0)


def files(tmp, blinded=False, ens=ENS):
    rng, out = np.random.default_rng(3), []
    for tag, a, L, m in ens:
        r, ch = 0.5 / a, {}
        for c in spectrum.CHANNELS:
            for act in ("HYP2", "HYP1"):
                y = (value(c, act) * 0.5 / HBARC + 0.05 * ((0.5 * m / HBARC) ** 2 - (0.5 * M_PI_PHYS / HBARC) ** 2) + 1.5 / r ** 2) / r
                e = 10 * 0.5 / HBARC / r
                j = rng.standard_normal(50)
                j = y + (j - j.mean()) * e / np.sqrt(49 / 50 * ((j - j.mean()) ** 2).sum())
                ch[f"{act}/{c}"] = dict(a_dE_vs_gluelump_blinded=y, dE_stat=e, dE_syst=0.0, dE_jk=j.tolist())
        p = tmp / f"{tag}.json"
        p.write_text(json.dumps(dict(blinded=blinded, channels=ch)))
        out.append(dict(tag=tag, m4=str(p), r0a=r, r0a_err=.003 * r, ampi=m * a / HBARC, ampi_err=.002 * m * a / HBARC, L=L))
    return out


def test_recovers_truth(tmp_path):
    E = files(tmp_path)
    ref = E[2]
    q = spectrum.run(E, dict(ref=ref, alt={**ref, "tag": "pB754s"}), nmc=20)
    for c, v in q["channels"].items():
        assert abs(v["S_MeV"] - value(c, "HYP2")) < 25, c  # the model average contains the form without a^2
        assert abs(v["err_action_MeV"] - 6) < 1.0
        assert abs(v["strange_direct_MeV"][0]) < 1e-6 and v["err_total_MeV"] >= v["err_fit_MeV"]
    us = q["channels"]["rmeson_x/l1/us/0m"]
    assert abs(us["err_strange_MeV"] - abs(spectrum.ms_fraction()) * 100) < 1
    assert q["channels"]["rmeson_x/l1/ud/0m"]["threshold"]["status"].startswith("below")
    assert q["lightest"] == "R-glueball"
    d = q["Delta_conv"]
    assert d["baryon"].endswith("1_1o2") and abs(d["Delta_MeV"] - (600 - 30 + 138.0 - 938.9)) < 25 and d["favours"] == "R-baryon"


def test_refuses_blinded(tmp_path):
    with pytest.raises(RuntimeError):
        spectrum.run(files(tmp_path, blinded=True), nmc=10)


def test_wording():
    assert spectrum.category(100, 30) == "resolved" and spectrum.category(-70, 30) == "favoured"
    assert spectrum.category(20, 40).startswith("degenerate within 100")
    assert -0.3 < spectrum.ms_fraction() < -0.05
