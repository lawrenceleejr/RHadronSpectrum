import json

import numpy as np
import pytest

from rhadron.analysis.combined import HBARC, M_PI_PHYS, fit, full, load_points

#        tag      a[fm]   L   m_pi
ENS = [("pB700", .0907, 32, 702), ("pB727", .0907, 32, 570), ("pB754", .0907, 32, 411), ("pB770", .0907, 32, 296),
       ("cC540", .070, 28, 700), ("cC560", .070, 28, 620), ("cA800", .120, 16, 700), ("cA825", .120, 16, 620)]


def make(D, c1, c2, err=25.0, rng=None, ens=ENS):
    P = []
    for tag, a, L, m in ens:
        r = 0.5 / a
        x, xp = (0.5 * m / HBARC) ** 2, (0.5 * M_PI_PHYS / HBARC) ** 2
        y = D * 0.5 / HBARC + c1 * (x - xp) + c2 / r ** 2
        e = err * 0.5 / HBARC
        P.append(dict(tag=tag, aE=(y + (e * rng.standard_normal() if rng else 0)) / r, aE_err=e / r, r0a=r,
                      r0a_err=0.005 * r, ampi=m * a / HBARC, ampi_err=0.002 * m * a / HBARC, L=L))
    return P


def test_exact_recovery():
    q = fit(make(60.0, 0.08, 2.0), nmc=50)
    d = {f["form"]: f["D_MeV"] for f in q["forms"]}
    assert set(d) == {"lin+a2", "lin", "lin+a2,drop-heaviest", "lin+a2+cubic"}
    for k in ("lin+a2", "lin+a2,drop-heaviest", "lin+a2+cubic"):
        assert abs(d[k] - 60.0) < 1e-6, k
    assert abs(d["lin"] - 60.0) > 5  # must be biased when a^2 effects are present


def test_coverage():
    rng = np.random.default_rng(5)
    pull = np.array([(q["D_MeV"] - 40.0) / q["err_MeV"] for q in
                     (fit(make(40.0, 0.08, 0.5, rng=rng), nmc=150, seed=i) for i in range(150))])
    assert abs(pull.mean()) < 0.35 and 0.55 < np.mean(np.abs(pull) < 1) < 0.92


def test_single_spacing_does_not_fit_a2():
    q = fit(make(60.0, 0.08, 0.0, ens=ENS[:4]), nmc=20)
    assert [f["form"] for f in q["forms"]] == ["lin"]


def test_small_volume_only_in_variant():
    q = full(make(60.0, 0.08, 0.5, ens=ENS + [("pB781", .0907, 32, 156)]), nmc=50)
    assert q["excluded_mpiL"] == ["pB781"] and "pB781" not in q["ensembles"]
    assert q["err_total_MeV"] >= q["err_MeV"]


def test_refuses_blinded(tmp_path):
    f = tmp_path / "m4.json"
    f.write_text(json.dumps({"blinded": True, "channels": {}}))
    with pytest.raises(RuntimeError):
        load_points([dict(tag="x", m4=str(f))], "rmeson_x/l1/ud/1m")


def test_without_coarse_is_reported_but_not_used():
    c = full(make(60.0, 0.08, 0.5), nmc=300)
    n = c["without_coarse"]
    assert len(c["ensembles"]) == 8 and n["ensembles"] == [e[0] for e in ENS if e[0][:2] != "cA"]
    assert n["err_MeV"] > c["err_MeV"]
    assert c["err_total_MeV"] == pytest.approx(np.sqrt(c["err_MeV"] ** 2 + c["err_scale_MeV"] ** 2 + c["err_fv_MeV"] ** 2))


def test_reported_without_unstable_and_glue_extra(tmp_path):
    q = full(make(60.0, 0.08, 2.0), nmc=50)
    assert "pB754" not in q["without_unstable"]["ensembles"] and len(q["without_unstable"]["ensembles"]) == len(ENS) - 1
    assert "pB754" in q["ensembles"] and abs(q["without_unstable"]["shift_MeV"]) < 25
    f = tmp_path / "m4.json"
    f.write_text(json.dumps({"blinded": False, "channels": {"HYP2/x": {"a_dE_vs_gluelump_blinded": 0.1, "dE_stat": 0.003, "dE_syst": 0.0}}}))
    e = dict(tag="pB754", m4=str(f))
    assert abs(load_points([e], "x")[0]["aE_err"] - 0.003) < 1e-12
    assert abs(load_points([{**e, "glue_extra": 0.004}], "x")[0]["aE_err"] - 0.005) < 1e-12
