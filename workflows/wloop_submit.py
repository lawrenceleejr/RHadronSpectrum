"""Submit file for Wilson loops (r0/a) on every configuration that has none yet.

    ~/rhadron_venv/bin/python workflows/wloop_submit.py <run name> dB700 dB570 dC54 dC56   -> wloop/<run name>.sub

Settings per lattice spacing are fixed in advance: beta = 1.90 as in results/r0.json (APE 10/25/50, r <= 8, t <= 12);
beta = 2.05 scaled to the same physical size, a = 0.090 -> 0.070 fm (APE steps x 1.65, r <= 11, t <= 15); beta = 1.83
likewise, a = 0.12 fm (APE steps x 0.56, r <= 6, t <= 9)."""
import glob
import os
import re
import sys

import manifest

R = manifest.DATA
W = os.path.join(R, "wloop")
IMG = "osdf:///ospool/uc-shared/project/futurecolliders/llee/rhadron/images/rhadron-gen-v2.sif"
SET = {"dB": ("--levels 10 25 50 --rmax 8 --tmax 12", 10), "pB": ("--levels 10 25 50 --rmax 8 --tmax 12", 5),
       "dC": ("--levels 16 41 82 --rmax 11 --tmax 15", 5), "cC": ("--levels 16 41 82 --rmax 11 --tmax 15", 6),
       "cA": ("--levels 6 14 28 --rmax 6 --tmax 9", 25)}
HEAD = f"""universe = vanilla
container_image = {IMG}
executable = wrapper.sh
initialdir = {W}
transfer_input_files = code.tar.gz, $(inputs)
transfer_output_files = out
transfer_output_remaps = "out = out_%s_$(ens)_$(batch)"
when_to_transfer_output = ON_EXIT_OR_EVICT
request_gpus = 1
{manifest.AVOID}
require_gpus = (Capability >= 7.0) && (GlobalMemoryMb >= 11000) && (Capability < 10.0)
request_cpus = 1
request_memory = 12GB
request_disk = 8GB
priority = 15
periodic_release = (HoldReasonCode == 13 || HoldReasonCode == 12) && (NumJobStarts < 6)
log = logs/%s.log
output = logs/%s_$(ens)_$(batch).out
error = logs/%s_$(ens)_$(batch).err
arguments = wloop --outdir out $(opts) --configs $(cfgs)
queue ens,batch,opts,cfgs,inputs from {W}/%s.items
"""


def main(run, tags):
    done = {os.path.basename(f)[:-len("_wloop.h5")] for f in glob.glob(f"{W}/out[2_]*/**/*_wloop.h5", recursive=True)
            if re.search(r"/out(2_|_run)", f)}
    out, items = HEAD % ((run,) * 5), []
    for t in tags:                              # <tag> or <tag>:<first configuration after the thermalisation cut>
        t, lo = (t.split(":") + ["0"])[:2]
        pat = re.compile(rf"{t}_s\d+_c\d+\.h5")
        fs = sorted(f for f in glob.glob(f"{R}/{t}/s*/out/{t}_s*.h5")
                    if pat.fullmatch(os.path.basename(f)) and os.path.basename(f)[:-3] not in done
                    and int(f[-7:-3]) >= int(lo))
        opt, b = SET[t[:2]]
        for i in range(0, len(fs), b):
            g = fs[i:i + b]
            items.append("\x1f".join([t, str(i // b), opt, " ".join(map(os.path.basename, g)), ",".join(g)]))
        print(t, len(fs), "configurations,", -(-len(fs) // b), "jobs")
    sha = manifest.code_tarball(os.path.join(W, "code.tar.gz"))
    open(f"{W}/{run}.sub", "w").write(out)
    open(f"{W}/{run}.items", "w").write("\n".join(items) + "\n")  # fields separated by ASCII 31
    print(f"{W}/{run}.sub", sha)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
