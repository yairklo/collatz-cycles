"""Stage 1, README rule 2 / falsification.md F3: run every ingredient of the H23 chain, in its
d = 1 form, against controls/cycles.json (115 primitive 3n+d cycles) + the trivial repeats.

For a control cycle of T_d we read "X0" as (smallest element - 1): the largest X0 for which
"every element exceeds X0" holds. Expected: the d = 1-specific ingredients reject some d != 1
(or d = -1, i.e. negative 3n+1) cycles. An ingredient that rejects nothing does not depend on
d = 1 / n_0 > 0 and is an auxiliary tool only.

Run:  python3 directions/A/controls_check.py      Writes results/controls.json and results/controls.md.
"""
from __future__ import annotations

import json
import os
import sys
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
from lib.collatz import cycle_from, load_controls, run_against_controls  # noqa: E402

import mpmath  # noqa: E402

mpmath.mp.dps = 60
DELTA = mpmath.log(3) / mpmath.log(2)

with open(os.path.join(HERE, "..", "..", "controls", "cycles.json")) as f:
    TRIVIAL_REPEATS = json.load(f)["trivial_repeats"]


def elements(c):
    if c.get("elements"):
        return c["elements"]
    el, ex = cycle_from(c["n0"], c["d"])
    assert ex == c["exps"]
    return el


def blocks(c):
    """H23 Definition 6 in accelerated form. Local minima = odd elements whose incoming exponent
    is >= 2. Returns list of (n_i, k_i, l_i, index) in cycle order; [] if m = 0."""
    el, ex = elements(c), c["exps"]
    k = len(el)
    mins = [j for j in range(k) if ex[j - 1] >= 2]
    out = []
    for j in mins:
        t = j
        while ex[t % k] == 1:
            t += 1
        out.append((el[j], t - j + 1, ex[t % k] - 1, j))
    return out


def C(n, d):
    """Terras/H23 operator for 3n+d: n/2 if even, (3n+d)/2 if odd."""
    return n // 2 if n % 2 == 0 else (3 * n + d) // 2


def Citer(n, d, t):
    for _ in range(t):
        n = C(n, d)
    return n


# ---------------------------------------------------------------- ingredients, d = 1 form
def ing_m_positive(c):
    """S > k  =>  m >= 1 (a d=1 positive cycle has a descent). Uses 2^S > 3^k, i.e. n_0 > 0."""
    return len(blocks(c)) >= 1


def ing_lemma8_d1(c):
    """H23 Lemma 8 (d = 1): a run of k o-steps from n forces n = -1 mod 2^k."""
    return all((n + 1) % (1 << k) == 0 for n, k, l, _ in blocks(c))


def ing_lemma8_general(c):
    """Same lemma for general d: n = -d mod 2^k (sanity check of the block extraction; must
    accept every control)."""
    return all((n + c["d"]) % (1 << k) == 0 for n, k, l, _ in blocks(c))


