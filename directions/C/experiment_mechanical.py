"""Stage-1 computational verification and falsification tests for Direction C:
Mechanical (balanced / Sturmian) parity vectors M(k, S).

All decisions and comparisons use exact integer / Fraction arithmetic only.
Pre-registered falsification criteria are in directions/C/falsification.md.

Run from repo root:
    python directions/C/experiment_mechanical.py
"""
from __future__ import annotations

import csv
import json
import os
import random
import sys
import time
from decimal import Decimal, getcontext
from fractions import Fraction
from math import gcd

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, REPO_ROOT)

from lib.collatz import (  # noqa: E402
    D,
    S_min,
    S_range,
    all_A_vectors,
    count_A_vectors,
    cycle_sum,
    exponents_from_A,
    is_cycle_vector,
    load_controls,
    log2_3,
    log2_3_convergents,
    m_blocks,
    n0_from_A,
    random_A,
    run_against_controls,
    tight_pairs,
)

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
os.makedirs(OUT_DIR, exist_ok=True)


# ------------------------------------------------------------------ exact helpers
def mechanical_A(k: int, S: int, t: int = 0) -> list[int]:
    """A^{(t)}_i = floor((i*S + t) / k) for 0 <= i < k."""
    return [(i * S + t) // k for i in range(k)]


def is_mechanical_A(A: list[int], S: int) -> bool:
    """Return True iff A belongs to M(k, S)."""
    k = len(A)
    exps = exponents_from_A(A, S)
    for t in range(k):
        if [(i * S + t) // k for i in range(k)] == A:
            return True
    return False


def is_mechanical_exps(exps: list[int]) -> bool:
    """Return True iff exponent sequence belongs to M(k, S)."""
    k = len(exps)
    S = sum(exps)
    for t in range(k):
        me = [((i + 1) * S + t) // k - (i * S + t) // k for i in range(k)]
        if me == exps:
            return True
    return False


def sigma_mechanical_0(k: int, S: int) -> int:
    """Exact Sigma(A^{(0)}) for A_i = floor(i*S/k) via binary splitting."""
    def rec(l: int, r: int) -> tuple[int, int, int]:
        if r - l <= 32:
            a0 = (l * S) // k
            s = 0
            for i in range(l, r):
                s = 3 * s + (1 << (((i * S) // k) - a0))
            return s, a0, 3 ** (r - l)
        m = (l + r) // 2
        s1, a1, p1 = rec(l, m)
        s2, a2, p2 = rec(m, r)
        return s1 * p2 + (s2 << (a2 - a1)), a1, p1 * p2

    val, a0, _ = rec(0, k)
    return val << a0


def dist_to_odd_num_den(num: int, den: int) -> tuple[int, int]:
    """Exact distance from num/den (den != 0) to the nearest odd integer, returned as (r_num, r_den)
    with r_den > 0, r_num >= 0 (unreduced for speed when den is huge)."""
    if den < 0:
        num, den = -num, -den
    m_floor, rem = divmod(num, den)
    if m_floor & 1:
        return rem, den
    return den - rem, den


def ratio_to_decimal_str(num: int, den: int, sig_digits: int = 12) -> str:
    """Format exact nonnegative rational num/den as scientific Decimal string (display only)."""
    if num == 0:
        return "0"
    getcontext().prec = sig_digits + 30
    nb = num.bit_length()
    db = den.bit_length()
    sn = max(0, nb - 200)
    sd = max(0, db - 200)
    val = (Decimal(num >> sn) / Decimal(den >> sd)) * (Decimal(2) ** (sn - sd))
    return f"{val:.{sig_digits}e}"


def frac_lt(a: tuple[int, int], b: tuple[int, int]) -> bool:
    """Exact comparison a[0]/a[1] < b[0]/b[1] for positive denominators."""
    return a[0] * b[1] < b[0] * a[1]


# ------------------------------------------------------------------ self-checks
def verify_core_identities() -> dict:
    """Verify binary splitting matches lib.collatz.cycle_sum and check the exact step identity
    Sigma(A^{(t+1)}) - Sigma(A^{(t)}) = 3^{k-1-i_t} * 2^{A^{(t)}_{i_t}}."""
    bs_checked = 0
    for k in range(1, 41):
        for S in S_range(k, 1):
            A0 = mechanical_A(k, S, 0)
            assert sigma_mechanical_0(k, S) == cycle_sum(A0), (k, S)
            bs_checked += 1

    step_checked = 0
    for k in range(2, 31):
        for S in range(k, 2 * k + 1):
            if gcd(k, S) != 1:
                continue
            sigs = [cycle_sum(mechanical_A(k, S, t)) for t in range(k)]
            for t in range(k - 1):
                A_t = mechanical_A(k, S, t)
                # Find unique i_* with i_* * S + t == k - 1 (mod k)
                matches = [i for i in range(k) if (i * S + t) % k == k - 1]
                assert len(matches) == 1 and matches[0] >= 1, (k, S, t, matches)
                i_star = matches[0]
                diff = sigs[t + 1] - sigs[t]
                expected_diff = (3 ** (k - 1 - i_star)) << A_t[i_star]
                assert diff == expected_diff, (k, S, t, diff, expected_diff)
                step_checked += 1

    return {"bs_checked": bs_checked, "step_identity_checked": step_checked}


# ------------------------------------------------------------------ F1: Controls
def run_F1() -> dict:
    controls = load_controls()
    with open(os.path.join(REPO_ROOT, "controls", "cycles.json")) as f:
        trivial_repeats = json.load(f)["trivial_repeats"]

    mech_controls = []
    for c in controls:
        in_m = is_mechanical_exps(c["exps"])
        if in_m:
            g = gcd(c["k"], c["S"])
            d_val = D(c["k"], c["S"])
            mech_controls.append({
                "d": c["d"],
                "n0": c["n0"],
                "k": c["k"],
                "S": c["S"],
                "m": c["m"],
                "gcd_k_S": g,
                "D_k_S": d_val,
                "D_equals_d": (d_val == c["d"]),
                "exps": c["exps"],
            })

    # Check all coprime (k, S) with 1 <= k <= 60, S >= k, |2^S - 3^k| <= 100
    # (for k >= 40, by lower bounds on |2^S - 3^k|, no solution exists near <= 100;
    #  we scan k <= 60 to be thorough within S in [S_min(k)-5, S_min(k)+10])
    eq_solutions = []
    for k in range(1, 61):
        s_lo = max(k, S_min(k) - 6)
        s_hi = S_min(k) + 12
        for S in range(s_lo, s_hi + 1):
            d_val = D(k, S)
            if d_val != 0 and abs(d_val) <= 100 and gcd(k, S) == 1:
                A0 = mechanical_A(k, S, 0)
                n0 = is_cycle_vector(A0, S, d_val)
                eq_solutions.append({
                    "d": d_val,
                    "k": k,
                    "S": S,
                    "n0": n0,
                })

    # Write CSV of mechanical controls
    with open(os.path.join(OUT_DIR, "controls_mechanical.csv"), "w", newline="") as f:
        w = csv.DictWriter(
            f,
            fieldnames=["d", "n0", "k", "S", "m", "gcd_k_S", "D_k_S", "D_equals_d", "exps"],
        )
        w.writeheader()
        for row in mech_controls:
            w.writerow(row)

    # Test Lemma C1 via lib.collatz.run_against_controls:
    # Part 1 (all d): if cycle is mechanical, then D(k', S') | d, and for primitive cycles D(k, S) == d
    def claim_part1_all_d(c: dict) -> bool:
        if not is_mechanical_exps(c["exps"]):
            return True
        g = gcd(c["k"], c["S"])
        kp, Sp = c["k"] // g, c["S"] // g
        return c["d"] % D(kp, Sp) == 0 and (g == 1 and D(kp, Sp) == c["d"])

    # Part 2 (d = 1, n_0 > 0): if d == 1 and n0 > 0 and cycle is mechanical, then (k', S') == (1, 2) and n0 == 1
    def claim_part2_d1(c: dict) -> bool:
        if c["d"] != 1 or c["n0"] <= 0:
            return True
        if not is_mechanical_exps(c["exps"]):
            return True
        g = gcd(c["k"], c["S"])
        return (c["k"] // g, c["S"] // g) == (1, 2) and c["n0"] == 1

    bad_part1 = run_against_controls(claim_part1_all_d, controls)
    bad_part2 = run_against_controls(claim_part2_d1, controls + trivial_repeats)

    ctrl_keys = {(r["d"], r["k"], r["S"], r["n0"]) for r in mech_controls}
    eq_keys = {(r["d"], r["k"], r["S"], r["n0"]) for r in eq_solutions}

    passed = (
        len([r for r in mech_controls if r["d"] != 1]) >= 1
        and all(r["D_equals_d"] and r["gcd_k_S"] == 1 for r in mech_controls)
        and ctrl_keys == eq_keys
        and len(bad_part1) == 0
        and len(bad_part2) == 0
    )

    return {
        "passed": passed,
        "total_controls": len(controls),
        "trivial_repeats_checked": len(trivial_repeats),
        "mechanical_controls_count": len(mech_controls),
        "d_neq_1_mechanical_controls_count": len([r for r in mech_controls if r["d"] != 1]),
        "eq_solutions_count": len(eq_solutions),
        "bijection_exact": (ctrl_keys == eq_keys),
        "run_against_controls_part1_violations": len(bad_part1),
        "run_against_controls_part2_violations": len(bad_part2),
        "mechanical_controls": mech_controls,
    }


# ------------------------------------------------------------------ F2 & F3: Exhaustive k<=300 multi-d + k<=2000 critical + adversarial
def run_F2_F3() -> dict:
    t_start = time.time()
    d_list = [1, -1, 5, 7]
    expected_zero_primitives = {
        1: {(1, 2)},
        -1: {(1, 1), (2, 3)},
        5: {(1, 2), (1, 3), (3, 5)},
        7: {(1, 2)},
    }

    coprime_failures = []
    unexpected_zeros = []

    # Cache (k, S) -> (sig, d_val, g_sig_d) for k <= 300 across union of S_ranges
    # S_range(k, -1) = [k, S_min(k)-1], S_range(k, 7) = [S_min(k), hi_7(k)] covers d=1,5,7!
    k_exh_max = 300
    pairs_checked_exh = 0

    exh_stats = {}
    for d in d_list:
        exh_stats[d] = {
            "pairs_checked": 0,
            "zero_dist_hits": [],
            "zero_dist_primitive_roots": set(),
            "best_nonzero": None,  # (num, den, k, S, g_ks)
        }

    # Precompute powers of 2 and 3? Python's pow/shift is already fast for k<=300
    for k in range(1, k_exh_max + 1):
        s_ranges = {d: S_range(k, d) for d in d_list}
        s_lo = min(r.start for r in s_ranges.values() if len(r) > 0)
        s_hi = max(r.stop - 1 for r in s_ranges.values() if len(r) > 0)
        for S in range(s_lo, s_hi + 1):
            g_ks = gcd(k, S)
            kp, Sp = k // g_ks, S // g_ks
            sig = sigma_mechanical_0(k, S)
            d_val = D(k, S)
            expected_g = abs(d_val) // abs(D(kp, Sp))
            actual_g = gcd(sig, abs(d_val))
            pairs_checked_exh += 1
            if actual_g != expected_g:
                coprime_failures.append((k, S, actual_g, expected_g))

            for d in d_list:
                if S not in s_ranges[d]:
                    continue
                st = exh_stats[d]
                st["pairs_checked"] += 1
                rn, rd = dist_to_odd_num_den(d * sig, d_val)
                if rn == 0:
                    st["zero_dist_primitive_roots"].add((kp, Sp))
                    if len(st["zero_dist_hits"]) < 20:
                        st["zero_dist_hits"].append((k, S, kp, Sp, (d * sig) // d_val))
                    if (kp, Sp) not in expected_zero_primitives[d]:
                        unexpected_zeros.append(("exh300", d, k, S, kp, Sp))
                else:
                    if st["best_nonzero"] is None or frac_lt((rn, rd), (st["best_nonzero"][0], st["best_nonzero"][1])):
                        st["best_nonzero"] = (rn, rd, k, S, g_ks)

    t_exh = time.time() - t_start

    # Save multi-d k<=300 summary CSV
    with open(os.path.join(OUT_DIR, "multi_d_k300_summary.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow([
            "d",
            "k_max",
            "pairs_checked",
            "zero_primitive_roots",
            "min_nonzero_dist_dec",
            "min_nonzero_k",
            "min_nonzero_S",
            "min_nonzero_gcd_k_S",
            "min_nonzero_exact_frac",
        ])
        for d in d_list:
            st = exh_stats[d]
            rn, rd, bk, bS, bg = st["best_nonzero"]
            fr = Fraction(rn, rd)
            exact_s = f"{fr.numerator}/{fr.denominator}" if fr.denominator.bit_length() <= 100 else f"(bits:{fr.numerator.bit_length()}/{fr.denominator.bit_length()})"
            w.writerow([
                d,
                k_exh_max,
                st["pairs_checked"],
                sorted(st["zero_dist_primitive_roots"]),
                ratio_to_decimal_str(rn, rd, 12),
                bk,
                bS,
                bg,
                exact_s,
            ])

    # Now k = 1..2000 at critical S values near S_min(k) + endpoints
    t_crit_start = time.time()
    k_crit_max = 2000
    crit_pairs_checked = 0
    crit_stats = {
        d: {
            "pairs_checked": 0,
            "zero_dist_primitive_roots": set(),
            "best_nonzero": None,
        }
        for d in d_list
    }

    d1_csv_rows = []
    for k in range(1, k_crit_max + 1):
        sm = S_min(k)
        s_ranges = {d: S_range(k, d) for d in d_list}
        # Critical window: [S_min(k)-3, S_min(k)+3] plus endpoints k, 2k, 3k
        cand_S = set(range(max(k, sm - 3), sm + 4))
        cand_S.update([k, 2 * k, 3 * k])
        # Keep only S in at least one S_range(k, d)
        cand_S = sorted(S for S in cand_S if any(S in r for r in s_ranges.values()))

        for S in cand_S:
            g_ks = gcd(k, S)
            kp, Sp = k // g_ks, S // g_ks
            sig = sigma_mechanical_0(k, S)
            d_val = D(k, S)
            expected_g = abs(d_val) // abs(D(kp, Sp))
            actual_g = gcd(sig, abs(d_val))
            crit_pairs_checked += 1
            if actual_g != expected_g:
                coprime_failures.append((k, S, actual_g, expected_g))

            for d in d_list:
                if S not in s_ranges[d]:
                    continue
                st = crit_stats[d]
                st["pairs_checked"] += 1
                rn, rd = dist_to_odd_num_den(d * sig, d_val)
                if rn == 0:
                    st["zero_dist_primitive_roots"].add((kp, Sp))
                    if (kp, Sp) not in expected_zero_primitives[d]:
                        unexpected_zeros.append(("crit2000", d, k, S, kp, Sp))
                else:
                    if st["best_nonzero"] is None or frac_lt((rn, rd), (st["best_nonzero"][0], st["best_nonzero"][1])):
                        st["best_nonzero"] = (rn, rd, k, S, g_ks)

            # Record S = S_min(k) for d = 1 in CSV
            if S == sm:
                rn, rd = dist_to_odd_num_den(sig, d_val)
                # Also record integer part of Sigma/D (approximate n_0)
                q_int = sig // d_val
                d1_csv_rows.append([
                    k,
                    S,
                    g_ks,
                    int(actual_g == expected_g),
                    actual_g.bit_length(),
                    int(rn == 0),
                    ratio_to_decimal_str(rn, rd, 12),
                    q_int,
                    d_val.bit_length(),
                ])

    with open(os.path.join(OUT_DIR, "d1_k2000_critical.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow([
            "k",
            "S_min",
            "gcd_k_S",
            "gcd_matches_expected",
            "gcd_Sigma_D_bits",
            "is_odd_integer",
            "dist_to_odd_dec",
            "floor_Sigma_over_D",
            "D_bits",
        ])
        w.writerows(d1_csv_rows)

    t_crit = time.time() - t_crit_start

    # Adversarial: log2_3_convergents up to k = 79335 and top 50 tight_pairs(2000)
    t_adv_start = time.time()
    convs = log2_3_convergents(14)  # includes (125743, 79335)
    adv_rows = []
    for idx, (S, k) in enumerate(convs):
        if k > 80000:
            break
        # Check S itself (note: convergents alternate above and below log2 3 -> d=1 and d=-1!)
        g_ks = gcd(k, S)
        kp, Sp = k // g_ks, S // g_ks
        sig = sigma_mechanical_0(k, S)
        d_val = D(k, S)
        expected_g = abs(d_val) // abs(D(kp, Sp))
        actual_g = gcd(sig, abs(d_val))
        if actual_g != expected_g:
            coprime_failures.append((k, S, actual_g, expected_g))
        d_eff = 1 if d_val > 0 else -1
        rn, rd = dist_to_odd_num_den(d_eff * sig, d_val)
        if rn == 0 and (kp, Sp) not in expected_zero_primitives[d_eff]:
            unexpected_zeros.append(("convergent", d_eff, k, S, kp, Sp))
        adv_rows.append({
            "source": f"convergent_{idx}",
            "k": k,
            "S": S,
            "d_sign": d_eff,
            "gcd_k_S": g_ks,
            "gcd_Sigma_D": actual_g,
            "gcd_matches_expected": (actual_g == expected_g),
            "is_odd_integer": (rn == 0),
            "dist_to_odd_dec": ratio_to_decimal_str(rn, rd, 12),
            "floor_n0": (d_eff * sig) // d_val,
            "D_bits": abs(d_val).bit_length(),
        })

    # Top 50 tight_pairs(2000) (these are d=1 positive gaps D(k, S_min(k)) / 3^k)
    tp = tight_pairs(2000, top=50)
    for rank, (k, S, rel_gap) in enumerate(tp, 1):
        g_ks = gcd(k, S)
        kp, Sp = k // g_ks, S // g_ks
        sig = sigma_mechanical_0(k, S)
        d_val = D(k, S)
        expected_g = abs(d_val) // abs(D(kp, Sp))
        actual_g = gcd(sig, abs(d_val))
        if actual_g != expected_g:
            coprime_failures.append((k, S, actual_g, expected_g))
        rn, rd = dist_to_odd_num_den(sig, d_val)
        if rn == 0 and (kp, Sp) not in expected_zero_primitives[1]:
            unexpected_zeros.append(("tight_pair", 1, k, S, kp, Sp))
        adv_rows.append({
            "source": f"tight_pair_{rank}",
            "k": k,
            "S": S,
            "d_sign": 1,
            "gcd_k_S": g_ks,
            "gcd_Sigma_D": actual_g,
            "gcd_matches_expected": (actual_g == expected_g),
            "is_odd_integer": (rn == 0),
            "dist_to_odd_dec": ratio_to_decimal_str(rn, rd, 12),
            "floor_n0": sig // d_val,
            "D_bits": abs(d_val).bit_length(),
        })

    with open(os.path.join(OUT_DIR, "adversarial_convergents.csv"), "w", newline="") as f:
        w = csv.DictWriter(
            f,
            fieldnames=[
                "source", "k", "S", "d_sign", "gcd_k_S", "gcd_Sigma_D",
                "gcd_matches_expected", "is_odd_integer", "dist_to_odd_dec",
                "floor_n0", "D_bits",
            ],
        )
        w.writeheader()
        for row in adv_rows:
            w.writerow(row)

    t_adv = time.time() - t_adv_start

    # Serialize best_nonzero neatly
    def fmt_stats(stats_map):
        out = {}
        for d, st in stats_map.items():
            rn, rd, bk, bS, bg = st["best_nonzero"]
            out[str(d)] = {
                "pairs_checked": st["pairs_checked"],
                "zero_dist_primitive_roots": sorted(st["zero_dist_primitive_roots"]),
                "min_nonzero_dist_dec": ratio_to_decimal_str(rn, rd, 12),
                "min_nonzero_k": bk,
                "min_nonzero_S": bS,
                "min_nonzero_gcd_k_S": bg,
            }
        return out

    return {
        "F2_passed": len(coprime_failures) == 0,
        "F3_passed": len(unexpected_zeros) == 0,
        "coprime_failures": coprime_failures[:10],
        "unexpected_zeros": unexpected_zeros[:10],
        "exhaustive_k300_pairs": pairs_checked_exh,
        "exhaustive_k300_sec": round(t_exh, 2),
        "exhaustive_k300_by_d": fmt_stats(exh_stats),
        "critical_k2000_pairs": crit_pairs_checked,
        "critical_k2000_sec": round(t_crit, 2),
        "critical_k2000_by_d": fmt_stats(crit_stats),
        "adversarial_count": len(adv_rows),
        "adversarial_max_k": max(r["k"] for r in adv_rows),
        "adversarial_sec": round(t_adv, 2),
        "convergents_tested": [
            {
                "k": r["k"],
                "S": r["S"],
                "d_sign": r["d_sign"],
                "gcd_Sigma_D": r["gcd_Sigma_D"],
                "is_odd_integer": r["is_odd_integer"],
                "dist_to_odd_dec": r["dist_to_odd_dec"],
                "floor_n0": r["floor_n0"],
            }
            for r in adv_rows if r["source"].startswith("convergent_")
        ],
    }


# ------------------------------------------------------------------ F4: Exhaustive k<=12 & random comparison
def run_F4() -> dict:
    # (i) Exhaustive k <= 12, all S in S_range(k, 1)
    exh_rows = []
    count_mismatches = 0
    mech_noncoprime = 0
    nonmech_noncoprime_total = 0
    nonmech_total = 0

    for k in range(1, 13):
        for S in S_range(k, 1):
            g_ks = gcd(k, S)
            kp, Sp = k // g_ks, S // g_ks
            d_val = D(k, S)
            expected_g = d_val // D(kp, Sp)

            # Enumerate M(k, S) directly
            mech_set = {tuple(mechanical_A(k, S, t)) for t in range(k)}
            if len(mech_set) != kp:
                count_mismatches += 1

            total_A = count_A_vectors(k, S)
            n_coprime_all = 0
            n_coprime_mech = 0
            n_div_all = 0
            for A in all_A_vectors(k, S):
                sig = cycle_sum(A)
                g_sd = gcd(sig, d_val)
                is_m = tuple(A) in mech_set
                if is_m:
                    if g_sd == expected_g:
                        n_coprime_mech += 1
                    else:
                        mech_noncoprime += 1
                else:
                    nonmech_total += 1
                    if g_ks == 1 and g_sd > 1:
                        nonmech_noncoprime_total += 1
                if g_sd == 1:
                    n_coprime_all += 1
                if sig % d_val == 0:
                    n_div_all += 1

            exh_rows.append({
                "k": k,
                "S": S,
                "gcd_k_S": g_ks,
                "total_A": total_A,
                "mech_count": len(mech_set),
                "expected_mech_count": kp,
                "D_k_S": d_val,
                "coprime_all_count": n_coprime_all,
                "mech_matches_expected_gcd": n_coprime_mech,
                "D_divides_Sigma_all_count": n_div_all,
            })

    with open(os.path.join(OUT_DIR, "exhaustive_k12.csv"), "w", newline="") as f:
        w = csv.DictWriter(
            f,
            fieldnames=[
                "k", "S", "gcd_k_S", "total_A", "mech_count", "expected_mech_count",
                "D_k_S", "coprime_all_count", "mech_matches_expected_gcd",
                "D_divides_Sigma_all_count",
            ],
        )
        w.writeheader()
        w.writerows(exh_rows)

    # (ii) Random vectors for large k at S = S_min(k) (choosing coprime (k, S_min(k)))
    rng = random.Random(20261217)
    random_rows = []
    for k in [20, 50, 100, 500, 1000]:
        S = S_min(k)
        while gcd(k, S) != 1:
            S += 1
        assert gcd(k, S) == 1
        d_val = D(k, S)
        mech_g = gcd(sigma_mechanical_0(k, S), d_val)
        samples = 200
        rand_gt1 = 0
        for _ in range(samples):
            A = random_A(k, S, rng)
            if gcd(cycle_sum(A), d_val) > 1:
                rand_gt1 += 1
        random_rows.append({
            "k": k,
            "S": S,
            "samples": samples,
            "mech_gcd": mech_g,
            "random_gcd_gt_1_count": rand_gt1,
            "random_gcd_gt_1_frac": round(rand_gt1 / samples, 4),
        })

    passed = (
        count_mismatches == 0
        and mech_noncoprime == 0
        and nonmech_noncoprime_total > 0
        and all(r["mech_gcd"] == 1 for r in random_rows)
        and any(r["random_gcd_gt_1_count"] > 0 for r in random_rows)
    )

    return {
        "passed": passed,
        "exhaustive_k12_pairs": len(exh_rows),
        "count_mismatches": count_mismatches,
        "mech_noncoprime": mech_noncoprime,
        "nonmech_coprime_pairs_total_vectors": nonmech_total,
        "nonmech_gcd_gt_1_count_when_gcd_kS_1": nonmech_noncoprime_total,
        "random_comparison": random_rows,
    }


def main() -> None:
    print("Running Stage-1 Direction C verification...")
    core = verify_core_identities()
    print("  Core identities verified:", core)

    f1 = run_F1()
    print(f"  F1 (controls): passed={f1['passed']}, mech_controls={f1['mechanical_controls_count']}/{f1['total_controls']}, bijection={f1['bijection_exact']}")

    f23 = run_F2_F3()
    print(f"  F2 (coprimality): passed={f23['F2_passed']} (exh300={f23['exhaustive_k300_pairs']} pairs in {f23['exhaustive_k300_sec']}s, crit2000={f23['critical_k2000_pairs']} pairs in {f23['critical_k2000_sec']}s, adv={f23['adversarial_count']} up to k={f23['adversarial_max_k']} in {f23['adversarial_sec']}s)")
    print(f"  F3 (dist to odd): passed={f23['F3_passed']}, unexpected_zeros={len(f23['unexpected_zeros'])}")

    f4 = run_F4()
    print(f"  F4 (exhaustive k<=12 + random): passed={f4['passed']}, nonmech_gcd_gt_1={f4['nonmech_gcd_gt_1_count_when_gcd_kS_1']}")

    summary = {
        "core_identities": core,
        "F1": f1,
        "F2_F3": f23,
        "F4": f4,
        "all_passed": bool(f1["passed"] and f23["F2_passed"] and f23["F3_passed"] and f4["passed"]),
    }
    with open(os.path.join(OUT_DIR, "summary.json"), "w") as f:
        json.dump(summary, f, indent=2)
    print(f"\nALL PASSED: {summary['all_passed']}")
    print(f"Results written to {OUT_DIR}")


if __name__ == "__main__":
    main()
