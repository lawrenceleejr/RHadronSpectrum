"""N_f = 2+1 clover HMC with PyQUDA (Stage B self-generation at PACS-CS parameters).

Iwasaki gauge action + 2-flavour clover (u, d) + 1-flavour RHMC clover (s).  Nested Omelyan
integrator: fermion forces on the outer level, gauge force on the inner level.  Eviction safe: the
gauge field is checkpointed after every trajectory (our HDF5 format, double precision) with the
trajectory count and RNG-relevant metadata; a trajectory log (JSON lines) records dH, acceptance,
plaquette, timing.  Configurations are saved every `save_every` trajectories after thermalisation.
"""
import json
import os
import time
from math import exp

import h5py
import numpy as np

from .gauge import io



def _seed_rational_cache():
    """Merge the pre-computed RHMC rational approximations (rhadron/data/hmc_rational_cache.json, made by
    tools/make_rational_cache.py with PyQUDA's AlgRemez) into PyQUDA's cache so jobs skip the Remez step."""
    rp = os.environ.get("QUDA_RESOURCE_PATH")
    src = os.path.join(os.path.dirname(__file__), "data", "hmc_rational_cache.json")
    if not rp or not os.path.exists(src):
        return
    os.makedirs(rp, exist_ok=True)
    dst = os.path.join(rp, "hmc_param.json")
    cache = json.load(open(dst)) if os.path.exists(dst) else {}
    cache.update(json.load(open(src)))
    with open(dst, "w") as f:
        json.dump(cache, f)


