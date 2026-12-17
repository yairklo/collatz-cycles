"""Core library for the collatz-cycles project.

Standard library only (no numpy / mpmath needed). All arithmetic is exact (int / Fraction);
high-precision logarithms use decimal.Decimal.

Conventions (binding for the whole project, see README.md):
  T_d(n) = (3n + d) / 2^{v2(3n + d)} on odd n, with d odd and gcd(d, 3) = 1.
  A cycle has k odd elements n_0..n_{k-1}, exponents e_1..e_k >= 1, S = sum(e).
  Cumulative sums A_0 = 0, A_i = e_1 + ... + e_i  (so 0 = A_0 < A_1 < ... < A_{k-1} <= S-1).
  Cycle equation:  n_0 * (2^S - 3^k) = d * sum_{i=0}^{k-1} 3^{k-1-i} * 2^{A_i}
  m (number of blocks, Simons-de Weger "m-cycle") = #{i : e_i >= 2}.
Our target case: d = 1, n_0 > 0.
"""
from __future__ import annotations

import json
import os
import random
from decimal import Decimal, getcontext
from fractions import Fraction
from itertools import combinations
from math import comb, gcd
from typing import Callable, Iterator, Sequence

HERE = os.path.dirname(os.path.abspath(__file__))
CONTROLS_PATH = os.path.join(HERE, "..", "controls", "cycles.json")


# ---------------------------------------------------------------- the map
def v2(x: int) -> int:
    """2-adic valuation of a nonzero integer."""
    if x == 0:
        raise ValueError("v2(0) is undefined")
    return (x & -x).bit_length() - 1


def T(n: int, d: int = 1) -> tuple[int, int]:
    """One accelerated step. Returns (T_d(n), e) with e = v2(3n + d). n must be odd."""
    if n % 2 == 0:
        raise ValueError("T is defined on odd integers")
    y = 3 * n + d
    e = v2(y)
    return y >> e, e


def cycle_from(n: int, d: int = 1, max_steps: int = 10**6) -> tuple[list[int], list[int]]:
    """If n lies on a cycle of T_d, return (elements, exponents) starting at n. Else raise."""
    elems, exps, x = [n], [], n
    for _ in range(max_steps):
        x, e = T(x, d)
        exps.append(e)
        if x == n:
            return elems, exps
        elems.append(x)
    raise ValueError(f"{n} did not return within {max_steps} steps (not on a cycle?)")


def rotate_to_min(elems: list[int], exps: list[int]) -> tuple[list[int], list[int]]:
    """Rotate a cycle so it starts at the element of smallest absolute value."""
    i = min(range(len(elems)), key=lambda j: abs(elems[j]))
    return elems[i:] + elems[:i], exps[i:] + exps[:i]


# ---------------------------------------------------------------- the cycle equation
def cumulative(exps: Sequence[int]) -> tuple[list[int], int]:
    """Exponents e_1..e_k -> (A_0..A_{k-1}, S)."""
    A, s = [], 0
    for e in exps:
        A.append(s)
        s += e
    return A, s


def exponents_from_A(A: Sequence[int], S: int) -> list[int]:
    return [A[i + 1] - A[i] for i in range(len(A) - 1)] + [S - A[-1]]


def cycle_sum(A: Sequence[int]) -> int:
    """sum_{i=0}^{k-1} 3^{k-1-i} 2^{A_i}."""
    k = len(A)
    return sum(3 ** (k - 1 - i) << a for i, a in enumerate(A))


def D(k: int, S: int) -> int:
    """2^S - 3^k."""
    return (1 << S) - 3**k


def n0_from_A(A: Sequence[int], S: int, d: int = 1) -> Fraction:
    """The (rational) value n_0 = d * Sigma / (2^S - 3^k) forced by the cycle equation."""
    k = len(A)
    den = D(k, S)
    if den == 0:
        raise ZeroDivisionError("2^S = 3^k is impossible for k >= 1")
    return Fraction(d * cycle_sum(A), den)


def is_cycle_vector(A: Sequence[int], S: int, d: int = 1) -> int | None:
    """If the vector (A, S) gives an odd integer n_0 that really generates this cycle, return n_0."""
    q = n0_from_A(A, S, d)
    if q.denominator != 1 or q.numerator % 2 == 0:
        return None
    n0 = q.numerator
    exps = exponents_from_A(A, S)
    x = n0
    for e in exps:  # check the exponents really are the 2-adic valuations
        y = 3 * x + d
        if y == 0 or v2(y) != e:
            return None
        x = y >> e
    return n0 if x == n0 else None


def check_equation(n0: int, exps: Sequence[int], d: int = 1) -> bool:
    A, S = cumulative(exps)
    return n0 * D(len(exps), S) == d * cycle_sum(A)


def product_identity(elems: Sequence[int], S: int, d: int = 1) -> bool:
    """2^S = prod (3 + d/n_i) -- exact check."""
    p = Fraction(1)
    for n in elems:
        p *= Fraction(3 * n + d, n)
    return p == 2**S


def m_blocks(exps: Sequence[int]) -> int:
    """Number of blocks (Simons-de Weger m) = number of exponents >= 2."""
    return sum(1 for e in exps if e >= 2)