def ing_lemma9_d1(c):
    """H23 Lemma 9 (d = 1): if l_i >= 2 then n' = (n_i - 1)/2 merges: C^{k+2}(n_i) = C^{k+1}(n')."""
    for n, k, l, _ in blocks(c):
        if l >= 2:
            if Citer(n, c["d"], k + 2) != Citer((n - 1) // 2, c["d"], k + 1):
                return False
    return True


def ing_lemma11_consequence(c):
    """Consequence used in H23 Lemma 11 / Cor 13 / Lemma 26: l_i >= 2 => n_i > 2 X0, where
    X0 = (smallest element - 1). For d = 1 this rests on Lemma 9 + 'every n <= X0 reaches 1'."""
    X0 = min(elements(c)) - 1
    return all(n > 2 * X0 for n, k, l, _ in blocks(c) if l >= 2)


def ing_lemma20(c):
    """H23 Lemma 20 / SdW10 Lemma 6: consecutive minima satisfy n_{i+1} < n_i^delta."""
    b = blocks(c)
    if not b:
        return True
    return all(mpmath.mpf(b[(i + 1) % len(b)][0]) < mpmath.mpf(b[i][0]) ** DELTA for i in range(len(b)))


def ing_thm16_lower(c):
    """H23 Thm 16 left half: delta < (K+L)/K  <=>  2^S > 3^k (exact). Uses n > 0 and d > 0."""
    return (1 << c["S"]) > 3 ** c["k"]


def ing_thm16_upper_amgm(c):
    """H23 Thm 16 right half, exact AM-GM form: 2^S <= (3 + mu)^k, mu = (1/k) sum 1/n (d = 1)."""
    el = elements(c)
    mu = sum(Fraction(1, n) for n in el) / len(el)
    return Fraction(1 << c["S"]) <= (3 + mu) ** len(el)


def ing_thm27_sum(c):
    """H23 Thm 27 core: sum_{odd n in cycle} 1/n <= (3/4) K / X0, X0 = min - 1 (vacuous if X0 = 0)."""
    el = elements(c)
    X0 = min(el) - 1
    if X0 <= 0:
        return True
    return sum(Fraction(1, n) for n in el) <= Fraction(3, 4) * len(el) / X0


def ing_lemma20_hyp(c):
    """Lemma 20 with its stated hypothesis n_i > 3 (H23: 'as n_i > X0 > 3'): vacuous if some
    minimum <= 3."""
    b = blocks(c)
    if not b or min(x[0] for x in b) <= 3:
        return True
    return ing_lemma20(c)


INGREDIENTS = [
    ("m >= 1 (descent exists)", ing_m_positive, "n_0 > 0 (2^S > 3^k)"),
    ("H23 Lemma 8, d=1: n = -1 mod 2^k", ing_lemma8_d1, "d = 1"),
    ("Lemma 8, general d: n = -d mod 2^k", ing_lemma8_general, "none (auxiliary sanity)"),
    ("H23 Lemma 9, d=1: (n-1)/2 merges if l >= 2", ing_lemma9_d1, "d = 1"),
    ("H23 Lemma 11 step: l >= 2 => n > 2 X0", ing_lemma11_consequence, "d = 1 via X0"),
    ("H23 Lemma 20: n_{i+1} < n_i^delta", ing_lemma20, "d = 1 (a 3^k - 1), n > X0 > 3"),
    ("H23 Lemma 20 with hypothesis all minima > 3", ing_lemma20_hyp, "d = 1 (a 3^k - 1)"),
    ("H23 Thm 16 lower: 2^S > 3^k", ing_thm16_lower, "n_0 > 0"),
    ("H23 Thm 16 upper (AM-GM, d=1): 2^S <= (3+mu)^k", ing_thm16_upper_amgm, "d = 1"),
    ("H23 Thm 27 sum: sum 1/n <= (3/4) K / X0", ing_thm27_sum, "d = 1 via X0, Lemma 9"),
]


def main():
    controls = load_controls()
    res = []
    for name, f, line in INGREDIENTS:
        bad = run_against_controls(f, controls)
        bad_triv = [t for t in TRIVIAL_REPEATS if not f(t)]
        res.append(dict(ingredient=name, expected_d1_line=line, n_rejected=len(bad),
                        rejected_by_d={str(d): sorted(x["n0"] for x in bad if x["d"] == d)
                                       for d in sorted({x["d"] for x in bad})},
                        rejects_d1_trivial=bool([x for x in bad if x["d"] == 1]) or bool(bad_triv),
                        rejects_trivial_repeats=len(bad_triv)))
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    with open(os.path.join(HERE, "results", "controls.json"), "w") as fo:
        json.dump(res, fo, indent=1)
    L = ["# Ingredients vs control set (generated by controls_check.py; do not edit)", "",
         f"{len(controls)} control cycles + {len(TRIVIAL_REPEATS)} trivial repeats. 'X0' := min element - 1.", "",
         "| ingredient | where d=1 / n0>0 enters | # controls rejected | rejects d=1 trivial (or repeats)? | rejected (d: minima) |",
         "|---|---|---|---|---|"]
    for r in res:
        rej = "; ".join(f"d={d}: {v[:6]}{'...' if len(v) > 6 else ''}" for d, v in list(r["rejected_by_d"].items())[:8])
        more = " ..." if len(r["rejected_by_d"]) > 8 else ""
        L.append(f"| {r['ingredient']} | {r['expected_d1_line']} | {r['n_rejected']} | "
                 f"{r['rejects_d1_trivial']} ({r['rejects_trivial_repeats']}) | {rej}{more} |")
    with open(os.path.join(HERE, "results", "controls.md"), "w") as fo:
        fo.write("\n".join(L) + "\n")
    for r in res:
        print(r["n_rejected"], r["rejects_d1_trivial"], r["ingredient"], list(r["rejected_by_d"])[:12])


if __name__ == "__main__":
    main()
