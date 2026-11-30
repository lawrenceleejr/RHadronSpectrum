"""Pre-compute PyQUDA RHMC rational approximations (same conventions as pyquda_utils.hmc_param.
fermionRationalParam) and write them to rhadron/data/hmc_rational_cache.json, so HMC jobs do not redo
the Remez algorithm at start-up.  Usage: make_rational_cache.py <alg_remez.py> md fa lo hi prec [...]
(groups of five).  Keys are str((nf, md, fa, lo, hi, prec)) with the values exactly as the ensemble
YAML provides them (ints stay ints, floats stay floats)."""
import importlib.util
import json
import os
import sys

spec = importlib.util.spec_from_file_location("alg_remez", sys.argv[1])
ar = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ar)


class _MD:  # pyquda_utils.hmc_param._WilsonMD: x^(nf/2)
    def __init__(self, nf): self.nf = nf
    def __call__(self, x): return x ** (self.nf / 2)


class _FA:  # pyquda_utils.hmc_param._WilsonFA: x^(nf/4)
    def __init__(self, nf): self.nf = nf
    def __call__(self, x): return x ** (self.nf / 4)


def num(s):
    return int(s) if s.lstrip("-").isdigit() else float(s)


out = os.path.join(os.path.dirname(__file__), "..", "rhadron", "data", "hmc_rational_cache.json")
cache = json.load(open(out)) if os.path.exists(out) else {}
args = sys.argv[2:]
for i in range(0, len(args), 5):
    md, fa, lo, hi, prec = map(num, args[i:i + 5])
    cache[str((2, md, fa, lo, hi, prec))] = [0.0, [1.0], [0.0], 0.0, [1.0], [0.0], 0.0, [1.0], [0.0]]  # exact 2-flavour
    rz = ar.AlgRemez(lo, hi, prec)
    rz.generateApprox(md, md, _MD(1))
    force = rz.getIPFE()
    rz.generateApprox(fa, fa, _FA(1))
    sample, action = rz.getPFE(), rz.getIPFE()
    cache[str((1, md, fa, lo, hi, prec))] = [float(force[0]), [float(v) for v in force[1]], [float(v) for v in force[2]],
                                             float(sample[0]), [float(v) for v in sample[1]], [float(v) for v in sample[2]],
                                             float(action[0]), [float(v) for v in action[1]], [float(v) for v in action[2]]]
json.dump(cache, open(out, "w"), indent=1)
print("wrote", out, sorted(cache))
