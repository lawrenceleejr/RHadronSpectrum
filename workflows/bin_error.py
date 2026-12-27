"""Statistical error of the splitting against the bin size (fixed windows, diagonal weights; errors only, nothing is unblinded).

    PYTHONPATH=<repo> python3 workflows/bin_error.py <tag> <MeV per lattice unit> [min cfg]   (rhadron-gen image)"""
import glob
import sys

import numpy as np

from rhadron.analysis.gluelump import binned, fit_corr, jackknife_samples, principal_correlator
from rhadron.analysis.m4 import exceptional_configs, load_glue, load_quark

tag, k, lo = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 0
fs = sorted(glob.glob(f"/scratch/llee/rhadron/data/{tag}/quark/out/*_quark.h5"))
D = load_quark(fs, exceptional_configs(fs))
K = sorted(x for x in set.intersection(*[set(v) for v in D.values()]) if x[1] >= lo)
g = load_glue(tag, K, "HYP2")
K = [x for x in K if x in g]


def pc(b):
    C = np.array([b[x] for x in K])
    return principal_correlator(.5 * (C + np.conj(C.swapaxes(2, 3))).real, 1, 2)[0].real


def Ej(p, w, b):
    s, t = binned(p, [(a, c, 0.) for a, c in K], b), np.arange(w[0], w[1] + 1)
    cov = np.diag(np.diag(np.cov(s, rowvar=False) / len(s)))
    p0 = fit_corr(s.mean(0), cov, t, 1)[0]
    return np.array([fit_corr(x, cov, t, 1, p0=p0)[0][1] for x in jackknife_samples(s)])


err = lambda d: k * float(((len(d) - 1) / len(d) * ((d - d.mean()) ** 2).sum()) ** .5)
G, M = pc(g), {j: pc(D[f"HYP2/rmeson_x/l1/ud/{j}"]) for j in ("0m", "1m")}
for wm, wg in (((3, 8), (3, 6)), ((4, 9), (4, 7))):
    for j in M:
        r = []
        for b in (1, 2, 4, 8, 12):
            a, c = Ej(M[j], wm, b), Ej(G, wg, b)
            r.append("bin %d: %.0f / %.0f / %.0f;" % (b, err(a - c), err(a), err(c)))
        print(tag, len(K), j, wm, wg, "splitting / meson / R-glueball", " ".join(r))
