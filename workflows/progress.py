"""Write results/progress.json: counts of measured configurations (from output files), r0/a, blinded ERRORS, GPU-hours.

    ~/rhadron_venv/bin/python workflows/progress.py      (run and push at every check-in)

Never writes a central value of a blinded splitting.  GPU-hours are incremental (state in ~/rhadron_persist/gpuh_state.json)."""
import datetime
import glob
import json
import math
import os
import re
import subprocess
import time

R = "/scratch/llee/rhadron/data"
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATE = os.path.expanduser("~/rhadron_persist/gpuh_state.json")
PLAN = {"pB754": 200, "pB770": 250, "cC560": 240, "cC540": 240, "cA825": 400, "cA800": 400, "pB727": 200, "pB700": 200,
        "pB754s": None, "pB781": None}
FORECAST = {"total_error_on_S_MeV": [39, 40], "with_present_samples_MeV": 41, "target_MeV": 35,
            "without_the_coarse_ensembles_MeV": [138, 140],
            "status": "2026-12-29 01:38 UTC, including the extra R-glueball error of Amendment 5.  40: planned samples (pB754 now 400) of Amendment 3 with the error scaling N^-0.19 measured in the synthetic test of "
            "Amendment 4; 39: with pB754 at 400 and pB770 at 500; 35: every public configuration.  The forecast moves by several MeV between check-ins because the fit-window averages jump (pB770: 46, 57, 33 MeV).  The 35 MeV target is not expected with "
            "this method.  Amendment 4 (new window weights) was tested and rejected: smaller quoted errors, same real deviation.  The original "
            "weights stay.  Relies on a linear a^2 law up to a = 0.135 fm"}


def n(pattern, rx):
    return len({os.path.basename(f) for f in glob.glob(pattern) if re.fullmatch(rx, os.path.basename(f))})


def gpu_hours():
    # 6017 = results/gpu_accounting_20261222.md (jobs completed 2026-12-03 .. 12-22); older history is lost, est. 2000-2500 more.
    s = json.load(open(STATE)) if os.path.exists(STATE) else {"since_dec22": 0.0, "last": 1797897600}  # 2026-12-22 00:00 UTC
    now = int(time.time())
    # -completedsince, not -since (history is out of order); EnteredCurrentStatus also covers removed jobs
    q = subprocess.run(["condor_history", "llee", "-completedsince", str(s["last"]), "-const",
                        f'EnteredCurrentStatus >= {s["last"]} && EnteredCurrentStatus < {now} && RequestGPUs > 0 && regexp("^/scratch/llee/rhadron/",Iwd)',
                        "-af", "RemoteWallClockTime"], capture_output=True, text=True, timeout=240)
    if q.returncode == 0:
        s = {"since_dec22": s["since_dec22"] + sum(float(x) for x in q.stdout.split()) / 3600, "last": now}
        json.dump(s, open(STATE, "w"))
    return s


def main():
    r0 = json.load(open(f"{REPO}/results/r0_v2.json"))["ensembles"]
    ens = {}
    for t, plan in PLAN.items():
        c = rf"{t}_s\d+_c\d{{4}}"
        e = {"planned": plan, "downloaded": n(f"{R}/{t}/s*/out/*.h5", c + r"\.h5"), "quark": n(f"{R}/{t}/quark/out/*.h5", c + r"_quark\.h5"),
             "glue": n(f"{R}/{t}/s*/out/*_glue.h5", c + r"_glue\.h5"), "loops": n(f"{R}/wloop/out_run_*_*/{t}_*_wloop.h5", c + r"_wloop\.h5"),
             "r0_over_a": None, "S_error_blinded": None}
        if t in r0:
            e["r0_over_a"] = {"value": r0[t]["r0_a"], "stat": r0[t]["stat"], "syst": r0[t]["plateau_syst"]}
        fs = sorted(glob.glob(f"{REPO}/results/{t}_M4_blinded*.json"), key=lambda f: [int(x) for x in re.findall(r"_v(\d+)", f)] or [0])
        if fs and t in r0:
            d = json.load(open(fs[-1]))
            ch = [d["channels"][f"HYP2/rmeson_x/l1/ud/{j}"] for j in ("0m", "1m")]
            if d["blinded"] and all(x.get("ok") for x in ch):
                w = max(ch, key=lambda x: math.hypot(x["dE_stat"], x["dE_syst"]))
                k = 197.327 / 0.5 * r0[t]["r0_a"]
                e["S_error_blinded"] = {"ncfg": d["channels"]["HYP2/gluelump/T1g-"]["n"], "stat_MeV": round(w["dE_stat"] * k), "window_MeV": round(w["dE_syst"] * k),
                                        "total_MeV": round(math.hypot(w["dE_stat"], w["dE_syst"]) * k), "source": os.path.basename(fs[-1])}
        ens[t] = e
    g = gpu_hours()
    out = {"as_of": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%MZ"),
           "note": "counts from output files; errors only, blinded central values are never written", "ensembles": ens, "forecast": FORECAST,
           "gpu_hours": {"recorded_since_2026-12-03": round(6017 + g["since_dec22"]), "unrecorded_before_estimate": [2000, 2500],
                         "ceiling": 20000, "comment": "finished and removed jobs, not the running ones; Dec 22 may be partly counted twice"}}
    json.dump(out, open(f"{REPO}/results/progress.json", "w"), indent=1)
    print(json.dumps(out["ensembles"]["pB754"]), out["gpu_hours"])


if __name__ == "__main__":
    main()
