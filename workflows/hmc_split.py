"""New HMC DAG for selected streams of an ensemble, with finished nodes marked DONE (see hmc_mark_done.py).

    ~/rhadron_venv/bin/python workflows/hmc_split.py <tag> <new dir name> s1 s2 s3

Use only for streams without a live node: two chains on one stream would overwrite each other's checkpoint."""
import os
import re
import subprocess
import sys

R = os.environ.get("RHADRON_DATA", "/scratch/llee/rhadron/data")


def main(tag, name, *streams):
    want, D = set(streams), f"{R}/{tag}/{name}"
    live = subprocess.check_output(["condor_q", "-const", f'regexp("^h_",DAGNodeName) && regexp("data/{tag}/",Iwd)',
                                    "-af", "DAGNodeName"]).decode().split()
    bad = [n for n in live if n.split("_")[1] in want]
    if bad:
        sys.exit(f"streams still have live nodes: {bad}")
    os.makedirs(D)
    tmp, new = f"{D}/all.tmp", f"{D}/{tag}_{''.join(streams)}_hmc.dag"
    here = os.path.dirname(os.path.abspath(__file__))
    print(subprocess.check_output([sys.executable, f"{here}/hmc_mark_done.py", f"{R}/{tag}/dag/{tag}_hmc.dag", tmp]).decode())
    keep = [f"# streams {streams} only (workflows/hmc_split.py)\n"]
    for line in open(tmp):
        n = set(re.findall(r"\bh_(s\d+)_\d+\b", line.split("NODE=")[0]))
        if n & want and not n <= want:
            sys.exit("line mixes streams: " + line)
        if n <= want:
            keep.append(line)
    os.remove(tmp)
    open(new, "w").writelines(keep)
    print(new, sum(k.startswith("JOB") for k in keep), "nodes", sum(" DONE" in k for k in keep), "DONE")


if __name__ == "__main__":
    main(*sys.argv[1:])
