"""How the errors on S fall with the number of configurations: evenly thinned subsets of one ensemble (errors only, nothing unblinded).
Fixed windows (meson [4,9], R-glueball [3,6]) against the frozen procedure (S/N cut, onset, AIC average).

    PYTHONPATH=<repo> python3 workflows/error_scaling.py <tag> <MeV per lattice unit>   (in the rhadron-gen image)"""
import glob
import sys

import numpy as np

from rhadron.analysis.gluelump import binned, fit_corr, jackknife_samples, principal_correlator
from rhadron.analysis.m4 import GLUE_SN_MIN, channel_energy, exceptional_configs, load_glue, load_quark

tag, k = sys.argv[1], float(sys.argv[2])
fs = sorted(glob.glob(f"/scratch/llee/rhadron/data/{tag}/quark/out/*_quark.h5"))
D = load_quark(fs, exceptional_configs(fs))
g = load_glue(tag, sorted(set.intersection(*[set(v) for v in D.values()])), "HYP2")
K = sorted(g)


def jkerr(d):
    return float(((len(d) - 1) / len(d) * ((d - d.mean()) ** 2).sum()) ** .5)


def fixed(byk, keys, w):
    C = np.array([byk[x] for x in keys])
    pc, _ = principal_correlator(.5 * (C + np.conj(C.swapaxes(2, 3))).real, 1, 2)
    s, t = binned(pc.real, [(a[0], a[1], 0.) for a in keys], 2), np.arange(w[0], w[1] + 1)
    cov = np.cov(s, rowvar=False) / len(s)
    p = fit_corr(s.mean(0), cov, t, 1)[0]
    return np.array([fit_corr(j, cov, t, 1, p0=p)[0][1] for j in jackknife_samples(s)])


for step in (8, 4, 2, 1):
    for j in ("0m", "1m"):
        m, R = D[f"HYP2/rmeson_x/l1/ud/{j}"], []
        for off in range(min(step, 4)):
            q = K[off::step]
            try:
                r, h = channel_energy(m, q), channel_energy(g, q, sn_min=GLUE_SN_MIN)
                R.append((jkerr(fixed(m, q, (4, 9)) - fixed(g, q, (3, 6))), jkerr(r["Ej"] - h["Ej"]), float(np.hypot(r["syst"], h["syst"]))))
            except Exception as e:  # noqa: BLE001
                print("  failed", step, off, j, type(e).__name__, e)
        if R:
            a = k * np.array(R)
            print(f"{tag} {j} n {len(K) // step:4d} subsets {len(R)} | fixed windows stat {a[:, 0].mean():5.1f} | frozen procedure stat "
                  f"{a[:, 1].mean():5.1f} window {a[:, 2].mean():5.1f} (range {a[:, 2].min():.0f}-{a[:, 2].max():.0f})", flush=True)
