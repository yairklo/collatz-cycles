"""Fast self-tests for single_candidate.py.  Run: python3 directions/A/test_single_candidate.py"""
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", ".."))
from fractions import Fraction  # noqa: E402

from lib.collatz import load_controls  # noqa: E402
from single_candidate import Problem, v2  # noqa: E402


def test_residue_gives_exact_first_block():
    rng = random.Random(3)
    for d in (1, 5, 7, 13):
        for _ in range(200):
            k1, l1 = rng.randint(1, 30), rng.randint(1, 20)
            r, M = Problem(d, 1, 1, 1).residue(k1, l1)
            n = r + M * rng.randint(1, 10**6)
            k = v2(n + d)
            a = (n + d) >> k
            assert k == k1 and v2(a * 3**k - d) == l1


def test_block_identity_exact_on_controls():
    """Lemma S1 (general d) on every control with m >= 1, exact rationals."""
    for c in load_controls():
        if c["m"] < 1:
            continue
        d = c["d"]
        el, ex = c.get("elements"), c["exps"]
        if not el:
            continue
        k = len(el)
        mins = [j for j in range(k) if ex[j - 1] >= 2]
        bl = []
        for j in mins:
            t = j
            while ex[t % k] == 1:
                t += 1
            bl.append((el[j], ex[t % k] - 1))
        p = Fraction(1)
        for i in range(len(bl)):
            n_next, l = bl[(i + 1) % len(bl)][0], bl[i][1]
            p *= Fraction(n_next + d) / (n_next + Fraction(d, 2**l))
        assert p == Fraction(2**c["S"], 3**c["k"]), c


def test_trivial_and_small_controls_found():
    for r in (1, 2, 3):
        _, o = Problem(1, r, r, r).run()
        assert [a for a, _ in o["cycle"]] == [1]
    for c in load_controls():
        if c["d"] in (5, 7) and c["m"] >= 1:
            _, o = Problem(c["d"], c["k"], c["S"] - c["k"], c["m"]).run()
            assert any(a == c["n0"] for a, _ in o["cycle"]), c


if __name__ == "__main__":
    for name, f in list(globals().items()):
        if name.startswith("test_"):
            f()
            print("ok  ", name)
