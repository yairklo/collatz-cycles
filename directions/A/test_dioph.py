"""Self-tests for directions/A/dioph.py.  Run:  python3 directions/A/test_dioph.py"""
import math
import os
import random
import sys
from fractions import Fraction

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dioph import (delta_bounds, delta_convergents, fractions_between, h23_eps_thm21,  # noqa: E402
                   h23_largest_m2, h23_m2_admissible, iv_bounds, simplest_between)


def brute_simplest(a, b):
    q = 1
    while True:
        p = math.floor(a * q) + 1
        if Fraction(p, q) < b:
            return Fraction(p, q)
        q += 1


def test_simplest_between():
    rng = random.Random(1)
    for _ in range(3000):
        x = Fraction(rng.randint(1, 500), rng.randint(1, 500))
        y = x + Fraction(rng.randint(1, 100), rng.randint(1, 3000))
        assert simplest_between(x, y) == brute_simplest(x, y), (x, y)


def test_fractions_between():
    rng = random.Random(2)
    for _ in range(300):
        a = Fraction(rng.randint(1, 300), rng.randint(1, 300))
        b = a + Fraction(rng.randint(1, 50), rng.randint(50, 500))
        T = rng.randint(1, 60)
        brute = sorted({Fraction(p, q) for q in range(1, T + 1)
                        for p in range(math.floor(a * q), math.ceil(b * q) + 1) if a < Fraction(p, q) < b})
        assert fractions_between(a, b, T) == brute


def test_delta_exact_sides():
    lo, hi = delta_bounds(100)
    for n, (p, q) in enumerate(delta_convergents(30)[:12]):
        # exact: p/q > delta  <=>  2^p > 3^q ; must agree with the interval enclosure
        above = (1 << p) > 3 ** q
        assert above == (Fraction(p, q) > hi) and (not above) == (Fraction(p, q) < lo)


def test_m2_admissible_is_initial_segment():
    for (m, K, X0) in [(91, 7 * 10**11, 704 * 2**60), (91, 10**18, 2**71), (100, 10**21, 2**71)]:
        M = h23_largest_m2(m, K, X0)
        assert all(h23_m2_admissible(m, x, K, X0) for x in range(1, M + 1))
        assert all(not h23_m2_admissible(m, x, K, X0) for x in range(M + 1, m + 1))


def test_eps_decreasing_in_K():
    X0 = 2**71
    for m2 in (0, 50, 90, 91):
        e = [iv_bounds(h23_eps_thm21(92, m2, K, X0))[1] for K in (10**18, 10**19, 10**20, 10**21)]
        assert all(e[i] > e[i + 1] for i in range(3)), (m2, e)


if __name__ == "__main__":
    for name, f in list(globals().items()):
        if name.startswith("test_"):
            f()
            print("ok  ", name)
