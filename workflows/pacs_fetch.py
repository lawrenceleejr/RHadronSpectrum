"""Fetch PACS-CS N_f = 2+1 configurations (beta 1.90, c_SW 1.715, 32^3x64) from JLDG, verify, convert.

    python workflows/pacs_fetch.py <tag> <kud> <ks> <n> [--streams 2]

- Lists the ensemble's LFNs from the ILDG MDC (public, no token), picks n evenly spaced configurations
  (trajectory order), downloads them over HTTPS (resumable, curl -C -), checks the LIME structure and the
  exact size, converts to the project HDF5 format (rhadron.gauge.ildg; SU(3) check, plaquette stored) as
  /scratch/llee/rhadron/data/<tag>/s<k>/out/<tag>_s<k>_c<NNNN>.h5 (k = Markov stream letter a=0, b=1, ...,
  NNNN = trajectory/10) and deletes the LIME file (re-downloadable; provenance: lfn attribute).
- Idempotent: existing HDF5 outputs are skipped.  At most --streams parallel downloads (shared server).
- Log: /scratch/llee/rhadron/data/<tag>/fetch.log (one line per configuration, with the plaquette).
Data: PACS-CS (Aoki et al., PRD 79, 034503 (2009)), via ILDG/JLDG, CC BY 4.0 (docs/references.md).
"""
import argparse
import glob
import json
import os
import subprocess
import sys
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from rhadron.gauge import ildg  # noqa: E402

MDC = "https://ildgmdc.jldg.org/ildg/mdc"
DATA = os.environ.get("RHADRON_DATA", "/scratch/llee/rhadron/data")
# Collections on JLDG (same action: Iwasaki + NP clover).  kfmt: how kappa appears in the MCU/path.
SPECS = {
    "pacs": dict(coll="PACS-CS", lat="RC32x64", beta=1.90, csw=1.715, kfmt=lambda k: f"0{k * 1e5:.0f}00"),
    "cp205": dict(coll="CP-PACS+JLQCD", lat="RC28x56", beta=2.05, csw=1.628, kfmt=lambda k: f"0{k * 1e5:.0f}"),
    "cp183": dict(coll="CP-PACS+JLQCD", lat="RC16x32", beta=1.83, csw=1.761, kfmt=lambda k: f"0{k * 1e5:.0f}"),
    "cp190": dict(coll="CP-PACS+JLQCD", lat="RC20x40", beta=1.90, csw=1.715, kfmt=lambda k: f"0{k * 1e5:.0f}"),
}
SPEC = SPECS["pacs"]


MIN_FREE_GB = 150  # /scratch has a 1 TB PER-USER quota (ZFS) that df does not show; shared with other projects


def quota_free_gb():
    """Free space under the user quota on /scratch; raises if it cannot be determined (never guess)."""
    r = subprocess.run(["zfs", "get", "-Hp", "-o", "value", "userquota@llee,userused@llee", "tank/scratch"],
                       capture_output=True, text=True, check=True)
    q, u = (int(x) for x in r.stdout.split())
    return (q - u) / 2 ** 30


def _bdir():
    return f"{SPEC['lat']}_B{SPEC['beta'] * 1000:.0f}"


def _kdir(kud, ks):
    return f"Kud{SPEC['kfmt'](kud)}Ks{SPEC['kfmt'](ks)}"


def mcu(kud, ks):
    return f"mc://JLDG/{SPEC['coll']}/RCNF2+1/{_bdir()}{_kdir(kud, ks)}C{SPEC['csw'] * 1000:.0f}"


def lfns(kud, ks):
    out, off = [], 0
    while True:
        q = urllib.parse.urlencode({"mcu": mcu(kud, ks), "limit": 100, "offset": off})
        r = json.load(urllib.request.urlopen(f"{MDC}/config/query?{q}", timeout=60))["result"]
        out += r["result"]
        off += 100
        if off >= r["total"]:
            return out


def mdc_plaq(lfn):
    """Average plaquette recorded by the producers (QCDml avePlaquette, MDC config metadata)."""
    import time
    q = urllib.parse.urlencode({"id": lfn})
    for attempt in range(6):
        try:
            r = json.load(urllib.request.urlopen(f"{MDC}/config?{q}", timeout=120))["result"]
            return float(r["quick-search"]["step"][-1]["avp"])
        except Exception:
            if attempt == 5:
                raise
            time.sleep(30 * (attempt + 1))


def parse(lfn):
    stream, traj = lfn.rsplit("-", 2)[1:]
    if stream.isdigit():
        s = int(stream) - 1  # CP-PACS series 1..
    else:  # PACS-CS a, b; pB781: gM ... kM -> 0 ... 4
        s = ord(stream[0]) - ord("g" if len(stream) == 2 else "a")
    return s, int(traj)


def measured(tag, name, od):
    """Quark, R-glueball and Wilson-loop outputs all exist: the configuration may have been deleted, do not fetch it again."""
    return (os.path.exists(os.path.join(DATA, tag, "quark", "out", f"{name}_quark.h5"))
            and os.path.exists(os.path.join(od, f"{name}_glue.h5"))
            and bool(glob.glob(os.path.join(DATA, "wloop", "out_run_*", "**", f"{name}_wloop.h5"), recursive=True)))


