"""Compare scratch gauge configurations with their OSDF copies by SHA-256 of the full contents.  READ ONLY: deletes nothing.

    ~/rhadron_venv/bin/python workflows/verify_backup.py <manifest.tsv> qA60 qA62

Columns: status (MATCH | MISMATCH | MISSING_OSDF | ERROR), bytes, sha256 scratch, sha256 osdf, scratch path, osdf path.
/ospool/uc-shared is the origin's own file system (CephFS mount), not a cache.  Only configurations <tag>_s*_cNNNN.h5 are
listed; checkpoints, correlators and logs are not.  Restartable: rows already in the manifest are kept."""
import glob
import hashlib
import os
import re
import sys
from concurrent.futures import ThreadPoolExecutor

S = "/scratch/llee/rhadron/data"
O = "/ospool/uc-shared/project/futurecolliders/llee/rhadron/configs"


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while b := f.read(1 << 22):
            h.update(b)
    return h.hexdigest()


def row(p):
    q = p.replace(S, O, 1)
    try:
        n = os.path.getsize(p)
        if not os.path.exists(q):
            return "MISSING_OSDF", n, sha(p), "-", p, q
        a, b = sha(p), sha(q)
        return ("MATCH" if a == b and os.path.getsize(q) == n else "MISMATCH"), n, a, b, p, q
    except OSError as e:
        return "ERROR", 0, "-", type(e).__name__, p, q


man, tags = sys.argv[1], sys.argv[2:]
have = {l.split("\t")[4] for l in open(man)} if os.path.exists(man) else set()
todo = [p for t in tags for p in sorted(glob.glob(f"{S}/{t}/s*/out/{t}_s*_c*.h5"))
        if re.fullmatch(rf"{t}_s\d+_c\d{{4}}\.h5", os.path.basename(p)) and p not in have and not os.path.islink(p)]
with ThreadPoolExecutor(4) as ex, open(man, "a") as f:
    for r in ex.map(row, todo):
        f.write("\t".join(map(str, r)) + "\n")
        f.flush()
print("checked", len(todo), "files")
