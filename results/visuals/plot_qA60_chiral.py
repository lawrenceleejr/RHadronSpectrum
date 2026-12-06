"""Quenched beta=6.0: splitting of the lightest R-mesons to the R-glueball vs (r0 m_pi)^2, linear
extrapolation to the physical pion mass (results/qA60_M4_v2_unblinded.json).  One panel, Tufte style."""
import glob, json, re, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
sty = glob.glob("/home/llee/.claude/skills/synced/*/tufte-plots/assets/tufte.mplstyle")
if sty: plt.style.use(sty[0])
r0, MeV = 5.368, 197.327 / 0.5
new = json.load(open("../qA60_M4_v2_unblinded.json"))
mpi = {"l1": 0.39631366, "l2": 0.30388673, "l3": 0.24627820}
x = {k: (v * r0) ** 2 for k, v in mpi.items()}
xphys = 0.35 ** 2
fig, ax = plt.subplots(figsize=(4.2, 3.0))
ax.axhline(0, color="0.6", lw=0.6)
ax.text(2.0, 0.02 * MeV, r"R-glueball $\tilde g g$  $Q=0$", color="0.45", fontsize=8, va="bottom")
for ch, col, lab, dy in (("ud/1m", "#1f4e79", r"$\tilde g q\bar q$ $1^-$  $Q=\pm1,0$", 14), ("ud/0m", "#7aa6d6", r"$\tilde g q\bar q$ $0^-$  $Q=\pm1,0$", -2),
                         ("us/1m", "#a33b20", r"$\tilde g q\bar s$ $1^-$  $Q=\pm1,0$", -12)):
    pts = []
    for l in ("l1", "l2", "l3"):
        v = new["channels"][f"HYP2/rmeson_x/{l}/{ch}"]
        pts.append((x[l], v["a_dE_vs_gluelump_blinded"] * r0 * MeV, np.hypot(v["dE_stat"], v["dE_syst"]) * r0 * MeV))
    X, Y, E = map(np.array, zip(*pts))
    W = 1 / E ** 2; A = np.vstack([np.ones(3), X]).T
    cov = np.linalg.inv(A.T @ (A * W[:, None])); p = cov @ A.T @ (W * Y)
    xs = np.linspace(xphys, X.max(), 50); ys = p[0] + p[1] * xs
    es = np.sqrt(np.einsum("ij,jk,ik->i", np.vstack([np.ones_like(xs), xs]).T, cov, np.vstack([np.ones_like(xs), xs]).T))
    ax.fill_between(xs, ys - es, ys + es, color=col, alpha=0.12, lw=0)
    ax.plot(xs, ys, color=col, lw=0.8)
    ax.errorbar(X, Y, E, fmt="o", ms=3.5, color=col, elinewidth=0.8, capsize=0)
    yp, ep = p[0] + p[1] * xphys, np.sqrt(np.array([1, xphys]) @ cov @ np.array([1, xphys]))
    ax.errorbar([xphys], [yp], [ep], fmt="D", ms=3.5, mfc="white", color=col, elinewidth=0.8, capsize=0)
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
