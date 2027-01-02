"""The memory-saving path of cli.gluelump_measure (spatial links only) is bit-identical to the full link fields."""
import numpy as np

from rhadron.cli import gluelump_measure
from rhadron.gauge.field import random_gauge
from rhadron.gauge.smear import ape_spatial
from rhadron.operators.gluelump import measure
from rhadron.static import static_links

G = {"ape_alpha": 0.5, "ape_levels": [1, 3], "shapes": ["plaq", "rect", "chair", "lplaq"], "tmax": 2}


def test_spatial_links_only_identical():
    U = random_gauge((4, 4, 4, 4), np.random.default_rng(5), eps=0.4)
    out, _ = gluelump_measure(U, G, np, True)
    V = [ape_spatial(U, G["ape_alpha"], n) for n in G["ape_levels"]]
    ref, _ = measure(V, {a: static_links(U, a) for a in ("HYP2", "HYP1")}, G["tmax"], shapes=G["shapes"])
    n = 0
    for act, d in ref.items():
        for (ir, cl), c in d.items():
            assert np.array_equal(out[f"{act}/{ir}{cl}"], c)
            n += 1
    assert n == len(out) > 0
