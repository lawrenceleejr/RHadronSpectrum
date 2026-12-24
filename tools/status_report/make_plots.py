"""Status plots for the 12-hour progress report. One panel per file, Tufte style.

Reads committed results from the execution branch with `git show`; counts come from progress.json.
Never plots blinded central values: for dynamical ensembles only errors are shown.
Usage: python3 make_plots.py OUTDIR
"""
import json
import pathlib
import subprocess
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BRANCH = "origin/claude/osg-execution"
HERE = pathlib.Path(__file__).resolve().parent
OUT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".")
OUT.mkdir(parents=True, exist_ok=True)
INK, MUTED, RED = "0.15", "0.55", "#a33b20"
plt.rcParams.update({"font.family": "serif", "font.serif": ["cmr10"], "mathtext.fontset": "cm",
                     "axes.formatter.use_mathtext": True, "axes.unicode_minus": False,
                     "font.size": 9, "axes.linewidth": 0.6, "xtick.major.width": 0.6})


def show(path):
    return json.loads(subprocess.check_output(["git", "-C", str(HERE), "show", f"{BRANCH}:{path}"]))


def bare(ax, left=False):
    for s in ("top", "right") + (() if left else ("left",)):
        ax.spines[s].set_visible(False)


def save(fig, name):
    fig.savefig(OUT / f"{name}.pdf", bbox_inches="tight")
    fig.savefig(OUT / f"{name}.png", dpi=220, bbox_inches="tight")
    plt.close(fig)


def progress(p):
    """Measured / planned configurations per public ensemble."""
    fig, ax = plt.subplots(figsize=(5.4, 3.0))
    ens = p["ensembles"]
    for i, e in enumerate(ens):
        y = -i
        ax.text(-8, y, e["label"], ha="right", va="center", color=INK)
        ax.plot([0, e["planned"]], [y, y], color="0.85", lw=0.8, zorder=0)
        ax.plot([e["planned"]] * 2, [y - 0.22, y + 0.22], color=MUTED, lw=0.8)
        for key, dy, col in (("quark", 0.16, INK), ("glue", -0.16, RED)):
            if e[key] is not None:
                ax.plot([0, e[key]], [y + dy] * 2, color=col, lw=2.2, solid_capstyle="butt")
                ax.text(e[key] + 3, y + dy, str(e[key]), color=col, va="center", fontsize=7.5)
        if e["quark"] is None and e["glue"] is None:
            state = "downloading" if e["downloaded"] is None else "jobs submitted, no count yet"
            ax.text(3, y + 0.05, state, color=MUTED, va="bottom", fontsize=7.5)
        ax.text(e["planned"] + 4, y, f"{e['planned']} planned", color=MUTED, va="center", fontsize=7.5)
    ax.text(0, 1.0, "R-mesons and R-baryons", color=INK, fontsize=8.5)
    ax.text(118, 1.0, "R-glueball", color=RED, fontsize=8.5)
    ax.set_ylim(-len(ens) + 0.5, 1.4)
    ax.set_xlim(0, 235)
    ax.set_yticks([])
    ax.set_xticks([0, 100, 200])
    ax.spines["bottom"].set_bounds(0, 200)
    ax.set_xlabel(f"Configurations measured  ({p['as_of']})")
    bare(ax)
    save(fig, "progress")


