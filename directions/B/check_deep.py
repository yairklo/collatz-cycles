"""Deep follow-up checks on Direction B Stage 1 data:
1. Verify S = k + 2 (odd k) mod 5 exact obstruction for k = 1, 3, ..., 39.
2. Check S = k + 1, k + 3, k + 4 for any small-prime (p <= 50) algebraic obstructions.
3. Inspect (d=5, k=6, S=14, p=101) — how many residues hit, orbit counts, etc.
4. Inspect prime powers p^e || D (e >= 2) in d in {1, -1, 5} for k <= 14.
5. Check correlation of ord_p(2), ord_p(3) with UNHIT status for d = 1.
6. Check the exact 2-adic/3-adic properties and cyclic rotation identity on all controls.
"""
from __future__ import annotations

import csv
import math
import os
import sys

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, REPO_ROOT)

from directions.B.analyze_results import cyclic_orbits_count  # noqa: E402
from directions.B.stage1_scan import factor_int, solve_dp_bitmask  # noqa: E402
from lib.collatz import (  # noqa: E402
    D,
    S_range,
    all_A_vectors,
    cycle_sum,
    exponents_from_A,
    load_controls,
)


def check_sk_families() -> None:
    print("=== 1. Exact check: S = k + 2 (odd k = 1..39), p = 5 ===")
    for k in range(1, 40, 2):
        S = k + 2
        val = D(k, S)
        assert val % 5 == 0, f"5 does not divide D({k}, {S})"
        hit, _, nres = solve_dp_bitmask(k, S, 5)
        expected_nres = 1 if k == 1 else 4
        assert (not hit) and nres == expected_nres, (k, S, hit, nres)
    print("  PASS: For all odd k in 1..39, 5 | D(k, k+2) and Sigma(A) != 0 (mod 5) for all A.")

    print("\n=== 2. Check S = k + c (c in {1, 2, 3, 4}, k <= 30) for small primes p <= 50 ===")
    for c in (1, 2, 3, 4):
        found = []
        for k in range(1, 31):
            S = k + c
            val = abs(D(k, S))
            if val <= 1:
                continue
            facs, _ = factor_int(val, rho_steps=20_000)
            for p in sorted(facs):
                if p <= 50:
                    hit, _, nres = solve_dp_bitmask(k, S, p)
                    if not hit:
                        norb = cyclic_orbits_count(k, S)
                        if norb >= p:
                            found.append((k, S, p, norb, nres))
        print(f"  c = S - k = {c}: unhit with p <= min(50, N_orb): {len(found)} cases")
        for row in found[:15]:
            print(f"    k={row[0]:2d}, S={row[1]:2d}, p={row[2]:2d}, N_orb={row[3]:5d}, nres={row[4]}/{row[2]}")


def check_d5_6_14_101() -> None:
    print("\n=== 3. Inspect (k=6, S=14, p=101) ===")
    k, S, p = 6, 14, 101
    hit, _, nres = solve_dp_bitmask(k, S, p)
    # Count exact frequency of each residue mod 101
    counts = [0] * p
    for A in all_A_vectors(k, S):
        counts[cycle_sum(A) % p] += 1
    zeros = [r for r, c in enumerate(counts) if c == 0]
    print(f"  k=6, S=14, p=101: N={sum(counts)}, N_orb={cyclic_orbits_count(k, S)}, hit={hit}, nres={nres}/{p}")
    print(f"  Missed residues mod 101: {zeros}")
    print(f"  Min nonzero count={min(c for c in counts if c > 0)}, Max count={max(counts)}, Mean={sum(counts)/p:.2f}")
    # Also check (k=7, S=12, p=83) and (k=5, S=8, p=13) and (k=8, S=13, p=233)
    for k2, S2, p2 in [(3, 5, 5), (5, 8, 13), (7, 12, 83), (8, 13, 233)]:
        counts2 = [0] * p2
        for A in all_A_vectors(k2, S2):
            counts2[cycle_sum(A) % p2] += 1
        missed = [r for r, c in enumerate(counts2) if c == 0]
        print(
            f"  (k={k2}, S={S2}, p={p2}): N={sum(counts2)}, N_orb={cyclic_orbits_count(k2, S2)}, "
            f"nres={p2 - len(missed)}/{p2}, missed_count={len(missed)}, 0_in_missed={0 in missed}, "
            f"missed_sample={missed[:10]}"
        )


