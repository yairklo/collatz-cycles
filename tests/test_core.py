"""Stage-0 sanity checks. Run:  python3 tests/test_core.py   (or: pytest tests/)

If any of these fail, the shared conventions are broken -- fix that before any research.
"""
import os
import random
import sys
from fractions import Fraction

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lib.collatz import (D, S_min, S_range, all_A_vectors, check_equation, count_A_vectors,  # noqa: E402
                         cumulative, cycle_from, cycle_sum, find_cycles_by_equation,
                         is_cycle_vector, load_controls, log2_3, log2_3_convergents, m_blocks,
                         n0_from_A, product_identity, random_A, run_against_controls)
import json  # noqa: E402

CONTROLS = load_controls()
with open(os.path.join(os.path.dirname(__file__), "..", "controls", "cycles.json")) as f:
    TRIVIAL_REPEATS = json.load(f)["trivial_repeats"]


def test_known_cycles_present():
    have = {(c["d"], c["n0"]) for c in CONTROLS}
    for d, n in [(1, 1), (-1, 1), (-1, 5), (-1, 17), (5, 1), (5, 19), (5, 23), (5, 187), (5, 347)]:
        assert (d, n) in have, (d, n)
    assert [c["n0"] for c in CONTROLS if c["d"] == 1] == [1], "only the trivial cycle for d=1"
    assert sorted(c["n0"] for c in CONTROLS if c["d"] == -1) == [1, 5, 17]
    assert sorted(c["n0"] for c in CONTROLS if c["d"] == 5) == [1, 19, 23, 187, 347]


def test_equation_on_every_control():
    for c in CONTROLS + TRIVIAL_REPEATS:
        assert check_equation(c["n0"], c["exps"], c["d"]), c
        A, S = cumulative(c["exps"])
        assert A == c["A"] and S == c["S"]
        assert n0_from_A(A, S, c["d"]) == c["n0"]
        assert is_cycle_vector(A, S, c["d"]) == c["n0"]
        assert m_blocks(c["exps"]) == c["m"]
        assert S in S_range(c["k"], c["d"]), c


def test_product_identity_and_rotation():
    for c in CONTROLS:
        elems, exps = cycle_from(c["n0"], c["d"])
        assert exps == c["exps"]
        assert product_identity(elems, c["S"], c["d"])
        # every rotation is also a solution of the cycle equation, with its own n_0
        for r in range(len(exps)):
            assert check_equation(elems[r], exps[r:] + exps[:r], c["d"])


def test_worked_examples():
    # 3n+5, cycle 19 -> 31 -> 49 -> 19: D = 2^5 - 3^3 = 5 = d, Sigma = 19
    assert D(3, 5) == 5 and cycle_sum([0, 1, 2]) == 19
    # same vector with d = 1 would need 5 | 19: not a cycle
    assert is_cycle_vector([0, 1, 2], 5, 1) is None and n0_from_A([0, 1, 2], 5, 1) == Fraction(19, 5)
    # 3n-1, cycle 5 -> 7 -> 5: n0 * (8 - 9) = -1 * (3 + 2)
    assert check_equation(5, [1, 2], -1)
    # trivial cycle
    assert check_equation(1, [2], 1) and is_cycle_vector([0], 2, 1) == 1


def test_brute_force_matches_controls():
    """The C cycle finder and the equation-based brute force must agree for small k."""
    for d, kmax in [(1, 10), (-1, 9), (5, 7), (7, 6), (-5, 7), (11, 5)]:
        found = find_cycles_by_equation(kmax, d)
        brute = {n for n in found}
        expected = set()
        for c in CONTROLS:
            if c["d"] == d and c["k"] <= kmax:
                expected |= set(cycle_from(c["n0"], d)[0])
        # brute also returns non-primitive cycles (gcd(n0, d) > 1); drop them
        from math import gcd
        brute = {n for n in brute if gcd(n, abs(d)) == 1}
        assert brute == expected, (d, sorted(brute ^ expected)[:10])
    # d = 1: only the trivial cycle and its repetitions, for every k <= 10
    found = find_cycles_by_equation(10, 1)
    assert set(found) == {1}
    assert sorted(found[1]) == [(r, 2 * r) for r in range(1, 11)]


def test_enumerators():
    assert sum(1 for _ in all_A_vectors(5, 9)) == count_A_vectors(5, 9) == 70
    rng = random.Random(0)
    for _ in range(100):
        A = random_A(7, 12, rng)
        assert A[0] == 0 and all(A[i] < A[i + 1] for i in range(6)) and A[-1] <= 11
    assert S_min(1) == 2 and S_min(5) == 8 and S_min(12) == 20
    assert list(S_range(3, 1)) == [5, 6]


def test_log2_3():
    x = log2_3(50)
    assert str(x).startswith("1.58496250072115618145373894394781650875981440769")
    conv = log2_3_convergents(10)
    assert conv[:8] == [(1, 1), (2, 1), (3, 2), (8, 5), (19, 12), (65, 41), (84, 53), (485, 306)]


def test_control_runner():
    # a deliberately wrong "lemma": "every cycle has k >= 2" -- must be caught by the trivial cycle
    bad = run_against_controls(lambda c: c["k"] >= 2)
    assert any(c["d"] == 1 for c in bad)
    # a d-independent true statement excludes nothing
    assert run_against_controls(lambda c: c["n0"] * D(c["k"], c["S"]) == c["d"] * cycle_sum(c["A"])) == []


if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for t in tests:
        t()
        print("ok  ", t.__name__)
    print(f"all {len(tests)} tests passed; {len(CONTROLS)} control cycles")
