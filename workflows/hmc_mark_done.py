"""Mark HMC DAG nodes DONE when the stream's checkpoint already reached their UNTIL trajectory.

    python workflows/hmc_mark_done.py <old.dag> <new.dag>

For DAGs whose DAGMan was removed without writing a rescue file.  Node definitions are copied unchanged."""
import os
import re
import sys

import h5py


def main(src, dst):
    L = open(src).read().splitlines()
    var = {m.group(1): m.group(2) for m in (re.match(r"VARS (\S+) (.*)", l) for l in L) if m}
    get = lambda n, k: re.search(rf'\b{k}="([^"]*)"', var[n]).group(1)
    traj, done, todo, out = {}, 0, {}, []
    for l in L:
        m = re.match(r"JOB (\S+) (\S+)( DONE)?\s*$", l)
        if m:
            n, iwd = m.group(1), get(m.group(1), "IWD")
            if iwd not in traj:
                tag = os.path.basename(os.path.dirname(iwd))
                with h5py.File(f"{iwd}/out/{tag}_{os.path.basename(iwd)}_ckpt.h5", "r") as f:
                    traj[iwd] = int(f.attrs["traj"])
            fin = traj[iwd] >= int(get(n, "UNTIL"))
            l = f"JOB {n} {m.group(2)}" + (" DONE" if fin else "")
            done += fin
            if not fin:
                todo.setdefault(iwd, []).append(n)
        out.append(l)
    open(dst, "w").write("\n".join(out) + "\n")
    for iwd, t in sorted(traj.items()):
        print(iwd, "checkpoint", t, "next", (todo.get(iwd) or ["complete"])[0], "remaining", len(todo.get(iwd, [])))
    print(done, "DONE of", len(var))


if __name__ == "__main__":
    main(*sys.argv[1:3])