def check_prime_powers() -> None:
    print("\n=== 4. Prime powers p^e || D (e >= 2) for k <= 14 ===")
    for tag, d in (("d1", 1), ("dm1", -1), ("d5", 5)):
        path = os.path.join(OUT_DIR, f"results_{tag}_all.csv")
        with open(path) as f:
            rows = list(csv.DictReader(f))
        pp = [r for r in rows if int(r["vp_D"]) >= 2]
        print(f"  d={d:+d}: {len(pp)} prime-power entries (vp >= 2)")
        for r in pp:
            k, S, p, vp = int(r["k"]), int(r["S"]), int(r["p"]), int(r["vp_D"])
            q = p**vp
            # Check if q | Sigma(A) is hit (exact DP since q is small!)
            if q <= 200_000:
                # Quick exact check via DP mod q? Wait: solve_dp_bitmask works for ANY odd coprime-to-3 modulus q!
                hit_q, _, nres_q = solve_dp_bitmask(k, S, q)
                norb = cyclic_orbits_count(k, S)
                print(
                    f"    k={k:2d}, S={S:2d}, p^e={p}^{vp}={q}, hit_mod_p={r['zero_hit_Sigma_mod_p']}, "
                    f"hit_mod_p^e={hit_q} (nres={nres_q}/{q}), N_orb={norb}"
                )
            else:
                print(f"    k={k:2d}, S={S:2d}, p^e={p}^{vp}={q} (large), hit_mod_p={r['zero_hit_Sigma_mod_p']}")


def check_orders_d1() -> None:
    print("\n=== 5. Multiplicative orders ord_p(2), ord_p(3) for d = 1 (k <= 14) ===")
    path = os.path.join(OUT_DIR, "results_d1_all.csv")
    with open(path) as f:
        rows = list(csv.DictReader(f))
    small_ord = [
        r for r in rows
        if min(int(r["ord_p_2"]), int(r["ord_p_3"])) <= 15
    ]
    print(f"  Triples with min(ord_p(2), ord_p(3)) <= 15: {len(small_ord)}")
    for r in small_ord:
        k, S, p = int(r["k"]), int(r["S"]), int(r["p"])
        norb = cyclic_orbits_count(k, S)
        print(
            f"    k={k:2d}, S={S:2d}, p={p:4d}, ord2={int(r['ord_p_2']):3d}, ord3={int(r['ord_p_3']):3d}, "
            f"N_orb={norb:7d}, hit={r['zero_hit_Sigma_mod_p']}"
        )


def check_rotation_identity() -> None:
    print("\n=== 6. Exact verification of rotation identity 2^{e_1} Sigma(A') = 3 Sigma(A) + D ===")
    checked = 0
    for c in load_controls():
        k, S, A = c["k"], c["S"], c["A"]
        exps = exponents_from_A(A, S)
        # Rotate by 1
        exps_rot = exps[1:] + exps[:1]
        A_rot = []
        s = 0
        for e in exps_rot:
            A_rot.append(s)
            s += e
        lhs = (1 << exps[0]) * cycle_sum(A_rot)
        rhs = 3 * cycle_sum(A) + D(k, S)
        assert lhs == rhs, f"Rotation identity failed on {c}"
        checked += 1
    print(f"  PASS: Rotation identity verified exactly on all {checked} control cycles.")


if __name__ == "__main__":
    check_sk_families()
    check_d5_6_14_101()
    check_prime_powers()
    check_orders_d1()
    check_rotation_identity()
