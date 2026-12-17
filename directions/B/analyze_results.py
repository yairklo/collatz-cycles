"""Detailed analysis of Stage 1 scan results:
1. Exact cyclic orbit count N_orb(k, S) via Burnside's lemma.
2. Check every UNHIT triple for d in {1, -1, 5} against N_orb(k, S) vs p.
3. Check the infinite family (k odd, S = k + 2, p = 5) and test for any other
   structural small-prime obstructions (e.g. p <= N_orb(k, S)).
4. Resolve the 3 NOT_HIT_IN_SAMPLE entries in results_large_and_adversarial.csv.
5. Summarize comparison with controls/cycles.json.
"""
from __future__ import annotations

import csv
import math
import os
import random
import sys
from fractions import Fraction

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, REPO_ROOT)

from directions.B.stage1_scan import (  # noqa: E402
    factor_int,
    solve_dp_bitmask,
    solve_random_witness,
    verify_witness,
)
from lib.collatz import D, S_range, all_A_vectors, count_A_vectors, cycle_sum, load_controls  # noqa: E402


def euler_phi(n: int) -> int:
    res = n
    facs, cof = factor_int(n)
    assert cof == 1
    for p in facs:
        res = res // p * (p - 1)
    return res


def cyclic_orbits_count(k: int, S: int) -> int:
    """Exact number of cyclic equivalence classes of compositions (e_1..e_k) of S (e_i >= 1).
    By Burnside's lemma on Z/kZ acting on C(S-1, k-1) compositions:
      N_orb(k, S) = (1/k) * sum_{g | gcd(k, S)} phi(g) * C(S/g - 1, k/g - 1)
    Wait: a rotation by r (with g = k/gcd(k, r)) fixes a composition iff it has period k/g,
    which requires g | S and gives C(S/g - 1, k/g - 1) fixed compositions?
    Wait: CAREFUL! Let's check with k=2, S=4!
    Compositions of 4 into 2 parts: (1,3), (2,2), (3,1) -> 3 compositions = C(3,1).
    Cyclic orbits: {(1,3),(3,1)} and {(2,2)} -> 2 orbits!
    Formula: g=1: phi(1)*C(3,1) = 3; g=2: phi(2)*C(1,0) = 1. (3+1)/2 = 2! EXACT!
    Wait: is a composition of S into k parts fixed by shift by r iff period divides gcd(k, r)?
    Let d = gcd(k, r), g = k/d (the order of the shift in Z/kZ).
    A sequence of length k is invariant under shift by d iff it consists of g identical blocks
    of length d = k/g. The sum of each block must be S/g (so g | S), and the number of
    positive-integer compositions of S/g into k/g parts is C(S/g - 1, k/g - 1).
    How many r in {0..k-1} have k/gcd(k, r) = g? Exactly phi(g)!
    Wait: check k=4, S=6: gcd(4,6)=2.
    Compositions of 6 into 4 parts: C(5,3) = 10:
      (1,1,1,3)x4 -> 1 orbit
      (1,1,2,2)x4 -> 1 orbit
      (1,2,1,2)x2 -> 1 orbit
    Total: 3 orbits!
    Formula: g=1: 1*C(5,3)=10; g=2: 1*C(2,1)=2. (10+2)/4 = 3! EXACT!
    """
    g0 = math.gcd(k, S)
    total = 0
    for g in range(1, g0 + 1):
        if g0 % g == 0:
            total += euler_phi(g) * math.comb(S // g - 1, k // g - 1)
    assert total % k == 0
    return total // k


def analyze_csv(tag: str, d: int) -> None:
    path = os.path.join(OUT_DIR, f"results_{tag}_all.csv")
    with open(path) as f:
        rows = list(csv.DictReader(f))
    print(f"\n==================== d = {d:+d} ({tag}) ====================")
    print(f"Total (k,S,p) triples: {len(rows)}")
    unhit = [r for r in rows if r["zero_hit_Sigma_mod_p"] == "False"]
    hit = [r for r in rows if r["zero_hit_Sigma_mod_p"] == "True"]
    print(f"HIT: {len(hit)}, UNHIT: {len(unhit)}")

    # Check N_orb vs p on ALL unhit triples
    unhit_p_le_norb = []
    unhit_p_gt_norb = []
    for r in unhit:
        k, S, p = int(r["k"]), int(r["S"]), int(r["p"])
        norb = cyclic_orbits_count(k, S)
        entry = (k, S, p, int(r["N_vectors"]), norb, norb / p)
        if p <= norb:
            unhit_p_le_norb.append(entry)
        else:
            unhit_p_gt_norb.append(entry)
    print(f"UNHIT with p <= N_orb(k,S): {len(unhit_p_le_norb)}")
    for e in unhit_p_le_norb:
        print(f"   k={e[0]:2d}, S={e[1]:2d}, S-k={e[1]-e[0]:2d}, p={e[2]:6d}, N={e[3]:8d}, N_orb={e[4]:6d}, N_orb/p={e[5]:.3f}")
    print(f"UNHIT with p >  N_orb(k,S): {len(unhit_p_gt_norb)}")

    # Check how many HIT triples have p > N_orb(k,S) vs p <= N_orb(k,S)
    hit_p_le_norb = sum(1 for r in hit if int(r["p"]) <= cyclic_orbits_count(int(r["k"]), int(r["S"])))
    hit_p_gt_norb = len(hit) - hit_p_le_norb
    print(f"HIT   with p <= N_orb(k,S): {hit_p_le_norb}")
    print(f"HIT   with p >  N_orb(k,S): {hit_p_gt_norb}")

    # Expected number of unhit triples under Poisson model exp(-N_orb / p)
    exp_unhit_all = sum(math.exp(-cyclic_orbits_count(int(r["k"]), int(r["S"])) / int(r["p"])) for r in rows)
    exp_unhit_k6 = sum(
        math.exp(-cyclic_orbits_count(int(r["k"]), int(r["S"])) / int(r["p"]))
        for r in rows
        if int(r["k"]) >= 6
    )
    obs_unhit_k6 = sum(1 for r in unhit if int(r["k"]) >= 6)
    print(f"Poisson model (indep orbits): expected UNHIT(all k) = {exp_unhit_all:.2f} vs observed = {len(unhit)}")
    print(f"Poisson model (indep orbits): expected UNHIT(k>=6)  = {exp_unhit_k6:.2f} vs observed = {obs_unhit_k6}")

    # Check max N_orb / p among unhit for k >= 6
    if obs_unhit_k6:
        max_ratio_entry = max(
            ((cyclic_orbits_count(int(r["k"]), int(r["S"])) / int(r["p"]), int(r["k"]), int(r["S"]), int(r["p"]))
             for r in unhit if int(r["k"]) >= 6),
            key=lambda x: x[0],
        )
        print(f"Max N_orb/p among UNHIT (k>=6): {max_ratio_entry[0]:.4f} at (k={max_ratio_entry[1]}, S={max_ratio_entry[2]}, p={max_ratio_entry[3]})")

    # For d=1, check all (k,S) with k>=6 where ALL primes are hit vs some prime unhit
    by_ks: dict[tuple[int, int], list[dict]] = {}
    for r in rows:
        by_ks.setdefault((int(r["k"]), int(r["S"])), []).append(r)
    ks_k6 = [(ks, rs) for ks, rs in sorted(by_ks.items()) if ks[0] >= 6]
    ks_all_hit = [ks for ks, rs in ks_k6 if all(r["zero_hit_Sigma_mod_p"] == "True" for r in rs)]
    ks_some_unhit = [ks for ks, rs in ks_k6 if any(r["zero_hit_Sigma_mod_p"] == "False" for r in rs)]
    print(f"(k,S) pairs with k>=6: total={len(ks_k6)}, all-primes-hit={len(ks_all_hit)}, some-prime-unhit={len(ks_some_unhit)}")


def resolve_large_unsampled() -> None:
    print("\n==================== Resolving NOT_HIT_IN_SAMPLE ====================")
    rng = random.Random(99999)
    # 1. (k=49, S=78, p=629569)
    # 2. (k=20, S=36, p=321193)
    # 3. (k=13, S=21, p=502829) -> already proven UNHIT by exact MITM in d=1 scan!
    for k, S, p in [(20, 36, 321193), (49, 78, 629569)]:
        # Try larger random sample (e.g. 5*p = ~1.5M-3M? No, bitmask DP for p=321193 takes ~0.1s!)
        # Wait: let's try 100k random first or direct bitmask DP!
        # For k=20, S=36, p=321193: 36*20 = 720 shifts of 40KB = 28MB -> ~0.05s!
        # Wait: snapshots for k=49, S=78, p=629569 would be 78*49*78KB = 300MB. Let's try random 200k first!
        w = solve_random_witness(k, S, p, 300_000, rng)
        if w is not None:
            print(f"  (k={k}, S={S}, p={p}): HIT via random witness! Verified={verify_witness(w, k, S, p)}")
        else:
            hit, w, nres = solve_dp_bitmask(k, S, p)
            print(f"  (k={k}, S={S}, p={p}): EXACT DP -> hit={hit}, num_residues_hit={nres}/{p}")


def check_controls_summary() -> None:
    print("\n==================== Control Set Summary (d in {1, -1, 5}) ====================")
    controls = load_controls()
    for c in controls:
        if c["d"] in (1, -1, 5):
            k, S, d, n0 = c["k"], c["S"], c["d"], c["n0"]
            val = D(k, S)
            facs, _ = factor_int(abs(val))
            sig = cycle_sum(c["A"])
            p_info = [(p, vp, sig % p, abs(d) % p == 0) for p, vp in sorted(facs.items())]
            print(f"  d={d:+d}, n0={n0:3d}, (k={k:2d}, S={S:2d}), D={val}, primes(p,vp,Sig%p,p|d)={p_info}")


def check_Sk2_and_other_small_Sk() -> None:
    print("\n==================== Checking S = k + 2 (k odd) and small S - k ====================")
    # Verify our theorem: for odd k in 1..19, S = k + 2: 5 | D(k, k+2) and Sigma(A) != 0 (mod 5) for all A
    for k in range(1, 20, 2):
        S = k + 2
        val = D(k, S)
        assert val % 5 == 0
        hit, _, nres = solve_dp_bitmask(k, S, 5)
        expected_nres = 1 if k == 1 else 4
        assert not hit and nres == expected_nres, f"Unexpected at k={k}, S={S}: hit={hit}, nres={nres}"
    print("  Verified exact DP for all odd k in 1..19, S = k+2, p = 5: 5 | D and EXACTLY 4/5 nonzero residues hit (0 NEVER hit)!")

    # What about S = k + 1? For S = k + 1, A omits 1 element from {1..k}, so m = 1 (1-cycles / circuits!)
    # Check small primes for S = k + 1, k <= 25
    print("  Checking S = k + 1 (1-cycles, k <= 25) for small primes p | D:")
    for k in range(2, 26):
        S = k + 1
        val = abs(D(k, S))
        facs, _ = factor_int(val)
        for p in sorted(facs):
            if p <= 50:
                hit, _, nres = solve_dp_bitmask(k, S, p)
                if not hit:
                    print(f"    S=k+1 UNHIT: k={k}, S={S}, p={p}, N={k}, N_orb={cyclic_orbits_count(k, S)}, nres={nres}/{p}")


if __name__ == "__main__":
    for d, tag in ((1, "d1"), (-1, "dm1"), (5, "d5")):
        analyze_csv(tag, d)
    resolve_large_unsampled()
    check_controls_summary()
    check_Sk2_and_other_small_Sk()
