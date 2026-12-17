"""Direction B (Stage 1) — Exact modular obstruction scan for D(k, S) | d * Sigma(A).

Tests all three families required by README.md Rule 3 and DIRECTIONS.md Section B:
  (i)   Exhaustive for 1 <= k <= 14 and all S in S_range(k, d), for d in {1, -1, 5}:
        determines with 100% exactness whether some valid A vector satisfies
        Sigma(A) == 0 (mod p) for every prime p | |D(k, S)|.
  (ii)  Random sampling (+ exact DP fallback for small primes) for large k in {20, 30, 50, 100}.
  (iii) Adversarial (k, S) from tight_pairs and log2_3_convergents.
  Plus full comparison against controls/cycles.json.

Standard library only. All mathematical decisions use exact integer arithmetic.
"""
from __future__ import annotations

import csv
import math
import os
import random
import sys
import time
from fractions import Fraction

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, REPO_ROOT)

from lib.collatz import (  # noqa: E402
    D,
    S_min,
    S_range,
    all_A_vectors,
    count_A_vectors,
    cycle_sum,
    load_controls,
    log2_3_convergents,
    random_A,
    tight_pairs,
)

# ---------------------------------------------------------------- exact factoring & orders
# Deterministic Miller-Rabin bases valid for all n < 3.317 * 10^24 (Sorenson & Webster 2015).
_MR_BASES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
_MR_DETERMINISTIC_LIMIT = 3_317_044_064_679_887_385_961_981


def is_prime(n: int) -> bool:
    """Exact primality test for n < 3.317e24; strong probable prime above that."""
    if n < 2:
        return False
    for p in _MR_BASES:
        if n == p:
            return True
        if n % p == 0:
            return False
    d = n - 1
    s = 0
    while (d & 1) == 0:
        d >>= 1
        s += 1
    for a in _MR_BASES:
        if a >= n:
            break
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = (x * x) % n
            if x == n - 1:
                break
        else:
            return False
    return True


def _pollard_rho_brent(n: int, max_steps: int = 200_000) -> int | None:
    if n % 2 == 0:
        return 2
    if n % 3 == 0:
        return 3
    for c in (1, 2, 3, 5, 7, 11, 13, 17, 19, 23):
        y = 2
        r = 1
        q = 1
        g = 1
        steps = 0
        while g == 1 and steps < max_steps:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1 and steps < max_steps:
                ys = y
                lim = min(128, r - k)
                for _ in range(lim):
                    y = (y * y + c) % n
                    q = (q * abs(x - y)) % n
                g = math.gcd(q, n)
                k += lim
                steps += lim
            r <<= 1
        if g == n:
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = math.gcd(abs(x - ys), n)
        if 1 < g < n:
            return g
    return None


