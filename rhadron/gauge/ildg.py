"""ILDG (LIME) gauge-configuration reader and converter to the project HDF5 format.

ILDG binary layout (ILDG file format 1.0): big-endian IEEE, site loop with t slowest and x fastest
(index = x + Lx (y + Ly (z + Lz t))), then mu = x, y, z, t, then the 3x3 complex matrix in row-major
order U[a][b].  Our layout: U[mu, t, z, y, x, row, col] with mu = x, y, z, t (rhadron.gauge.io).
Link convention: ILDG stores U_mu(x) as the parallel transporter from x+mu to x (standard lattice
convention, same as ours).  The plaquette test below checks the orientation/ordering end to end:
a wrong mu order or a transposed matrix still gives unitary links but changes nothing in the
plaquette, so the PION MASS reproduction is the real validation (logbook).
Usage:  python -m rhadron.gauge.ildg <lime file> [<out.h5>]   (prints records, plaquette, unitarity)
"""
import re
import struct
import sys

import numpy as np

MAGIC = 0x456789AB


def records(path):
    """[(type, offset_of_data, length)] for every LIME record."""
    out = []
    with open(path, "rb") as f:
        f.seek(0, 2)
        n = f.tell()
        pos = 0
        while pos < n:
            f.seek(pos)
            h = f.read(144)
            if len(h) < 144:
                raise ValueError(f"truncated LIME header at {pos}")
            magic, ver, flags, ln = struct.unpack(">IHHQ", h[:16])
            if magic != MAGIC:
                raise ValueError(f"bad LIME magic {magic:#x} at {pos}")
            typ = h[16:144].split(b"\0")[0].decode()
            out.append((typ, pos + 144, ln))
            pos += 144 + ((ln + 7) // 8) * 8
        if pos != n:
            raise ValueError(f"LIME records end at {pos}, file size {n}")
    return out


def read(path):
    """Return (U[mu,t,z,y,x,3,3] complex128, info dict)."""
    rec = {t: (o, l) for t, o, l in records(path)}
    with open(path, "rb") as f:
        o, l = rec["ildg-format"]
        f.seek(o)
        xml = f.read(l).decode()
        g = lambda k: int(re.search(rf"<{k}>\s*(\d+)\s*</{k}>", xml).group(1))
        lx, ly, lz, lt, prec = g("lx"), g("ly"), g("lz"), g("lt"), g("precision")
        assert "su3gauge" in xml
        dt = {64: ">c16", 32: ">c8"}[prec]
        o, l = rec["ildg-binary-data"]
        nel = lt * lz * ly * lx * 4 * 9
        assert l == nel * np.dtype(dt).itemsize, (l, nel)
        f.seek(o)
        a = np.fromfile(f, dtype=dt, count=nel).astype(np.complex128)
        lfn = None
        if "ildg-data-lfn" in rec:
            o2, l2 = rec["ildg-data-lfn"]
            f.seek(o2)
            lfn = f.read(l2).decode().strip("\0 \n")
    U = a.reshape(lt, lz, ly, lx, 4, 3, 3).transpose(4, 0, 1, 2, 3, 5, 6).copy()
    return U, {"shape": [lt, lz, ly, lx], "precision": prec, "lfn": lfn, "format_xml": xml}


def checks(U):
    """Unitarity / determinant deviations and the average plaquette (numpy)."""
    from .field import plaquette
    sub = U[:, ::7, ::5, ::3, ::2]
    I = np.eye(3)
    uu = np.einsum("...ab,...cb->...ac", sub, sub.conj())
    p = plaquette(U)
    return {"max_unitarity_dev": float(np.abs(uu - I).max()),
            "max_det_dev": float(np.abs(np.linalg.det(sub) - 1).max()),
            "plaq": float(p[0]), "plaq_s": float(p[1]), "plaq_t": float(p[2])}


def convert(path, out, extra=None):
    from .io import save_gauge
    U, info = read(path)
    c = checks(U)
    if c["max_unitarity_dev"] > 1e-10 or c["max_det_dev"] > 1e-10:
        raise ValueError(f"{path}: links not SU(3): {c}")
    save_gauge(out, U, {"source": "ILDG", "lfn": info["lfn"] or "", "ildg_shape": json_list(info["shape"]),
                        **{k: v for k, v in c.items()}, **(extra or {})}, precision="double")
    return c, info


def json_list(x):
    return "[" + ",".join(str(i) for i in x) + "]"


if __name__ == "__main__":
    for t, o, l in records(sys.argv[1]):
        print(f"record {t:24s} offset {o:12d} length {l}")
    if len(sys.argv) > 2:
        c, info = convert(sys.argv[1], sys.argv[2])
    else:
        U, info = read(sys.argv[1])
        c = checks(U)
    print(info["lfn"], info["shape"], c)