# ---------------------------------------------------------------- log2(3) and convergents
def log2_3(digits: int = 60) -> Decimal:
    getcontext().prec = digits + 10
    return Decimal(3).ln() / Decimal(2).ln()


def continued_fraction(x: Decimal, terms: int = 30) -> list[int]:
    cf = []
    for _ in range(terms):
        a = int(x)
        cf.append(a)
        frac = x - a
        if frac == 0:
            break
        x = 1 / frac
    return cf


def convergents(cf: Sequence[int]) -> list[tuple[int, int]]:
    """Return list of (p, q) with p/q -> x. For x = log2 3, p plays S and q plays k."""
    out = []
    p0, q0, p1, q1 = 1, 0, cf[0], 1
    out.append((p1, q1))
    for a in cf[1:]:
        p0, q0, p1, q1 = p1, q1, a * p1 + p0, a * q1 + q0
        out.append((p1, q1))
    return out


def log2_3_convergents(n: int = 20) -> list[tuple[int, int]]:
    """(S, k) pairs from the continued fraction of log2 3: 1/1, 2/1, 3/2, 8/5, 19/12, 65/41, ..."""
    return convergents(continued_fraction(log2_3(), n + 2))[:n]


def S_min(k: int) -> int:
    """Smallest S with 2^S > 3^k."""
    return (3**k).bit_length()


def S_range_d1(k: int) -> range:
    """For d = 1 and n_i >= 1: 3^k < 2^S = prod(3 + 1/n_i) <= 4^k, so S_min(k) <= S <= 2k."""
    return range(S_min(k), 2 * k + 1)


def tight_pairs(k_max: int, top: int = 30) -> list[tuple[int, int, float]]:
    """(k, S, (2^S - 3^k)/3^k) for 1 <= k <= k_max, S = S_min(k), sorted by relative gap.
    These are the (k, S) where 2^S - 3^k is relatively small -- where cycles 'almost' exist."""
    rows = []
    for k in range(1, k_max + 1):
        S = S_min(k)
        rows.append((k, S, float(Fraction(D(k, S), 3**k))))
    rows.sort(key=lambda r: r[2])
    return rows[:top]


# ---------------------------------------------------------------- enumerators
def all_A_vectors(k: int, S: int) -> Iterator[list[int]]:
    """All A with 0 = A_0 < A_1 < ... < A_{k-1} <= S-1. There are C(S-1, k-1) of them."""
    for rest in combinations(range(1, S), k - 1):
        yield [0, *rest]


def count_A_vectors(k: int, S: int) -> int:
    return comb(S - 1, k - 1)


def random_A(k: int, S: int, rng: random.Random) -> list[int]:
    return [0, *sorted(rng.sample(range(1, S), k - 1))]


def S_range(k: int, d: int = 1) -> range:
    """All S that a cycle of T_d on positive odd integers with k odd elements can have.
    From 2^S = prod(3 + d/n_i) with n_i >= 1 odd:
      d > 0:  3^k < 2^S <= (3 + d)^k
      d < 0:  k <= S (each e_i >= 1) and 2^S < 3^k."""
    if d > 0:
        hi = ((3 + d) ** k).bit_length() - 1  # largest S with 2^S <= (3+d)^k
        return range(S_min(k), hi + 1)
    return range(k, S_min(k))


def exhaustive_pairs(k_max: int, d: int = 1) -> Iterator[tuple[int, int]]:
    """All (k, S) with k <= k_max that a positive cycle of T_d could have."""
    for k in range(1, k_max + 1):
        for S in S_range(k, d):
            yield k, S


def find_cycles_by_equation(k_max: int, d: int = 1) -> dict[int, list[tuple[int, int]]]:
    """Brute force over every parity vector with k <= k_max: return {n0: [(k, S), ...]} for every
    vector whose forced n_0 is a positive odd integer that really generates it. Exponential --
    keep k_max small (d=1, k_max=10 takes seconds)."""
    found: dict[int, list[tuple[int, int]]] = {}
    for k, S in exhaustive_pairs(k_max, d):
        for A in all_A_vectors(k, S):
            n0 = is_cycle_vector(A, S, d)
            if n0 is not None and n0 > 0:
                found.setdefault(n0, []).append((k, S))
    return found


# ---------------------------------------------------------------- control set
def load_controls(path: str = CONTROLS_PATH) -> list[dict]:
    with open(path) as f:
        return json.load(f)["cycles"]


def run_against_controls(claim: Callable[[dict], bool], controls: list[dict] | None = None) -> list[dict]:
    """claim(cycle) must return True if the cycle is CONSISTENT with your lemma.
    Returns the list of control cycles the lemma would (wrongly) exclude.
    Each control dict has: d, n0 (> 0, smallest element), k, S, m, exps, A, elements (if short), note.
    Remember: for d != 1 or the 'd=1 negative' controls, a lemma whose proof never uses d = 1
    and n_0 > 0 must accept them -- an empty return list on a d=1-specific lemma is NOT evidence."""
    controls = controls if controls is not None else load_controls()
    return [c for c in controls if not claim(c)]
