"""Clear the gauge configurations of a DOWNLOADED ensemble (pB*, cC*, cA*) once every one of them is measured.

    ~/rhadron_venv/bin/python workflows/clear_measured.py <tag> [--min-cfg=N] [--delete]      (default: checks only)

--min-cfg: thermalisation cut; configurations below it are unmeasured on purpose, are not checked and STAY on disk.

Refuses unless, for EVERY configuration on disk: the `lfn` attribute shows a JLDG source (re-downloadable), the quark, R-glueball
and Wilson-loop files are readable and not empty, each has a copy of equal size in ~/rhadron_persist/correlators, and no queued job reads
the ensemble's configurations.  Own HMC ensembles have no `lfn` and are refused.  The deleted files are listed with LFN
and plaquette in ~/rhadron_persist/deleted_<tag>.log (appended).
"""
import glob
import os
import re
import subprocess
import sys

import h5py

R = "/scratch/llee/rhadron/data"
B = os.path.expanduser("~/rhadron_persist/correlators")


def readable(p):
    n = [0]
    with h5py.File(p, "r") as h:
        h.visititems(lambda k, o: n.__setitem__(0, n[0] + (o[...].size if isinstance(o, h5py.Dataset) else 0)))
    return n[0] > 0


def main(tag, delete, lo=0):
    if not re.fullmatch(r"(pB|cC|cA)\w+", tag):
        sys.exit("only downloaded ensembles")
    T = f"{R}/{tag}"
    inc = ["rsync", "-a", "--prune-empty-dirs", "--exclude=raw/", "--include=*/"]
    subprocess.check_call(inc + ["--include=*_glue.h5", "--exclude=*", T + "/", f"{B}/{tag}/gluelump/"])
    subprocess.check_call(inc + ["--include=*.h5", "--exclude=*", T + "/quark/", f"{B}/{tag}/quark/"])
    subprocess.check_call(inc + [f"--include={tag}_*_wloop.h5", "--exclude=*", f"{R}/wloop/", f"{B}/wloop/"])
    loops = {os.path.basename(f): f for f in glob.glob(f"{R}/wloop/out_run_*/**/{tag}_*_wloop.h5", recursive=True)}
    mirror = {}
    for d in (f"{B}/{tag}", f"{B}/wloop"):
        for f in glob.glob(f"{d}/**/{tag}_*.h5", recursive=True):
            mirror.setdefault(os.path.basename(f), set()).add(os.path.getsize(f))
    fs = [f for f in sorted(glob.glob(f"{T}/s?/out/{tag}_s?_c????.h5")) if int(f[-7:-3]) >= lo]
    bad, rows = [], []
    for f in fs:
        n = os.path.basename(f)[:-3]
        with h5py.File(f, "r") as h:
            lfn, plaq = str(h.attrs.get("lfn", "")), float(h.attrs["plaq"])
        if "JLDG" not in lfn:
            bad.append((n, "no JLDG source"))
        for p in (f"{T}/quark/out/{n}_quark.h5", f[:-3] + "_glue.h5", loops.get(f"{n}_wloop.h5", "missing loops")):
            try:
                ok = readable(p) and os.path.getsize(p) in mirror.get(os.path.basename(p), ())
            except OSError:
                ok = False
            if not ok:
                bad.append((n, os.path.basename(p)))
        rows.append(f"{f}\t{os.path.getsize(f)}\t{lfn}\t{plaq!r}\n")
    q = subprocess.run(["condor_q", "llee", "-af", "TransferInput"], capture_output=True, text=True, check=True).stdout
    if f"/{tag}/s" in q:
        bad.append(("queue", "a queued job reads these configurations"))
    dags = subprocess.run(["condor_q", "llee", "-const", "JobUniverse==7", "-af", "Iwd"], capture_output=True, text=True, check=True).stdout
    if f"/{tag}/" in dags:
        bad.append(("queue", "a DAG of this ensemble is active"))
    print(f"{tag}: {len(fs)} configurations, {sum(map(os.path.getsize, fs)) / 2**30:.1f} GiB, problems: {len(bad)} {bad[:5]}")
    if bad or not fs:
        sys.exit(1)
    if delete:
        with open(os.path.expanduser(f"~/rhadron_persist/deleted_{tag}.log"), "a") as o:
            o.writelines(rows)
        for f in fs:
            os.remove(f)
        print("deleted", len(fs))


if __name__ == "__main__":
    main(sys.argv[1], "--delete" in sys.argv[2:], next((int(a[10:]) for a in sys.argv[2:] if a.startswith("--min-cfg=")), 0))
