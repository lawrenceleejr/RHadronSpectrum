"""Quenched beta=6.0 (correlated chiral fit, jackknife covariance; band = stat (refits) + fit-window syst): splitting of the lightest R-mesons to the R-glueball vs (r0 m_pi)^2, linear
extrapolation to the physical pion mass (results/qA60_M4_v2_unblinded.json).  One panel, Tufte style."""
import glob, json, re, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
sty = glob.glob("/home/llee/.claude/skills/synced/*/tufte-plots/assets/tufte.mplstyle")
if sty: plt.style.use(sty[0])
r0, MeV = 5.368, 197.327 / 0.5
new = json.load(open("../qA60_M4_v3_unblinded.json"))
sys.path.insert(0, "../..")
from rhadron.analysis.chiral import jk_cov, fit_line
mpi = {"l1": 0.39631366, "l2": 0.30388673, "l3": 0.24627820}
x = {k: (v * r0) ** 2 for k, v in mpi.items()}
xphys = 0.35 ** 2
fig, ax = plt.subplots(figsize=(4.2, 3.0))
ax.axhline(0, color="0.6", lw=0.6)
ax.text(2.0, 0.02 * MeV, r"R-glueball $\tilde g g$  $Q=0$", color="0.45", fontsize=8, va="bottom")
for ch, col, lab, dy in (("ud/1m", "#1f4e79", r"$\tilde g q\bar q$ $1^-$  $Q=\pm1,0$", 14), ("ud/0m", "#7aa6d6", r"$\tilde g q\bar q$ $0^-$  $Q=\pm1,0$", -2),
                         ("us/1m", "#a33b20", r"$\tilde g q\bar s$ $1^-$  $Q=\pm1,0$", -12)):
    ls = ("l1", "l2", "l3")
    X = np.array([x[l] for l in ls])
    S = np.array([np.asarray(new["channels"][f"HYP2/rmeson_x/{l}/{ch}"]["dE_jk"]) * r0 * MeV for l in ls])
    syst = np.array([new["channels"][f"HYP2/rmeson_x/{l}/{ch}"]["dE_syst"] * r0 * MeV for l in ls])
    Y, C = S.mean(axis=1), jk_cov(S)
    E = np.sqrt(np.diag(C) + syst ** 2)
    p, W = fit_line(X, Y, np.linalg.inv(C))          # correlated fit (jackknife covariance)
    xs = np.linspace(xphys, X.max(), 50)
    U = np.vstack([np.ones_like(xs), xs]).T
    jk = np.array([U @ (W @ S[:, j]) for j in range(S.shape[1])])   # refits per jackknife sample
    n = jk.shape[0]
    es = np.sqrt((n - 1) / n * np.sum((jk - jk.mean(axis=0)) ** 2, axis=0) + (U @ W @ syst) ** 2)
    ys = U @ p
    ax.fill_between(xs, ys - es, ys + es, color=col, alpha=0.12, lw=0)
    ax.plot(xs, ys, color=col, lw=0.8)
    ax.errorbar(X, Y, E, fmt="o", ms=3.5, color=col, elinewidth=0.8, capsize=0)
    ax.errorbar([xphys], [ys[0]], [es[0]], fmt="D", ms=3.5, mfc="white", color=col, elinewidth=0.8, capsize=0)
    ax.text(X.max() + 0.08, Y[np.argmax(X)] + dy, lab, color=col, fontsize=8, va="center")
ax.axvline(xphys, color="0.75", lw=0.5, ls=":")
ax.text(xphys + 0.05, ax.get_ylim()[1] * 0.95, r"physical $m_\pi$", color="0.5", fontsize=7, va="top")
ax.set_xlabel(r"$(r_0 m_\pi)^2$")
ax.set_ylabel(r"$E - E_{\rm R\text{-}glueball}$  [MeV]")
ax.set_xlim(0, 6.6)
for s in ("top", "right"): ax.spines[s].set_visible(False)
fig.savefig("qA60_chiral_rmeson.pdf", bbox_inches="tight")
fig.savefig("qA60_chiral_rmeson.png", dpi=200, bbox_inches="tight")
print("ok")
