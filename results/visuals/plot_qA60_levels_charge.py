"""Quenched beta=6.0 R-hadron levels at the physical pion mass relative to the R-glueball, with the
electric charges of each multiplet (gluino Q = 0, so Q is the light-quark charge).  Isospin symmetric
lattice: members of a multiplet are degenerate here (real splittings ~ few MeV, not computed).
Input: results/qA60_M4_v2_chiral.json.  One panel, Tufte style."""
import glob, json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
sty = glob.glob("/home/llee/.claude/skills/synced/*/tufte-plots/assets/tufte.mplstyle")
if sty: plt.style.use(sty[0])
MeV = 197.327 / 0.5
res = {(r["family"], r["channel"]): r for r in json.load(open("../qA60_M4_v3_chiral_corr.json"))}
# (key, label, charges, neutral-only?)
states = [
    (None, r"$\tilde g g$", "R-glueball", r"$0$"),
    (("rmeson_x", "ud/1m"), r"$\tilde g q\bar q\ 1^-$", r"$\tilde g u\bar d,\ \tilde g\frac{u\bar u-d\bar d}{\sqrt2},\ \tilde g d\bar u$", r"$\pm1,\,0$"),
    (("rmeson_x", "ud/0m"), r"$\tilde g q\bar q\ 0^-$", r"$\tilde g u\bar d,\ \tilde g\frac{u\bar u-d\bar d}{\sqrt2},\ \tilde g d\bar u$", r"$\pm1,\,0$"),
    (("rmeson_x", "us/0m"), r"$\tilde g q\bar s\ 0^-$", r"$\tilde g u\bar s,\ \tilde g d\bar s$ (+ c.c.)", r"$\pm1,\,0$"),
    (("rmeson_x", "us/1m"), r"$\tilde g q\bar s\ 1^-$", r"$\tilde g u\bar s,\ \tilde g d\bar s$ (+ c.c.)", r"$\pm1,\,0$"),
    (("rmeson_x", "ss/0m"), r"$\tilde g s\bar s\ 0^-$", r"$\tilde g s\bar s$", r"$0$"),
    (("rmeson_x", "ss/1m"), r"$\tilde g s\bar s\ 1^-$", r"$\tilde g s\bar s$", r"$0$"),
    (("rbaryon_x", "1_1o2"), r"$\tilde g uds$ singlet $\frac{1}{2}$", r"$\tilde g uds$", r"$0$"),
    (("rbaryon_x", "8_1o2"), r"$\tilde g qqq$ octet $\frac{1}{2}$", r"$\tilde g uud,\ \tilde g udd$", r"$+1,\,0$"),
]
fig, ax = plt.subplots(figsize=(5.6, 3.6))
for i, (key, lab, content, Q) in enumerate(states):
    y, e = (0.0, 0.0) if key is None else (res[key]["dE_r0"] * MeV, res[key]["err_r0"] * MeV)
    charged = Q != r"$0$"
    col = "#a33b20" if charged else "0.35"
    ax.hlines(y, i - 0.32, i + 0.32, color=col, lw=2.0)
    if e:
        ax.fill_between([i - 0.32, i + 0.32], y - e, y + e, color=col, alpha=0.13, lw=0)
    ax.text(i, y + max(e, 8) + 8, r"$Q=$" + Q, ha="center", va="bottom", fontsize=7.5, color=col,
            fontweight="bold" if charged else "normal")
ax.axhline(0, color="0.8", lw=0.5, zorder=0)
ax.axhline(138, color="0.8", lw=0.5, ls=":", zorder=0)
ax.text(len(states) - 0.5, 141, r"$m_\pi$ above $\tilde g g$", fontsize=7, color="0.55", ha="right", va="bottom")
ax.set_xticks(range(len(states)))
ax.set_xticklabels([s[1] for s in states], rotation=35, ha="right", fontsize=7.5)
ax.set_ylabel(r"$E - E_{\tilde g g}$ at physical $m_\pi$  [MeV]")
ax.set_xlim(-0.6, len(states) - 0.4)
ax.set_ylim(-30, 620)
for s in ("top", "right"): ax.spines[s].set_visible(False)
ax.tick_params(axis="x", length=0)
ax.text(-0.55, 600, "neutral", color="0.35", fontsize=8)
ax.text(-0.55, 570, "contains charged members", color="#a33b20", fontsize=8, fontweight="bold")
ax.text(-0.55, 540, "anti-R-baryons: opposite charge; lattice is isospin-symmetric", color="0.5", fontsize=6.5)
fig.savefig("qA60_levels_charge.pdf", bbox_inches="tight")
fig.savefig("qA60_levels_charge.png", dpi=200, bbox_inches="tight")
print("ok")
