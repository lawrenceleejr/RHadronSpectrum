import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "workflows"))
from pacs_fetch import extend  # noqa: E402


def test_extend_keeps_known_and_spreads():
    L = list(range(600))
    old = L[::5]
    p = extend(L, old, 240)
    assert len(p) == 240 and set(old) <= set(p) and p == sorted(p)
    assert max(b - a for a, b in zip(p, p[1:])) <= 4
    assert extend(L, old, 100) == old          # never drops known ones
    assert extend(L, old, 10 ** 6) == L
