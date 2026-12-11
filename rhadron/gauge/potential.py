"""Static quark potential from on-axis Wilson loops, for scale setting (Sommer parameter r0).

W(r, t) = Re tr[ S_r(x) L_t(x + r i) S_r(x + t 4)^dag L_t(x)^dag ] / 3, averaged over sites and the three
spatial directions.  Spatial lines S_r use APE-smeared spatial links (ground-state overlap); temporal
lines L_t use HYP2 links (signal/noise; the self-energy shift cancels in r0).  Works with numpy or cupy.
"""
import numpy as np

from ..backend import get_xp
from ..static import static_links
from .field import dag, mul, shift
from .smear import ape_spatial

T = 3   # direction label of time (mu = x, y, z, t = 0, 1, 2, 3; field.SITE_AXIS)


def wilson_loops(U, rmax=8, tmax=8, ape_alpha=0.5, ape_n=20, temporal="HYP2"):
    """U[mu, t, z, y, x, 3, 3] (mu = x, y, z, t).  Returns W[rmax+1, tmax+1] (W[0, :] = W[:, 0] = 1)."""
    xp = get_xp(U)
    Us = ape_spatial(U, ape_alpha, ape_n)
    V4 = static_links(U, temporal)                        # [t, z, y, x, 3, 3]
    eye = xp.broadcast_to(xp.eye(3, dtype=U.dtype), V4.shape).copy()
    W = np.zeros((rmax + 1, tmax + 1))
    W[0, :] = W[:, 0] = 1.0
    # temporal lines L_t(x) = V4(x) V4(x+4) ... V4(x+(t-1)4), for every starting site
    Ls = [eye]
    for t in range(1, tmax + 1):
        Ls.append(mul(Ls[-1], shift(V4, T, t - 1)))
    for d in range(3):                                    # spatial direction x, y, z
        Ui = Us[d]
        S = eye
        for r in range(1, rmax + 1):
            S = mul(S, shift(Ui, d, r - 1))               # S_r(x) = U_i(x) ... U_i(x+(r-1)i)
            for t in range(1, tmax + 1):
                L_far = shift(Ls[t], d, r)                # L_t(x + r i)
                S_up = shift(S, T, t)                     # S_r(x + t 4)
                loop = mul(mul(S, L_far), mul(dag(S_up), dag(Ls[t])))
                W[r, t] += float(xp.real(xp.einsum("...aa->...", loop)).mean()) / 3.0 / 3.0
    return W


def wilson_loops_multi(U, levels=(10, 25, 50), rmax=8, tmax=12, ape_alpha=0.5, temporal="HYP2", dtype=None):
    """Smearing-matrix Wilson loops W[i, j, r, t]: spatial line at time 0 built from APE level i, at time t
    from level j (variational basis for the static potential).  Computed in single precision by default
    (complex64: the loops are averages of O(1) traces; ample for the potential and ~30x faster on
    consumer GPUs).  W[:, :, 0, :] and W[:, :, :, 0] are not used by the analysis."""
    xp = get_xp(U)
    dtype = dtype or xp.complex64
    U = U.astype(dtype)
    V4 = static_links(U, temporal).astype(dtype)
    eye = xp.broadcast_to(xp.eye(3, dtype=dtype), V4.shape).copy()
    L = len(levels)
    W = np.zeros((L, L, rmax + 1, tmax + 1))
    Ls = [eye]
    for t in range(1, tmax + 1):
        Ls.append(mul(Ls[-1], shift(V4, T, t - 1)))
    # smeared spatial links per level (incremental APE)
    smeared, cur, done = [], U, 0
    for n in levels:
        cur = ape_spatial(cur, ape_alpha, n - done).astype(dtype)
        done = n
        smeared.append(cur)
    for d in range(3):
        S = [eye] * L
        for r in range(1, rmax + 1):
            S = [mul(S[i], shift(smeared[i][d], d, r - 1)) for i in range(L)]
            for t in range(1, tmax + 1):
                L_far = shift(Ls[t], d, r)
                Lt_dag = dag(Ls[t])
                for i in range(L):
                    A = mul(S[i], L_far)                       # bottom line (level i) + far temporal line
                    for j in range(L):
                        S_up = shift(S[j], T, t)               # top line (level j)
                        loop = mul(A, mul(dag(S_up), Lt_dag))
                        W[i, j, r, t] += float(xp.real(xp.einsum("...aa->...", loop)).mean()) / 3.0 / 3.0
    return W
