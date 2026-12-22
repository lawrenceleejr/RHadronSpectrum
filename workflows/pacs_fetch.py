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
FILES = "https://www2.jldg.org/Config/PACS-CS/RCNF2+1/RC32x64_B1900"
DATA = os.environ.get("RHADRON_DATA", "/scratch/llee/rhadron/data")
NBYTES = 1207960480  # 32^3x64, 64-bit, three records


def mcu(kud, ks):
    return f"mc://JLDG/PACS-CS/RCNF2+1/RC32x64_B1900Kud0{kud * 1e5:.0f}00Ks0{ks * 1e5:.0f}00C1715"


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
    return ord(stream) - ord("a"), int(traj)


def one(tag, kud, ks, lfn):
    s, traj = parse(lfn)
    od = os.path.join(DATA, tag, f"s{s}", "out")
    os.makedirs(od, exist_ok=True)
    h5 = os.path.join(od, f"{tag}_s{s}_c{traj // 10:04d}.h5")
    if os.path.exists(h5):
        return None
    base = lfn.rsplit("/", 1)[1]
    raw = os.path.join(DATA, tag, "raw", base)
    os.makedirs(os.path.dirname(raw), exist_ok=True)
    url = f"{FILES}/Kud0{kud * 1e5:.0f}00Ks0{ks * 1e5:.0f}00/{base}"
    for attempt in range(5):
        r = subprocess.run(["curl", "-sS", "--fail", "-C", "-", "--retry", "3", "--max-time", "3600", "-o", raw, url])
        if os.path.exists(raw) and os.path.getsize(raw) == NBYTES:
            break
        if r.returncode == 33 or (os.path.exists(raw) and os.path.getsize(raw) > NBYTES):  # bad resume
            os.remove(raw)
    else:
        return f"FAIL download {lfn}"
    try:
        c, info = ildg.convert(raw, h5, {"ensemble": tag, "stream": s, "traj": traj, "cfg": traj // 10,
                                         "kappa_ud": kud, "kappa_s": ks, "beta": 1.90, "c_sw": 1.715})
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


def main():
    p = argparse.ArgumentParser()
    p.add_argument("tag")
    p.add_argument("kud", type=float)
    p.add_argument("ks", type=float)
    p.add_argument("n", type=int)
    p.add_argument("--streams", type=int, default=2)
    a = p.parse_args()
    L = sorted(lfns(a.kud, a.ks), key=parse)
    step = max(1, len(L) // a.n)
    pick = L[::step][:a.n]
    log = open(os.path.join(DATA, a.tag, "fetch.log") if os.makedirs(os.path.join(DATA, a.tag), exist_ok=True) is None else "", "a")
    log.write(f"# {len(L)} configurations in {mcu(a.kud, a.ks)}; fetching {len(pick)} (every {step})\n")
    log.flush()
    with ThreadPoolExecutor(min(a.streams, 3)) as ex:
        for msg in ex.map(lambda l: one(a.tag, a.kud, a.ks, l), pick):
            if msg:
                log.write(msg + "\n")
                log.flush()


if __name__ == "__main__":
    main()