def one(tag, kud, ks, lfn):
    s, traj = parse(lfn)
    od = os.path.join(DATA, tag, f"s{s}", "out")
    os.makedirs(od, exist_ok=True)
    h5 = os.path.join(od, f"{tag}_s{s}_c{traj // 10:04d}.h5")
    if os.path.exists(h5) or measured(tag, os.path.basename(h5)[:-3], od):
        return None
    if quota_free_gb() < MIN_FREE_GB:
        return f"STOP quota: < {MIN_FREE_GB} GB free, not fetching {lfn}"
    base = lfn.rsplit("/", 1)[1]
    raw = os.path.join(DATA, tag, "raw", base)
    os.makedirs(os.path.dirname(raw), exist_ok=True)
    url = f"https://www2.jldg.org/Config/{SPEC['coll']}/RCNF2+1/{_bdir()}/{_kdir(kud, ks)}/{base}"
    for attempt in range(5):
        r = subprocess.run(["curl", "-sS", "--fail", "-C", "-", "--retry", "3", "--max-time", "3600", "-o", raw, url])
        if r.returncode in (0, 33) and os.path.exists(raw):
            try:
                ildg.records(raw)  # complete LIME file: records tile the file exactly
                break
            except Exception:
                pass
        if r.returncode == 33 and os.path.exists(raw):  # bad resume
            os.remove(raw)
    else:
        return f"FAIL download {lfn}"
    try:
        c, info = ildg.convert(raw, h5, {"ensemble": tag, "stream": s, "traj": traj, "cfg": traj // 10,
                                         "kappa_ud": kud, "kappa_s": ks, "beta": SPEC["beta"], "c_sw": SPEC["csw"],
                                         "collection": SPEC["coll"]})
        assert info["lfn"] == lfn, (info["lfn"], lfn)
        ref = mdc_plaq(lfn)
        if abs(ref - c["plaq"]) > 1e-12:
            os.remove(h5)
            raise ValueError(f"plaquette {c['plaq']!r} != MDC avePlaquette {ref!r}")
    except Exception as e:  # keep the raw file for inspection; never leave an unverified output
        if os.path.exists(h5):
            os.remove(h5)
        return f"FAIL verify {lfn}: {e}"
    os.remove(raw)
    return f"{lfn} s{s} traj {traj} plaq {c['plaq']:.6f} (s {c['plaq_s']:.6f} t {c['plaq_t']:.6f}) unit {c['max_unitarity_dev']:.1e} MDC-plaq OK"


def cfg_name(tag, lfn):
    s, traj = parse(lfn)
    return f"{tag}_s{s}_c{traj // 10:04d}"


def extend(L, known, n):
    """known + (n - len(known)) entries spread evenly over the rest of L, in the order of L."""
    k = set(known)
    rest = [x for x in L if x not in k]
    m = min(max(0, n - len(k)), len(rest))
    new = {rest[int((i + 0.5) * len(rest) / m)] for i in range(m)}
    return [x for x in L if x in k or x in new]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("tag")
    p.add_argument("kud", type=float)
    p.add_argument("ks", type=float)
    p.add_argument("n", type=int)
    p.add_argument("--streams", type=int, default=2)
    p.add_argument("--dry", action="store_true", help="count only")
    p.add_argument("--min-traj", type=int, default=0, help="thermalisation cut: only trajectories > this; n counts these only")
    p.add_argument("--coll", default="pacs", choices=sorted(SPECS))
    a = p.parse_args()
    global SPEC
    SPEC = SPECS[a.coll]
    L = [x for x in sorted(lfns(a.kud, a.ks), key=parse) if parse(x)[1] > a.min_traj]
    step = max(1, len(L) // a.n)
    pick = L[::step][:a.n]
    old = {os.path.basename(f)[:-len(x)] for x in ("_glue.h5", ".h5") for f in
           glob.glob(os.path.join(DATA, a.tag, "s*", "out", f"{a.tag}_s?_c????{x}"))}
    old &= {cfg_name(a.tag, x) for x in L}
    if old:  # extension: keep every known configuration, spread the new ones evenly over the remaining trajectories
        pick = extend(L, [n for n in L if cfg_name(a.tag, n) in old], a.n)
    print(f"{len(L)} public; {len(old)} known; {len(pick)} selected, {sum(cfg_name(a.tag, x) not in old for x in pick)} new")
    if a.dry:
        return
    log = open(os.path.join(DATA, a.tag, "fetch.log") if os.makedirs(os.path.join(DATA, a.tag), exist_ok=True) is None else "", "a")
    log.write(f"# {len(L)} configurations in {mcu(a.kud, a.ks)}; selected {len(pick)}, known {len(old)}\n")
    log.flush()
    with ThreadPoolExecutor(min(a.streams, 3)) as ex:
        for msg in ex.map(lambda l: one(a.tag, a.kud, a.ks, l), pick):
            if msg:
                log.write(msg + "\n")
                log.flush()


if __name__ == "__main__":
    main()
