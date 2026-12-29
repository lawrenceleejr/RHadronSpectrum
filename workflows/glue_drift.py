"""Does the R-glueball energy change along the Markov chain?  Differences only (nothing is unblinded); every R-glueball file is used.

    PYTHONPATH=<repo> python3 workflows/glue_drift.py <tag> <MeV per lattice unit> [min cfg]   (rhadron-gen image)"""
import glob
import re
import sys

import numpy as np

from rhadron.analysis.gluelump import binned, fit_corr, jackknife_samples, principal_correlator
from rhadron.analysis.m4 import load_glue

tag, k, lo = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 0
K = sorted((int(a), int(b)) for a, b in (re.search(r"_s(\d+)_c(\d+)_glue", f).groups() for f in glob.glob(f"/scratch/llee/rhadron/data/{tag}/s*/out/*_glue.h5")) if int(b) >= lo)
g = load_glue(tag, K, "HYP2")
K = [x for x in K if x in g]
C = np.array([g[x] for x in K])
pc = principal_correlator(.5 * (C + np.conj(C.swapaxes(2, 3))).real, 1, 2)[0].real  # one common operator for all parts
st, cf = np.array([x[0] for x in K]), np.array([x[1] for x in K])


def E(m, w, b):
    s, t = binned(pc[m], [(a, c, 0.) for a, c in zip(st[m], cf[m])], b), np.arange(w[0], w[1] + 1)
    cov = np.diag(np.diag(np.cov(s, rowvar=False) / len(s)))
    p = fit_corr(s.mean(0), cov, t, 1)[0]
    j = np.array([fit_corr(x, cov, t, 1, p0=p)[0][1] for x in jackknife_samples(s)])
    return p[1] * k, k * float(((len(j) - 1) / len(j) * ((j - j.mean()) ** 2).sum()) ** .5)


half = np.zeros(len(K), int)
for s in np.unique(st):
    i = np.where(st == s)[0]
    half[i[len(i) // 2:]] = 1
print(tag, len(K), {int(s): int((st == s).sum()) for s in np.unique(st)})
for w in ((2, 5), (3, 6), (3, 7), (4, 7)):
    r = []
    for b in (1, 2, 4, 8):
        (a, ea), (c, ec) = E(half == 0, w, b), E(half == 1, w, b)
        r.append("bin %d %+.0f(%.0f)" % (b, a - c, np.hypot(ea, ec)))
    for s in np.unique(st):
        (a, ea), (c, ec) = E((half == 0) & (st == s), w, 2), E((half == 1) & (st == s), w, 2)
        r.append("| s%d %+.0f(%.0f)" % (s, a - c, np.hypot(ea, ec)))
    print(" ", w, "first - second half:", " ".join(r))
A = E(np.ones(len(K), bool), (3, 6), 2)[0]
for s in np.unique(st):
    q = np.array_split(np.where(st == s)[0], 6)
    print("  s%d sixths [3,6] minus all:" % s, " ".join("%+.0f(%.0f)" % (e - A, d) for e, d in (E(np.isin(np.arange(len(K)), x), (3, 6), 2) for x in q)))
ld = pc[:, 3:7] / pc[:, 3:7].mean(0) - 1
print("  autocorrelation lag 1-4 of C(4)-C(3) relative:", [round(float(np.mean([(lambda y: (y[:-l] * y[l:]).mean() / (y * y).mean())((ld[:, 1] - ld[:, 0])[st == s] - (ld[:, 1] - ld[:, 0])[st == s].mean()) for s in np.unique(st)])), 2) for l in (1, 2, 3, 4)])

# Possible causes.  (a) Measurement batches: files of the first and second part of the measurement time (their trajectories interleave), inside each half.
# (b) Plaquette: configurations above and below the median plaquette of their stream and half; times the plaquette difference of the halves.
import os  # noqa: E402

import h5py  # noqa: E402

P = [f"/scratch/llee/rhadron/data/{tag}/s{s}/out/{tag}_s{s}_c{c:04d}_glue.h5" for s, c in K]
mt = np.array([os.path.getmtime(p) for p in P])
pl = np.array([float(h5py.File(p, "r").attrs["plaq"]) for p in P])
new, high = mt > np.median(mt), np.zeros(len(K), bool)
for s in np.unique(st):
    for h in (0, 1):
        m = (st == s) & (half == h)
        high[m] = pl[m] > np.median(pl[m])
for lab, g2 in (("late - early measured", new), ("high - low plaquette", high)):
    for w in ((3, 6), (4, 7)):
        r = []
        for m, name in ((half >= 0, "all"), (half == 0, "first half"), (half == 1, "second half")):
            (a, ea), (c, ec) = E(g2 & m, w, 2), E(~g2 & m, w, 2)
            r.append("%s %+.0f(%.0f)" % (name, a - c, np.hypot(ea, ec)))
        print(" ", lab, w, " | ".join(r))
print("  plaquette: first - second half %+.1fe-5, high - low %+.1fe-5; measured early/late in halves %s" % (
    1e5 * (pl[half == 0].mean() - pl[half == 1].mean()), 1e5 * (pl[high].mean() - pl[~high].mean()),
    [(int((~new & (half == h)).sum()), int((new & (half == h)).sum())) for h in (0, 1)]))