def precision(p):
    """Total error on the key splitting against the target. Errors only (blinded)."""
    rows, target = p["sigma_S_MeV"], p["sigma_target_MeV"]
    fig, ax = plt.subplots(figsize=(5.4, 1.9))
    for i, r in enumerate(rows):
        fc = r["kind"] == "forecast"
        ax.text(-1.5, -i, r["label"], ha="right", va="center", color=INK)
        if r["value"] is None:
            ax.text(1, -i, "no usable fit yet", va="center", color=MUTED, fontsize=8)
            continue
        ax.plot(r["value"], -i, "o", ms=5.5, mfc="white" if fc else INK, mec=INK, mew=0.9)
        ax.text(r["value"] + 1.6, -i, str(r["value"]), va="center", color=INK)
    ax.plot([target] * 2, [-len(rows) + 0.5, 0.55], color=RED, lw=0.8, zorder=0)
    ax.text(target, 0.65, f"target {target}", color=RED, ha="center", va="bottom")
    ax.set_ylim(-len(rows) + 0.4, 1.1)
    ax.set_xlim(0, 60)
    ax.set_yticks([])
    ax.set_xticks([0, 20, 40, 60])
    ax.set_xlabel("Error on lightest R-meson $-$ R-glueball [MeV]")
    bare(ax)
    save(fig, "precision")


CHANNELS = [
    ("rmeson_x", "ud/1m", r"$\tilde g q\bar q\ 1^-$"), ("rmeson_x", "ud/0m", r"$\tilde g q\bar q\ 0^-$"),
    ("rmeson_x", "us/1m", r"$\tilde g q\bar s\ 1^-$"), ("rmeson_x", "us/0m", r"$\tilde g q\bar s\ 0^-$"),
    ("rmeson_x", "ss/1m", r"$\tilde g s\bar s\ 1^-$"), ("rmeson_x", "ss/0m", r"$\tilde g s\bar s\ 0^-$"),
    ("rbaryon_x", "1_1o2", r"$\tilde g uds$ singlet"), ("rmeson_x", "ud/1p", r"$\tilde g q\bar q\ 1^+$"),
    ("rbaryon_x", "8_1o2", r"$\tilde g qqq$ octet $\frac{1}{2}$"),
    ("rbaryon_x", "8_3o2", r"$\tilde g qqq$ octet $\frac{3}{2}$")]


def spectrum():
    """Quenched continuum level diagram; the two a^2 forms are shown side by side."""
    res = {(r["family"], r["channel"]): r for r in show("results/quenched_continuum_v2.json")}
    fig, ax = plt.subplots(figsize=(6.2, 3.7))
    ax.axhline(0, color="0.8", lw=0.6, zorder=0)
    ax.plot([-0.3, 0.3], [0, 0], color=RED, lw=2.2)
    ends = []
    for i, (fam, ch, _) in enumerate(CHANNELS, 1):
        r = res[fam, ch]
        c = r["constant"]
        ax.errorbar(i - 0.13, c["dE_MeV"], c["err_MeV"], fmt="o", ms=4, color=INK, elinewidth=1.1, capsize=0)
        ax.errorbar(i + 0.13, r["dE_MeV"], r["err_MeV"], fmt="o", ms=4, mfc="white", color=MUTED,
                    elinewidth=0.8, capsize=0)
        ends += [r["dE_MeV"] - r["err_MeV"], r["dE_MeV"] + r["err_MeV"]]
    ax.set_xticks(range(len(CHANNELS) + 1))
    ax.set_xticklabels([r"$\tilde g g$ (R-glueball)"] + [c[2] for c in CHANNELS], rotation=35, ha="right")
    ax.tick_params(axis="x", length=0)
    ax.set_ylabel("Energy above the R-glueball [MeV]")
    ax.set_yticks([t for t in range(-1000, 1001, 200) if min(ends) <= t <= max(ends)])
    ax.spines["left"].set_bounds(min(ends), max(ends))
    ax.spines["bottom"].set_visible(False)
    ax.text(-0.3, 720, "filled: no lattice-spacing dependence assumed", color=INK, fontsize=8)
    ax.text(-0.3, 665, "open: extrapolated linearly in $a^2$", color=MUTED, fontsize=8)
    bare(ax, left=True)
    save(fig, "spectrum_quenched")


if __name__ == "__main__":
    prog = json.loads((HERE / "progress.json").read_text())
    progress(prog)
    precision(prog)
    spectrum()
    print("wrote", OUT)
