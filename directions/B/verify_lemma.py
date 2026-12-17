"""Exact verification of Lemma B.1 (Mod-5 obstruction for odd k, S = k + 2)
against controls/cycles.json (all 115 controls + trivial_repeats),
exhaustive vectors, exact bitmask DP, and large-k random sampling.

Also checks which control cycles have odd k and S = k + 2 (must all have 5 | d).
"""
from __future__ import annotations

import json
import os
import random
import sys

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, REPO_ROOT)

from directions.B.stage1_scan import solve_dp_bitmask  # noqa: E402
from lib.collatz import (  # noqa: E402
    CONTROLS_PATH,
    D,
    all_A_vectors,
    cycle_sum,
    load_controls,
    random_A,
    run_against_controls,
)


def lemma_b1_claim(c: dict) -> bool:
    """Lemma B.1: If 5 does not divide d, then no cycle has odd k and S = k + 2."""
    if abs(c["d"]) % 5 != 0:
        return not (c["k"] % 2 == 1 and c["S"] == c["k"] + 2)
    return True


def formula_mod5(A: list[int]) -> int:
    """Exact formula (( -1)^a - 3*(-1)^b ) / 2 mod 5 from the proof of Lemma B.1."""
    k = len(A)
    deltas = [A[i] - i for i in range(k)]
    assert deltas[0] == 0 and deltas[-1] <= 2
    for i in range(k - 1):
        assert deltas[i] <= deltas[i + 1]
    a = next((i for i, d in enumerate(deltas) if d >= 1), k)
    b = next((i for i, d in enumerate(deltas) if d >= 2), k)
    val = ((-1) ** a - 3 * ((-1) ** b)) // 2
    return val % 5


def main() -> None:
    controls = load_controls()
    with open(CONTROLS_PATH) as f:
        trivial_repeats = json.load(f)["trivial_repeats"]

    # 1. Control set test (mandatory Rule 2)
    excluded = run_against_controls(lemma_b1_claim, controls)
    assert excluded == [], f"Lemma B.1 wrongly excluded controls: {excluded}"
    excluded_triv = run_against_controls(lemma_b1_claim, trivial_repeats)
    assert excluded_triv == [], f"Lemma B.1 wrongly excluded trivial repeats: {excluded_triv}"
    print(f"[PASS] run_against_controls: 0/{len(controls)} controls excluded, 0/{len(trivial_repeats)} trivial repeats excluded.")

    # List all control cycles with odd k and S = k + 2 (shows sharpness of 5 nmid d)
    in_family = [c for c in controls if c["k"] % 2 == 1 and c["S"] == c["k"] + 2]
    print(f"[INFO] Control cycles with odd k and S = k + 2: {len(in_family)} (ALL must satisfy 5 | d):")
    for c in in_family:
        assert abs(c["d"]) % 5 == 0
        print(f"   d={c['d']:+3d}, n0={c['n0']:4d}, k={c['k']}, S={c['S']}, D={D(c['k'], c['S'])}, Sigma%5={cycle_sum(c['A']) % 5}")

    # 2. Exhaustive verification of the closed-form formula for all odd k <= 21
    total_vecs = 0
    for k in range(1, 22, 2):
        S = k + 2
        assert D(k, S) % 5 == 0
        inv3_k1 = pow(3, -(k - 1), 5)
        seen = set()
        for A in all_A_vectors(k, S):
            lhs = (inv3_k1 * cycle_sum(A)) % 5
            rhs = formula_mod5(A)
            assert lhs == rhs and lhs != 0, f"Formula mismatch at k={k}, A={A}: {lhs} vs {rhs}"
            seen.add(lhs)
            total_vecs += 1
        expected = {1} if k == 1 else {1, 2, 3, 4}
        assert seen == expected, f"Residue set mismatch at k={k}: {seen}"
    print(f"[PASS] Exhaustive formula check for all odd k <= 21 ({total_vecs} vectors): 100% match, 0 never hit.")

    # 3. Exact DP verification for all odd k <= 99
    for k in range(1, 100, 2):
        S = k + 2
        assert D(k, S) % 5 == 0
        hit, _, nres = solve_dp_bitmask(k, S, 5)
        assert (not hit) and nres == (1 if k == 1 else 4)
    print("[PASS] Exact bitmask DP check for all odd k <= 99: 0 never hit mod 5.")

    # 4. Large-k random verification (k in {51, 101, 501, 1001})
    rng = random.Random(42)
    for k in (51, 101, 501, 1001):
        S = k + 2
        assert D(k, S) % 5 == 0
        inv3_k1 = pow(3, -(k - 1), 5)
        for _ in range(500):
            A = random_A(k, S, rng)
            lhs = (inv3_k1 * cycle_sum(A)) % 5
            rhs = formula_mod5(A)
            assert lhs == rhs and lhs != 0
    print("[PASS] Large-k random check (k in {51, 101, 501, 1001}, 500 samples each): 100% match, 0 never hit.")


if __name__ == "__main__":
    main()
