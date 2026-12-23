"""Thermalisation cut from the plaquette history alone (independent of every measured spectrum quantity).

Rule (docs/precision_plan.md, Amendment 2): fit P(t) = P_inf + A exp(-(t - 500)/tau) to 50-trajectory block means of all
streams with t > 300.  The cut n is the smallest multiple of 100, >= 500, for which the fitted mean bias of the
trajectories after n is <= 1 statistical sigma of their mean plaquette (sigma from the scatter of the blocks).

    ~/rhadron_venv/bin/python workflows/therm_cut.py dB700 dB570 dC54 dC56"""
import glob
import json
import sys

import numpy as np

R = "/scratch/llee/rhadron/data"


def history(tag, s):
    d = {}
    for f in sorted(glob.glob(f"{R}/{tag}/s{s}/out/*hmc_log*.jsonl")):
        for line in open(f):
            try:
                r = json.loads(line)
                d[int(r["traj"])] = float(r["plaq"])
            except (ValueError, KeyError):
                pass
    k = np.array(sorted(d))
    return k, np.array([d[i] for i in k])


def relax(H, t0=300, block=50):
    X, Y = [], []
    for k, p in H:
        for a in range(t0, int(k.max()) - block + 2, block):
            X.append(a + block / 2)
            Y.append(p[(k > a) & (k <= a + block)].mean())
    X, Y, best = np.array(X), np.array(Y), None
    for tau in np.geomspace(30, 2000, 250):
        A = np.stack([np.ones_like(X), np.exp(-(X - 500) / tau)], 1)
        q, *_ = np.linalg.lstsq(A, Y, rcond=None)
        c = float(((A @ q - Y) ** 2).sum())
        if best is None or c < best[0]:
            best = (c, tau, q[1])
    c, tau, amp = best
    sd, out = np.sqrt(c / (len(X) - 3)), {}
    for n in range(500, 2000, 100):
        m = X > n
        if m.sum() < 4:
            break
        out[n] = abs(amp * np.exp(-(X[m] - 500) / tau).mean()) / (sd / np.sqrt(m.sum()))
    return tau, amp, out


if __name__ == "__main__":
    for tag in sys.argv[1:]:
        H = [h for h in (history(tag, s) for s in range(5)) if len(h[0])]
        tau, amp, b = relax(H)
        cut = next((n for n, v in b.items() if v <= 1.0), None)
        kept = [int(max(0, (k.max() - cut) // 10)) for k, _ in H] if cut else []
        print(f"{tag}: tau {tau:.0f} traj, A(500) {amp * 1e6:.0f}e-6, bias/sigma " +
              " ".join(f"{n}:{v:.1f}" for n, v in b.items()) + f" -> cut {cut}, kept per stream {kept} = {sum(kept)}")