def run(ens, outdir, until, start=None, log=print):
    from pyquda.action import CloverWilsonAction, GaugeAction
    from pyquda.enum_quda import QudaVerbosity
    from pyquda.field import evenodd
    from pyquda.hmc import HMC, O4Nf5Ng0V
    from pyquda_utils import core
    from pyquda_utils.hmc_param import fermionRationalParam, iwasakiGaugeLoopParam

    Lt, Lz, Ly, Lx = ens["shape"]
    tag = ens["tag"]
    h = ens["hmc"]
    os.makedirs(outdir, exist_ok=True)
    os.makedirs(os.path.join(outdir, "quda_tune"), exist_ok=True)
    core.init([1, 1, 1, 1], resource_path=os.path.join(outdir, "quda_tune"))
    _seed_rational_cache()
    li = core.LatticeInfo([Lx, Ly, Lz, Lt], t_boundary=-1, anisotropy=1.0)
    m = lambda k: 1.0 / (2.0 * k) - 4.0  # noqa: E731
    tol, maxiter, csw = float(h.get("tol", 1e-9)), int(h.get("maxiter", 5000)), float(ens["csw"])
    rp = h["rational"]  # [order_md, order_action, ...] passed through to fermionRationalParam
    # Light pair: exact 2-flavour pseudofermion (light_split 1), or the n-th root trick with two 1-flavour
    # rational monomials det(M^dag M)^(1/2) x det(M^dag M)^(1/2) (light_split 2, rational_light covering
    # the light spectrum), which damps the force spikes from near-zero modes (Clark & Kennedy).
    n_split = int(h.get("light_split", 1))
    if n_split == 1:
        light = [CloverWilsonAction(li, fermionRationalParam(2, *rp), m(float(ens["kappa_ud"])), 2, tol, maxiter, csw)]
    elif n_split == 2:
        rpl = h["rational_light"]
        light = [CloverWilsonAction(li, fermionRationalParam(1, *rpl), m(float(ens["kappa_ud"])), 1, tol, maxiter, csw)
                 for _ in range(2)]
    else:
        raise ValueError("light_split must be 1 or 2")
    monomials = [GaugeAction(li, iwasakiGaugeLoopParam(), float(ens["beta"]))] + light + [
        CloverWilsonAction(li, fermionRationalParam(1, *rp), m(float(ens["kappa_s"])), 1, tol, maxiter, csw),
    ]
    # Avoid QUDA's half-precision clover path in the multishift (RHMC) force: it aborts with
    # "max_element(0) appears unset" (clover_field_order.h) for this build.  Double/single only.
    from pyquda.enum_quda import QudaPrecision as QP
    for mono in monomials[1:]:
        mono.dirac.setPrecision(cuda=QP.QUDA_DOUBLE_PRECISION, sloppy=QP.QUDA_SINGLE_PRECISION,
                                refinement_sloppy=QP.QUDA_SINGLE_PRECISION,
                                precondition=QP.QUDA_SINGLE_PRECISION)
    hmc_inner = HMC(li, monomials[:1], O4Nf5Ng0V(int(h["n_inner"])))
    hmc = HMC(li, monomials[1:], O4Nf5Ng0V(int(h["n_outer"])), hmc_inner)
    # hmc.verbose: print QUDA solver summaries (CG iteration counts, max-iteration warnings) for diagnostics
    hmc.setFermionVerbosity(QudaVerbosity.QUDA_SUMMARIZE if h.get("verbose") else QudaVerbosity.QUDA_SILENT)

    ck = os.path.join(outdir, f"{tag}_s{ens.get('stream', 0)}_ckpt.h5")
    traj = 0
    meta = {"ensemble": tag, "beta": ens["beta"], "kappa_ud": ens["kappa_ud"], "kappa_s": ens["kappa_s"],
            "csw": csw, "ens_hash": io.config_hash(ens), "git_sha": io.git_sha()}
    lost_rec = None
    if os.path.exists(ck) or (start and os.path.exists(start)):
        U, at = io.load_gauge(ck if os.path.exists(ck) else start)
        traj = int(at["traj"])
        # A trajectory still marked in flight was interrupted: either the job was evicted or QUDA aborted
        # (e.g. "Clover trlog has returned nan" when an unstable integration drives the clover term
        # non-HPD).  Count it as a rejected trajectory: keep the configuration and advance the counter
        # (hence the seed).  A crash is a proposal that would be rejected with probability ~1; an eviction
        # is a proposal-independent rejection; both leave the target distribution invariant.  Re-drawing
        # momenta for the same trajectory instead would bias the chain.
        n_lost = int(at.get("n_lost", 0))
        if int(at.get("inflight", -1)) == traj + 1:
            n_lost += 1
            # Guard against a configuration that cannot complete any trajectory.  Evictions and 20 h holds
            # also count as interruptions on opportunistic resources, so a small limit wedges healthy
            # streams (stored in the checkpoint); crash loops within a job are bounded by
            # max_crash_per_job in cli.cmd_hmc.
            if n_lost > int(h.get("max_lost", 50)):
                raise RuntimeError(f"{n_lost} consecutive interrupted trajectories at {traj}: configuration suspect")
            traj += 1
            lost_rec = {"traj": traj, "dH": None, "accept": False, "warm": False, "exp_mdH": 0.0, "sec": 0.0,
                        "lost": True, "n_lost": n_lost,
                        "n_outer": int(h["n_outer"]), "n_inner": int(h["n_inner"]), "light_split": n_split}
            io.save_gauge(ck, U, {**meta, "traj": traj, "n_lost": n_lost}, precision="double")
            log(f"trajectory {traj} was interrupted (crash or eviction): counted as rejected", flush=True)
        else:
            n_lost = 0
        if not os.path.exists(ck):  # DAG jobs receive the checkpoint as --start: copy it to outdir now so the
            # first trajectory of this job is marked in flight too
            io.save_gauge(ck, U, {**meta, "traj": traj, "n_lost": n_lost}, precision="double")
        gauge = core.LatticeGauge(li, evenodd(U, [1, 2, 3, 4]))
        log(f"resume at trajectory {traj}", flush=True)
    else:
        n_lost = 0
        gauge = core.LatticeGauge(li)  # cold start
    hmc.initialize(int(ens.get("seed", 1)) * 100003 + 1009 * int(ens.get("stream", 0)) + traj, gauge)
    tau = float(h.get("tau", 1.0))
    logf = open(os.path.join(outdir, f"{tag}_s{ens.get('stream', 0)}_hmc_log_from{traj:05d}.jsonl"), "a")  # one file per segment
    if lost_rec:
        logf.write(json.dumps(lost_rec) + "\n")
        logf.flush()
    while traj < until:
        if os.path.exists(ck):  # mark the trajectory in flight (cleared by the rewrite after it completes)
            with h5py.File(ck, "a") as f:
                f.attrs["inflight"] = traj + 1
                f.attrs["n_lost"] = n_lost
        t0 = time.perf_counter()
        hmc.gaussMom()
        hmc.samplePhi()
        k0, g0, f0 = hmc.momAction(), hmc.gaugeAction(), hmc.fermionAction()
        p0 = g0 + f0
        hmc.integrate(tau, 2e-15)
        k1, g1, f1 = hmc.momAction(), hmc.gaugeAction(), hmc.fermionAction()
        p1 = g1 + f1
        dH = (k1 + p1) - (k0 + p0)
        warm = traj < int(h.get("n_warm_noreject", 0))
        acc = hmc.accept(dH)
        if acc or warm:
            hmc.saveGauge(gauge)
        else:
            hmc.loadGauge(gauge)
        traj += 1
        plaq = float(hmc.plaquette()[0])
        rec = {"traj": traj, "dH": float(dH), "accept": bool(acc), "warm": warm, "plaq": plaq,
               "exp_mdH": float(exp(min(-dH, 50))), "sec": time.perf_counter() - t0,
               "dK": float(k1 - k0), "dSg": float(g1 - g0), "dSf": float(f1 - f0),
               "n_outer": int(h["n_outer"]), "n_inner": int(h["n_inner"]), "light_split": n_split}
        logf.write(json.dumps(rec) + "\n")
        logf.flush()
        log(json.dumps(rec), flush=True)
        U = gauge.lexico()
        n_lost = 0
        io.save_gauge(ck, U, {**meta, "traj": traj, "n_lost": 0}, precision="double")
        if traj > int(h["n_therm"]) and (traj - int(h["n_therm"])) % int(h["save_every"]) == 0:
            cfg = (traj - int(h["n_therm"])) // int(h["save_every"])
            io.save_gauge(os.path.join(outdir, f"{tag}_s{ens.get('stream', 0)}_c{cfg:04d}.h5"), U,
                          {**meta, "traj": traj, "cfg": cfg, "stream": ens.get("stream", 0), "plaq": plaq,
                           "sweeps": traj}, precision="single")
    logf.close()


