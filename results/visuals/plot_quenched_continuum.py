"""Quenched continuum limit of R-hadron − R-glueball splittings at the physical pion mass.
Input: ../quenched_continuum.json (rhadron.analysis.continuum; β = 6.0 and 6.2, correlated chiral fits).
Figure 1 (quenched_continuum.pdf): small multiples, one panel per channel; x = (a/r0)², the two spacings,
  linear-in-a² extrapolation (line; diamond = continuum ± total error) and the constant-fit alternative (grey band at a = 0).
Figure 2 (quenched_continuum_levels_charge.pdf): level diagram, continuum values with electric charges.
Run with:  apptainer exec .../rhadron-v2.sif python3 plot_quenched_continuum.py   (from results/visuals)"""
import glob, json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
sty = glob.glob("/home/llee/.claude/skills/synced/*/tufte-plots/assets/tufte.mplstyle")
if sty: plt.style.use(sty[0])
MeV = 197.327 / 0.5
res = {(r["family"], r["channel"]): r for r in json.load(open("../quenched_continuum.json"))}
CH = "#a33b20"   # multiplet contains charged members
NE = "0.30"      # neutral only
states = [  # key, label, charges
    (("rmeson_x", "ud/1m"), r"$\tilde g q\bar q\ 1^-$", r"$\pm1,0$"),
    (("rmeson_x", "ud/0m"), r"$\tilde g q\bar q\ 0^-$", r"$\pm1,0$"),
    (("rmeson_x", "us/1m"), r"$\tilde g q\bar s\ 1^-$", r"$\pm1,0$"),
    (("rmeson_x", "us/0m"), r"$\tilde g q\bar s\ 0^-$", r"$\pm1,0$"),
    (("rmeson_x", "ss/1m"), r"$\tilde g s\bar s\ 1^-$", r"$0$"),
    (("rmeson_x", "ss/0m"), r"$\tilde g s\bar s\ 0^-$", r"$0$"),
    (("rbaryon_x", "1_1o2"), r"$\tilde g uds$ singlet $\frac{1}{2}$", r"$0$"),
    (("rbaryon_x", "8_1o2"), r"$\tilde g qqq$ octet $\frac{1}{2}$", r"$+1,0$"),
    (("rmeson_x", "ud/1p"), r"$\tilde g q\bar q\ 1^+$", r"$\pm1,0$"),
    (("rbaryon_x", "8_3o2"), r"$\tilde g qqq$ octet $\frac{3}{2}$", r"$+1,0$"),
]

# ---- Figure 1: small multiples ------------------------------------------------------------------
fig, axes = plt.subplots(2, 5, figsize=(9.0, 3.8), sharex=True)
for ax, (key, lab, Q) in zip(axes.flat, states):
    r = res[key]
    col = NE if Q == r"$0$" else CH
    x = np.array(r["spacings"]["x"]); y = np.array(r["spacings"]["y"]) * MeV; e = np.array(r["spacings"]["err"]) * MeV
    y0, e0 = r["dE_MeV"], r["err_MeV"]
    xs = np.linspace(0, x.max(), 30)
    ys = y0 + (y[1] - y0) / x[1] * xs
    ax.plot(xs, ys, color=col, lw=0.7)
    c = r["constant"]
    ax.fill_between([-0.002, 0.002], c["dE_MeV"] - c["err_MeV"], c["dE_MeV"] + c["err_MeV"], color="0.55", alpha=0.35, lw=0)
    ax.errorbar(x, y, e, fmt="o", ms=3, color=col, elinewidth=0.8, capsize=0)
    ax.errorbar([0], [y0], [e0], fmt="D", ms=3, mfc="white", color=col, elinewidth=0.8, capsize=0)
    ax.axhline(0, color="0.8", lw=0.5, zorder=0)
    ax.set_title(lab + r"  $Q=$" + Q, fontsize=7.5, color=col, pad=2)
    lo, hi = min(y0 - e0, (y - e).min(), c["dE_MeV"] - c["err_MeV"]), max(y0 + e0, (y + e).max())
    ax.set_ylim(min(lo, -20) - 10, hi + 10)
    ax.spines["left"].set_bounds(min(lo, -20), hi)
    ax.spines["bottom"].set_bounds(0, x.max())
    ax.set_xticks([0, x[1], x[0]]); ax.set_xticklabels(["0", "6.2", "6.0"], fontsize=6.5)
    ax.tick_params(labelsize=6.5)
    for s in ("top", "right"): ax.spines[s].set_visible(False)
for ax in axes[1]: ax.set_xlabel(r"$(a/r_0)^2$  ($\beta$)", fontsize=7)
for ax in axes[:, 0]: ax.set_ylabel(r"$E-E_{\tilde g g}$ [MeV]", fontsize=7)
fig.text(0.01, -0.03, r"Quenched, physical $m_\pi$.  Circles: $\beta = 6.0, 6.2$; diamond: linear-in-$a^2$ continuum; "
         r"grey bar at $a=0$: constant fit (a$^2$-form alternative).  Red: multiplet has charged members.",
         fontsize=6.5, color="0.4")
fig.tight_layout(w_pad=0.6, h_pad=0.8)
fig.savefig("quenched_continuum.pdf", bbox_inches="tight")
fig.savefig("quenched_continuum.png", dpi=200, bbox_inches="tight")

# ---- Figure 2: level diagram with charges ------------------------------------------------------
lv = [(None, r"$\tilde g g$", r"$0$")] + states
fig, ax = plt.subplots(figsize=(6.2, 3.6))
for i, (key, lab, Q) in enumerate(lv):
    col = NE if Q == r"$0$" else CH
    if key is None:
        y, e, yc = 0.0, 0.0, None
    else:
        y, e, yc = res[key]["dE_MeV"], res[key]["err_MeV"], res[key]["constant"]
    ax.hlines(y, i - 0.32, i + 0.32, color=col, lw=2.0)
    if e:
        ax.fill_between([i - 0.32, i + 0.32], y - e, y + e, color=col, alpha=0.12, lw=0)
    if yc:
        ax.errorbar([i + 0.42], [yc["dE_MeV"]], [yc["err_MeV"]], fmt="_", ms=6, color="0.5", elinewidth=0.8, capsize=0)
    ax.text(i, y + max(e, 8) + 8, r"$Q=$" + Q, ha="center", va="bottom", fontsize=7, color=col,
            fontweight="normal" if Q == r"$0$" else "bold")
ax.axhline(0, color="0.85", lw=0.5, zorder=0)
ax.set_xticks(range(len(lv)))
ax.set_xticklabels([s[1] for s in lv], rotation=35, ha="right", fontsize=7.5)
ax.set_ylabel(r"$E - E_{\tilde g g}$, quenched continuum, phys. $m_\pi$ [MeV]", fontsize=8)
ax.set_xlim(-0.6, len(lv) - 0.3)
for s in ("top", "right"): ax.spines[s].set_visible(False)
ax.tick_params(axis="x", length=0)
ax.text(-0.55, 760, r"bar $\pm$ band: linear in $a^2$;  grey tick: constant fit", color="0.45", fontsize=7)
ax.text(-0.55, 715, "red: contains charged members (anti-R-baryons opposite charge)", color=CH, fontsize=7)
fig.savefig("quenched_continuum_levels_charge.pdf", bbox_inches="tight")
fig.savefig("quenched_continuum_levels_charge.png", dpi=200, bbox_inches="tight")
print("ok")