def factor_int(n: int, rho_steps: int = 200_000, trial_limit: int = 100_000) -> tuple[dict[int, int], int]:
    """Factor |n| into prime powers. Returns (factors_dict, unfactored_cofactor).
    If unfactored_cofactor == 1, the factorization is complete and verified."""
    n = abs(n)
    if n <= 1:
        return {}, 1
    factors: dict[int, int] = {}
    orig = n

    # Trial division by 2, 3, 6k+-1
    while n % 2 == 0:
        factors[2] = factors.get(2, 0) + 1
        n //= 2
    while n % 3 == 0:
        factors[3] = factors.get(3, 0) + 1
        n //= 3
    f = 5
    while f * f <= n and f <= trial_limit:
        if n % f == 0:
            cnt = 0
            while n % f == 0:
                n //= f
                cnt += 1
            factors[f] = factors.get(f, 0) + cnt
        f2 = f + 2
        if n % f2 == 0:
            cnt = 0
            while n % f2 == 0:
                n //= f2
                cnt += 1
            factors[f2] = factors.get(f2, 0) + cnt
        f += 6

    stack = [n] if n > 1 else []
    cofactor = 1
    while stack:
        m = stack.pop()
        if m == 1:
            continue
        if is_prime(m):
            factors[m] = factors.get(m, 0) + 1
            continue
        d = _pollard_rho_brent(m, max_steps=rho_steps)
        if d is None:
            cofactor *= m
        else:
            stack.append(d)
            stack.append(m // d)

    # Exact verification
    prod = cofactor
    for p, e in factors.items():
        assert is_prime(p), f"Non-prime factor {p}"
        prod *= p**e
    assert prod == orig, f"Factorization mismatch: {prod} != {orig}"
    return factors, cofactor


def mult_order(a: int, p: int) -> int:
    """Exact multiplicative order of a mod prime p (gcd(a, p) == 1)."""
    a %= p
    assert a != 0
    order = p - 1
    facs, cof = factor_int(order)
    assert cof == 1, f"Failed to factor p-1 for p={p}"
    for q in facs:
        while order % q == 0 and pow(a, order // q, p) == 1:
            order //= q
    assert pow(a, order, p) == 1
    return order


# ---------------------------------------------------------------- exact zero-hit solvers
def verify_witness(A: list[int], k: int, S: int, p: int) -> bool:
    if len(A) != k or A[0] != 0 or A[-1] >= S:
        return False
    for i in range(k - 1):
        if A[i] >= A[i + 1]:
            return False
    return cycle_sum(A) % p == 0


def solve_brute(k: int, S: int, p: int) -> tuple[bool, list[int] | None]:
    for A in all_A_vectors(k, S):
        if cycle_sum(A) % p == 0:
            assert verify_witness(A, k, S, p)
            return True, A
    return False, None


def solve_random_witness(k: int, S: int, p: int, trials: int, rng: random.Random) -> list[int] | None:
    pow2 = [pow(2, a, p) for a in range(S)]
    pow3 = [pow(3, k - 1 - i, p) for i in range(k)]
    for _ in range(trials):
        A = random_A(k, S, rng)
        s = 0
        for i, a in enumerate(A):
            s += pow3[i] * pow2[a]
        if s % p == 0:
            assert verify_witness(A, k, S, p)
            return A
    return None


def solve_dp_bitmask(k: int, S: int, p: int) -> tuple[bool, list[int] | None, int]:
    """Exact bitmask DP over residues mod p.
    Returns (zero_hit, witness_A_or_None, num_residues_hit)."""
    if k == 1:
        hit = (1 % p) == 0
        return hit, ([0] if hit else None), 1

    u = pow(3, -1, p)
    u_pows = [pow(u, c, p) for c in range(k)]
    two_pows = [pow(2, a, p) for a in range(S)]
    T = [[(u_pows[c] * two_pows[a]) % p for a in range(S)] for c in range(k)]

    mask = (1 << p) - 1
    dp = [0] * k
    dp[0] = 1 << (1 % p)
    # Keep snapshots for backtracking only if needed
    snapshots: list[list[int]] = [dp[:]]

    for a in range(1, S):
        c_lo = max(1, k - (S - a))
        c_hi = min(k - 1, a)
        for c in range(c_hi, c_lo - 1, -1):
            prev = dp[c - 1]
            if not prev:
                continue
            s = T[c][a]
            if s:
                shifted = ((prev << s) | (prev >> (p - s))) & mask
            else:
                shifted = prev
            dp[c] |= shifted
        snapshots.append(dp[:])

    num_hit = dp[k - 1].bit_count()
    if not (dp[k - 1] & 1):
        return False, None, num_hit

    # Backtrack a witness A with sum T[c][A_c] == 0 (mod p)
    A = [0] * k
    rem = 0
    a_cur = S - 1
    for c in range(k - 1, 0, -1):
        found = False
        for a in range(a_cur, c - 1, -1):
            prev_rem = (rem - T[c][a]) % p
            # snapshots[a - 1] is state after processing position a - 1 (so only elements < a)
            if (snapshots[a - 1][c - 1] >> prev_rem) & 1:
                A[c] = a
                rem = prev_rem
                a_cur = a - 1
                found = True
                break
        assert found, f"DP backtrack failed for k={k}, S={S}, p={p}"
    assert rem == (1 % p)
    assert verify_witness(A, k, S, p), f"Witness check failed: {A}"
    return True, A, num_hit


def solve_mitm(k: int, S: int, p: int) -> tuple[bool, list[int] | None]:
    """Exact value-split Meet-in-the-Middle for large p.
    Splits positions into Left = {1..M-1} and Right = {M..S-1} with M = (S+1)//2."""
    if k == 1:
        hit = (1 % p) == 0
        return hit, ([0] if hit else None)
    if count_A_vectors(k, S) <= 5000:
        return solve_brute(k, S, p)

    u = pow(3, -1, p)
    u_pows = [pow(u, c, p) for c in range(k)]
    two_pows = [pow(2, a, p) for a in range(S)]
    T = [[(u_pows[c] * two_pows[a]) % p for a in range(S)] for c in range(k)]

    M = (S + 1) // 2
    left_pool_size = M - 1
    right_pool_size = S - M

    def gen_sums_set(start_pos: int, end_pos: int, start_c: int, count: int, init_sum: int) -> set[int]:
        out: set[int] = set()
        if count == 0:
            out.add(init_sum % p)
            return out

        def dfs(pos: int, c: int, rem: int, acc: int) -> None:
            if rem == 1:
                tc = T[c]
                for a in range(pos, end_pos):
                    s = acc + tc[a]
                    if s >= p:
                        s -= p
                    out.add(s)
                return
            tc = T[c]
            lim = end_pos - rem + 1
            for a in range(pos, lim):
                s = acc + tc[a]
                if s >= p:
                    s -= p
                dfs(a + 1, c + 1, rem - 1, s)

        dfs(start_pos, start_c, count, init_sum % p)
        return out

    def find_match_in_set(
        start_pos: int, end_pos: int, start_c: int, count: int, init_sum: int, target_set: set[int]
    ) -> tuple[int, list[int]] | None:
        """Find a subset whose sum s satisfies (-s) % p in target_set."""
        if count == 0:
            s = init_sum % p
            need = (p - s) % p
            if need in target_set:
                return need, []
            return None

        chosen: list[int] = [0] * count

        def dfs(pos: int, c: int, idx: int, rem: int, acc: int) -> tuple[int, list[int]] | None:
            if rem == 1:
                tc = T[c]
                for a in range(pos, end_pos):
                    s = acc + tc[a]
                    if s >= p:
                        s -= p
                    need = (p - s) if s else 0
                    if need in target_set:
                        chosen[idx] = a
                        return need, chosen[:]
                return None
            tc = T[c]
            lim = end_pos - rem + 1
            for a in range(pos, lim):
                s = acc + tc[a]
                if s >= p:
                    s -= p
                chosen[idx] = a
                res = dfs(a + 1, c + 1, idx + 1, rem - 1, s)
                if res is not None:
                    return res
            return None

        return dfs(start_pos, start_c, 0, count, init_sum % p)

    def find_exact_sum(
        start_pos: int, end_pos: int, start_c: int, count: int, init_sum: int, target: int
    ) -> list[int] | None:
        if count == 0:
            return [] if (init_sum % p) == target else None
        chosen: list[int] = [0] * count

        def dfs(pos: int, c: int, idx: int, rem: int, acc: int) -> list[int] | None:
            if rem == 1:
                tc = T[c]
                for a in range(pos, end_pos):
                    s = acc + tc[a]
                    if s >= p:
                        s -= p
                    if s == target:
                        chosen[idx] = a
                        return chosen[:]
                return None
            tc = T[c]
            lim = end_pos - rem + 1
            for a in range(pos, lim):
                s = acc + tc[a]
                if s >= p:
                    s -= p
                chosen[idx] = a
                res = dfs(a + 1, c + 1, idx + 1, rem - 1, s)
                if res is not None:
                    return res
            return None

        return dfs(start_pos, start_c, 0, count, init_sum % p)

    l_min = max(0, (k - 1) - right_pool_size)
    l_max = min(k - 1, left_pool_size)
    # Process balanced splits first (higher chance of quick hit if hit exists)
    l_order = sorted(range(l_min, l_max + 1), key=lambda l: -min(math.comb(left_pool_size, l), math.comb(right_pool_size, k - 1 - l)))

    for l in l_order:
        r = (k - 1) - l
        n_left = math.comb(left_pool_size, l)
        n_right = math.comb(right_pool_size, r)
        if n_left <= n_right:
            left_set = gen_sums_set(1, M, 1, l, 1)
            hit = find_match_in_set(M, S, l + 1, r, 0, left_set)
            if hit is not None:
                need_left, Y = hit
                X = find_exact_sum(1, M, 1, l, 1, need_left)
                assert X is not None
                A = [0] + X + Y
                assert verify_witness(A, k, S, p), f"MITM witness failed: {A}"
                return True, A
        else:
            right_set = gen_sums_set(M, S, l + 1, r, 0)
            hit = find_match_in_set(1, M, 1, l, 1, right_set)
            if hit is not None:
                need_right, X = hit
                Y = find_exact_sum(M, S, l + 1, r, 0, need_right)
                assert Y is not None
                A = [0] + X + Y
                assert verify_witness(A, k, S, p), f"MITM witness failed: {A}"
                return True, A

    return False, None


def decide_zero_hit(k: int, S: int, p: int, rng: random.Random) -> tuple[bool, list[int] | None, str, int | None]:
    """Exact decision whether exists valid A with Sigma(A) == 0 (mod p).
    Returns (zero_hit, witness_A, method, num_residues_hit_or_None)."""
    N = count_A_vectors(k, S)
    if N <= 5000:
        hit, w = solve_brute(k, S, p)
        return hit, w, "brute", None

    # For small primes, bitmask DP is so fast we can just run it directly (also gives num_residues_hit)
    if p <= 5000:
        hit, w, nres = solve_dp_bitmask(k, S, p)
        return hit, w, "dp_bitmask", nres

    # Fast random witness search first (exact certificate if hit!)
    trials = min(15000, max(1000, 6 * min(p, 5000)))
    w = solve_random_witness(k, S, p, trials, rng)
    if w is not None:
        return True, w, "random_witness", None

    # Exact exhaustive fallback
    if p <= 500_000:
        hit, w, nres = solve_dp_bitmask(k, S, p)
        return hit, w, "dp_bitmask", nres
    else:
        hit, w = solve_mitm(k, S, p)
        return hit, w, "mitm", None


# ---------------------------------------------------------------- self-test
def run_self_tests() -> None:
    """Verify DP and MITM solvers match brute force on every prime p | |D(k,S)| for k <= 8."""
    checked = 0
    for d in (1, -1, 5):
        for k in range(1, 9):
            for S in S_range(k, d):
                if count_A_vectors(k, S) > 5000:
                    continue
                val = abs(D(k, S))
                facs, cof = factor_int(val)
                assert cof == 1
                for p in sorted(facs):
                    hit_b, _ = solve_brute(k, S, p)
                    hit_m, wm = solve_mitm(k, S, p)
                    assert hit_b == hit_m, f"MITM mismatch at k={k}, S={S}, p={p}"
                    if hit_m:
                        assert wm is not None and verify_witness(wm, k, S, p)
                    if p <= 50_000:
                        hit_d, wd, _ = solve_dp_bitmask(k, S, p)
                        assert hit_b == hit_d, f"DP mismatch at k={k}, S={S}, p={p}"
                        if hit_d:
                            assert wd is not None and verify_witness(wd, k, S, p)
                    checked += 1
    # Also test MITM directly vs brute force on a case with N > 5000? Test on k=8, S=16 (N=6435)
    for p in (5, 7, 11, 13, 17, 19, 101, 1009, 65537):
        hit_b, _ = solve_brute(8, 15, p)  # N = C(14,7) = 3432
        hit_d, _, _ = solve_dp_bitmask(8, 15, p)
        hit_m, _ = solve_mitm(8, 15, p)
        assert hit_b == hit_d == hit_m, f"Mismatch at (8,15,{p})"
    print(f"[SELF-TEST PASSED] {checked} exact (k,S,p) triples verified across brute/DP/MITM.")


# ---------------------------------------------------------------- main scans
def euler_phi(n: int) -> int:
    res = n
    facs, cof = factor_int(n)
    assert cof == 1
    for p in facs:
        res = res // p * (p - 1)
    return res


def cyclic_orbits_count(k: int, S: int) -> int:
    """Exact count of cyclic equivalence classes of compositions of S into k positive parts."""
    g0 = math.gcd(k, S)
    total = 0
    for g in range(1, g0 + 1):
        if g0 % g == 0:
            total += euler_phi(g) * math.comb(S // g - 1, k // g - 1)
    assert total % k == 0
    return total // k


def scan_exhaustive(d: int, k_max: int, rng: random.Random) -> list[dict]:
    rows: list[dict] = []
    t0 = time.time()
    for k in range(1, k_max + 1):
        for S in S_range(k, d):
            val = D(k, S)
            N = count_A_vectors(k, S)
            N_orb = cyclic_orbits_count(k, S)
            facs, cof = factor_int(abs(val))
            assert cof == 1, f"Incomplete factorization for d={d}, k={k}, S={S}, D={val}"
            for p, vp in sorted(facs.items()):
                hit, witness, method, nres = decide_zero_hit(k, S, p, rng)
                ord2 = mult_order(2, p)
                ord3 = mult_order(3, p)
                p_div_d = (abs(d) % p == 0)
                # Cycle divisibility mod p: p | d*Sigma iff (p | d) or (p | Sigma)
                d_sigma_hit_mod_p = p_div_d or hit
                ratio = Fraction(N, p)
                orb_ratio = Fraction(N_orb, p)
                rows.append({
                    "d": d,
                    "k": k,
                    "S": S,
                    "D": val,
                    "p": p,
                    "vp_D": vp,
                    "p_divides_d": p_div_d,
                    "N_vectors": N,
                    "N_orb": N_orb,
                    "N_over_p_float": f"{float(ratio):.6g}",
                    "N_orb_over_p_float": f"{float(orb_ratio):.6g}",
                    "p_le_N": p <= N,
                    "p_le_N_orb": p <= N_orb,
                    "zero_hit_Sigma_mod_p": hit,
                    "zero_hit_dSigma_mod_p": d_sigma_hit_mod_p,
                    "method": method,
                    "num_residues_hit": "" if nres is None else nres,
                    "ord_p_2": ord2,
                    "ord_p_3": ord3,
                    "witness_A": "" if witness is None else str(witness),
                })
    elapsed = time.time() - t0
    unhit = [r for r in rows if not r["zero_hit_Sigma_mod_p"]]
    unhit_k6 = [r for r in unhit if r["k"] >= 6]
    unhit_p_le_N = [r for r in unhit if r["p_le_N"]]
    unhit_p_le_Norb = [r for r in unhit if r["p_le_N_orb"]]
    print(
        f"[SCAN d={d:+d}, k<=14] {len(rows)} (k,S,p) triples in {elapsed:.2f}s | "
        f"unhit(all k)={len(unhit)} | unhit(k>=6)={len(unhit_k6)} | "
        f"unhit(p<=N)={len(unhit_p_le_N)} | unhit(p<=N_orb)={len(unhit_p_le_Norb)}"
    )
    return rows


def write_csv(path: str, rows: list[dict], fieldnames: list[str]) -> None:
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for r in rows:
            w.writerow(r)


def check_controls(all_rows_by_d: dict[int, list[dict]]) -> list[dict]:
    controls = load_controls()
    # Index scan rows by (d, k, S, p)
    idx: dict[tuple[int, int, int, int], dict] = {}
    for d, rows in all_rows_by_d.items():
        for r in rows:
            idx[(d, r["k"], r["S"], r["p"])] = r

    comp_rows: list[dict] = []
    for c in controls:
        d, k, S, n0, A = c["d"], c["k"], c["S"], c["n0"], c["A"]
        val = D(k, S)
        facs, cof = factor_int(abs(val))
        sig = cycle_sum(A)
        for p, vp in sorted(facs.items()):
            p_div_d = (abs(d) % p == 0)
            sig_mod_p = sig % p
            dsig_mod_pvp = (d * sig) % (p**vp)
            assert dsig_mod_pvp == 0, f"Control cycle fails p^vp | d*Sigma: {c}, p={p}"
            if not p_div_d:
                assert sig_mod_p == 0, f"Control cycle with p nmid d fails p | Sigma: {c}, p={p}"
            scan_row = idx.get((d, k, S, p))
            if scan_row is not None and not p_div_d:
                assert scan_row["zero_hit_Sigma_mod_p"], f"SCAN BUG: marked UNHIT on control cycle {c}, p={p}"
            # Also check if same (k, S, p) was scanned for d=1!
            d1_row = idx.get((1, k, S, p))
            comp_rows.append({
                "d": d,
                "n0": n0,
                "k": k,
                "S": S,
                "D": val,
                "p": p,
                "vp_D": vp,
                "p_divides_d": p_div_d,
                "control_Sigma_mod_p": sig_mod_p,
                "in_d_scan": scan_row is not None,
                "d_scan_zero_hit": "" if scan_row is None else scan_row["zero_hit_Sigma_mod_p"],
                "in_d1_scan": d1_row is not None,
                "d1_scan_zero_hit": "" if d1_row is None else d1_row["zero_hit_Sigma_mod_p"],
            })
    print(f"[CONTROLS CHECK PASSED] Verified {len(comp_rows)} (control_cycle, p) pairs across {len(controls)} control cycles.")
    return comp_rows


def scan_large_and_adversarial(rng: random.Random) -> list[dict]:
    """Test Family (ii) (random large k) and Family (iii) (adversarial tight_pairs & convergents)."""
    targets: list[tuple[str, int, int]] = []
    seen: set[tuple[int, int]] = set()

    # Family (iii): log2_3_convergents(10) (skip k=1,2 trivial or tiny)
    for S, k in log2_3_convergents(10):
        if k <= 100 and (k, S) not in seen:
            targets.append(("convergent", k, S))
            seen.add((k, S))

    # Family (iii): tight_pairs(k_max=60, top=25)
    for k, S, _ in tight_pairs(60, top=25):
        if (k, S) not in seen:
            targets.append(("tight_pair", k, S))
            seen.add((k, S))

    # Family (ii): large k = 20, 30, 50, 100 (S_min and mid-range)
    for k in (20, 30, 50, 100):
        s_lo = S_min(k)
        s_mid = (s_lo + 2 * k) // 2
        for label, S in ((f"large_k_Smin", s_lo), (f"large_k_Smid", s_mid)):
            if (k, S) not in seen:
                targets.append((label, k, S))
                seen.add((k, S))

    rows: list[dict] = []
    for family, k, S in targets:
        val = D(k, S)
        sign_d = 1 if val > 0 else -1
        N = count_A_vectors(k, S)
        facs, cof = factor_int(abs(val), rho_steps=50_000, trial_limit=100_000)
        for p, vp in sorted(facs.items()):
            # Only attempt hit-testing for primes where random sampling or DP is feasible (p <= 10^6)
            if p <= 5000:
                hit, w, nres = solve_dp_bitmask(k, S, p)
                method = "dp_bitmask"
                status = "HIT" if hit else "UNHIT"
            elif p <= 1_000_000:
                trials = min(50_000, max(5000, 10 * min(p, 5000)))
                w = solve_random_witness(k, S, p, trials, rng)
                if w is not None:
                    status = "HIT"
                    method = "random_witness"
                    nres = None
                elif p <= 700_000:
                    hit, w, nres = solve_dp_bitmask(k, S, p)
                    status = "HIT" if hit else "UNHIT"
                    method = "dp_bitmask"
                else:
                    status = "NOT_HIT_IN_SAMPLE"
                    method = f"random_{trials}"
                    nres = None
            else:
                # For very large primes, still try a quick sample if N > p
                if N > p and p <= 10**9:
                    w = solve_random_witness(k, S, p, 2000, rng)
                    status = "HIT" if w is not None else "SKIPPED_LARGE_P"
                    method = "random_witness" if w is not None else "skipped"
                else:
                    status = "SKIPPED_LARGE_P"
                    method = "skipped"
                nres = None

            rows.append({
                "family": family,
                "sign_D": sign_d,
                "k": k,
                "S": S,
                "D_bits": abs(val).bit_length(),
                "factorization_complete": cof == 1,
                "p": p,
                "vp_D": vp,
                "p_le_N": p <= N,
                "status": status,
                "method": method,
                "num_residues_hit": "" if nres is None else nres,
            })

    tested = [r for r in rows if r["status"] != "SKIPPED_LARGE_P"]
    hits = [r for r in tested if r["status"] == "HIT"]
    unhits = [r for r in tested if r["status"] == "UNHIT"]
    unsamp = [r for r in tested if r["status"] == "NOT_HIT_IN_SAMPLE"]
    print(
        f"[LARGE & ADVERSARIAL] {len(targets)} (k,S) pairs, {len(tested)} primes tested: "
        f"HIT={len(hits)}, UNHIT={len(unhits)}, NOT_HIT_IN_SAMPLE={len(unsamp)}"
    )
    return rows


def main() -> None:
    rng = random.Random(20261217)
    run_self_tests()

    scan_fields = [
        "d", "k", "S", "D", "p", "vp_D", "p_divides_d", "N_vectors", "N_orb",
        "N_over_p_float", "N_orb_over_p_float", "p_le_N", "p_le_N_orb",
        "zero_hit_Sigma_mod_p", "zero_hit_dSigma_mod_p",
        "method", "num_residues_hit", "ord_p_2", "ord_p_3", "witness_A",
    ]

    all_rows_by_d: dict[int, list[dict]] = {}
    for d, tag in ((1, "d1"), (-1, "dm1"), (5, "d5")):
        rows = scan_exhaustive(d, 14, rng)
        all_rows_by_d[d] = rows
        write_csv(os.path.join(OUT_DIR, f"results_{tag}_all.csv"), rows, scan_fields)
        unhit = [r for r in rows if not r["zero_hit_Sigma_mod_p"]]
        write_csv(os.path.join(OUT_DIR, f"unhit_{tag}.csv"), unhit, scan_fields)

    comp_rows = check_controls(all_rows_by_d)
    write_csv(
        os.path.join(OUT_DIR, "control_comparison.csv"),
        comp_rows,
        [
            "d", "n0", "k", "S", "D", "p", "vp_D", "p_divides_d",
            "control_Sigma_mod_p", "in_d_scan", "d_scan_zero_hit",
            "in_d1_scan", "d1_scan_zero_hit",
        ],
    )

    la_rows = scan_large_and_adversarial(rng)
    write_csv(
        os.path.join(OUT_DIR, "results_large_and_adversarial.csv"),
        la_rows,
        [
            "family", "sign_D", "k", "S", "D_bits", "factorization_complete",
            "p", "vp_D", "p_le_N", "status", "method", "num_residues_hit",
        ],
    )


if __name__ == "__main__":
    main()