def spectrum(ens, start, outdir, n_max=80, n_min=25, log=print):
    """Diagnostic: extreme eigenvalues of the even-odd preconditioned M^dag M (QUDA kappa normalisation,
    MATPC_EVEN_EVEN_ASYMMETRIC, exactly the operator the HMC monomials use) for the light and strange
    quarks on one configuration.  lambda_max by power iteration, lambda_min by inverse iteration (CG);
    both are bounds approached from inside, so lambda_min is an upper bound on the true minimum.
    Compare with the strange rational-approximation range ens.hmc.rational[2:4]."""
    from pyquda.action import CloverWilsonAction, GaugeAction
    from pyquda.enum_quda import QudaPrecision as QP
    from pyquda.field import LatticeFermion, evenodd
    from pyquda.hmc import HMC, O4Nf5Ng0V
    from pyquda.quda import MatDagMatQuda, invertQuda
    from pyquda_utils import core
    from pyquda_utils.hmc_param import fermionRationalParam, iwasakiGaugeLoopParam

    Lt, Lz, Ly, Lx = ens["shape"]
    h = ens["hmc"]
    os.makedirs(os.path.join(outdir, "quda_tune"), exist_ok=True)
    core.init([1, 1, 1, 1], resource_path=os.path.join(outdir, "quda_tune"))
    _seed_rational_cache()
    li = core.LatticeInfo([Lx, Ly, Lz, Lt], t_boundary=-1, anisotropy=1.0)
    m = lambda k: 1.0 / (2.0 * k) - 4.0  # noqa: E731
    tol, maxiter, csw = float(h.get("tol", 1e-9)), int(h.get("maxiter", 5000)), float(ens["csw"])
    rp = h["rational"]
    monos = {
        "light": CloverWilsonAction(li, fermionRationalParam(2, *rp), m(float(ens["kappa_ud"])), 2, tol, maxiter, csw),
        "strange": CloverWilsonAction(li, fermionRationalParam(1, *rp), m(float(ens["kappa_s"])), 1, tol, maxiter, csw),
    }
    for mono in monos.values():
        mono.dirac.setPrecision(cuda=QP.QUDA_DOUBLE_PRECISION, sloppy=QP.QUDA_SINGLE_PRECISION,
                                refinement_sloppy=QP.QUDA_SINGLE_PRECISION, precondition=QP.QUDA_SINGLE_PRECISION)
    hmc = HMC(li, [GaugeAction(li, iwasakiGaugeLoopParam(), float(ens["beta"]))] + list(monos.values()), O4Nf5Ng0V(1))
    U, at = io.load_gauge(start)
    gauge = core.LatticeGauge(li, evenodd(U, [1, 2, 3, 4]))
    hmc.initialize(12345, gauge)
    out = {"ensemble": ens["tag"], "traj": int(at["traj"]), "plaq": float(hmc.plaquette()[0]),
           "rational_range": [float(rp[2]), float(rp[3])]}
    for name, mono in monos.items():
        mono.updateClover()
        ip = mono.invert_param
        v, w = LatticeFermion(li), LatticeFermion(li)

        mono.sampleEta()
        v.even = mono.eta.even.copy()
        v.even *= 1.0 / v.even.norm2() ** 0.5
        lam_max = []
        for _ in range(n_max):
            MatDagMatQuda(w.even_ptr, v.even_ptr, ip)
            n = w.even.norm2() ** 0.5
            lam_max.append(n)
            v.even = w.even.copy()
            v.even *= 1.0 / n
        mono.sampleEta()
        v.even = mono.eta.even.copy()
        v.even *= 1.0 / v.even.norm2() ** 0.5
        lam_min = []
        for _ in range(n_min):
            invertQuda(w.even_ptr, v.even_ptr, ip)
            n = w.even.norm2() ** 0.5
            lam_min.append(1.0 / n)
            v.even = w.even.copy()
            v.even *= 1.0 / n
        out[name] = {"lambda_max": lam_max[-1], "lambda_max_hist": lam_max[-5:],
                     "lambda_min": lam_min[-1], "lambda_min_hist": lam_min[-5:]}
        log(json.dumps({name: out[name]}), flush=True)
    with open(os.path.join(outdir, f"{ens['tag']}_spectrum_t{out['traj']:05d}.json"), "w") as f:
        json.dump(out, f, indent=1)
    return out
