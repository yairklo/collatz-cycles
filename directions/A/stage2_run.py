"""Stage 2 runner: SdW10 toolbox on the candidate, calibrations C1/C1'/C2/C3, the m = 92 search,
an independent cross-check, and the 3n+d filter tests.  Criteria: falsification_stage2.md.

Run:  python3 directions/A/stage2_run.py      (~5-15 min)  -> results/stage2.{json,md}
"""
from __future__ import annotations

import json
import math
import os
import random
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", ".."))
from mpmath import iv, mp, mpf  # noqa: E402

from dioph import sdw_cm, sdw_K1, sdw_K2  # noqa: E402
from lib.collatz import load_controls  # noqa: E402
from single_candidate import Problem, hi, ivlog2, lo, v2  # noqa: E402

K = 205632218873398596256
L = 120287136981023372109
M = 92
OUT: dict = {}


def sdw_toolbox():
    iv.dps = 80
    lam = (K + L) * iv.log(iv.mpf(2)) - K * iv.log(iv.mpf(3))
    mp.dps = 60
    d = mp.log(3) / mp.log(2)
    Dm = (d**M - 1) / (d - 1)
    cm = sdw_cm(M, 2**71)
    return dict(
        Lambda=[float(lo(lam)), float(hi(lam))],
        cor5_xmin_upper_log2=float(hi(ivlog2(M / lam))),
        lemma7_rhs=float(M * cm * mpf(2) ** (-mpf(K) / Dm)),
        lemma7_consistent=bool(hi(lam) < M * cm * mpf(2) ** (-mpf(K) / Dm)),
        lemma7_xmin_lower_log2=float(mpf(K) / Dm - mp.log(cm, 2)),
        K_below_K2=bool(K < sdw_K2(M, 2**71)), K2=float(sdw_K2(M, 2**71)), K1=float(sdw_K1(M, 2**71)),
        verdict="not settled: SdW10 Cor 5 + Lemma 7 only give 2^49.40 < x_min < 2^79.77; the "
                "lattice method (section 7) only enumerates (K, L) pairs, and SdW10 section 8 leave "
                "single-pair analysis via the matrix equation open ('very inefficient').")


def summarize(info, o):
    return dict(info={k: (float(v) if hasattr(v, "a") or isinstance(v, float) else v) for k, v in info.items()
                      if k not in ("e2", "e3")} | {"e2": float(lo(info["e2"])) if info.get("e2") is not None else None,
                                                    "e3": float(lo(info["e3"])) if info.get("e3") is not None else None},
                cycles=[(str(a), b) for a, b in o["cycle"]], survivors=[(str(a), b) for a, b in o["survive"]],
                discards=o["discard"])


def run_target(m, max_depth=40):
    p = Problem(1, K, L, m, max_depth=max_depth, max_bits=1 << 21)
    t = time.time()
    info, o = p.run(max_candidates=10**9)
    s = summarize(info, o)
    s["seconds"] = round(time.time() - t, 1)
    return s


def calib_trivial():
    res = []
    for r in range(1, 7):
        info, o = Problem(1, r, r, r).run()
        res.append(dict(r=r, found_n1=[a for a, _ in o["cycle"]], ok=[a for a, _ in o["cycle"]] == [1]))
    return res


def calib_controls():
    res = []
    for c in load_controls():
        if c["d"] <= 0 or c["m"] < 1:
            continue
        info, o = Problem(c["d"], c["k"], c["S"] - c["k"], c["m"]).run(max_candidates=10**7)
        found = any(a == c["n0"] for a, _ in o["cycle"])
        res.append(dict(d=c["d"], n0=c["n0"], k=c["k"], m=c["m"], candidates=info.get("n_candidates"),
                        found=found))
    return res


def calib_planted(n_plant=12, seed=12345):
    """C3 (completeness of shape loop + window + enumeration + verification at full scale).
    Plant a real integer n in the pinned range of the m = 92 problem whose first J blocks stay
    >= n; declare positions > J to be virtual minima >= 2^400 (e_override, as the budget does in
    the real run); set lambda' = tau_1 (with l_m >= 400 - 74) + true tau_2..tau_J + u * tail.
    Budget envelope switched off (budget=False, K' = L' = 1e30) so it cannot hide the planted point. The search, with
    the FULL shape enumeration, must return n (as a survivor at depth J)."""
    rng = random.Random(seed)
    out = []
    iv.dps = 90
    E = 400
    while len(out) < n_plant:
        J = 2  # J = 3 needs a random trajectory with a large 3rd block (essentially never occurs):
        # without it the window tail is ~lambda and the run hits the candidate cap. Deeper exact
        # verification is exercised at small scale by C2 (followed to closure).
        n = rng.randrange(11235001691093021257301, 11954868071480911159299) | 1
        bl, nxt = Problem(1, 1, 1, M).blocks_from(n, J)
        if len(bl) < J or any(x[0] < n for x in bl[1:]):
            continue
        over = {j: E for j in range(J + 1, M + 1)}
        for j in range(3, J + 1):  # real planted blocks beyond the window: their true size
            over[j] = float(lo(ivlog2(iv.mpf(bl[j - 1][0]) + 1))) - 0.01
        lm = E - 75
        t1 = iv.log((iv.mpf(n) + 1) / (iv.mpf(n) + iv.mpf(2) ** (-(lm + 5))))
        P = iv.mpf(0)
        for j in range(2, J + 1):
            nj, lprev = bl[j - 1][0], bl[j - 2][2]
            P = P + iv.log((iv.mpf(nj) + 1) / (iv.mpf(nj) + iv.mpf(2) ** (-lprev)))
        tail = (M - J) * iv.mpf(2) ** (-E)
        u = rng.random() * 0.5 + 0.25
        lam_p = t1 + P + u * tail
        prob = Problem(1, 10**30, 10**30, M, lam=lam_p, max_depth=J, max_bits=1 << 16, e_override=over,
                       budget=False)
        t = time.time()
        info, o = prob.run(max_candidates=10**7)
        got = [a for a, _ in o["survive"]] + [a for a, _ in o["cycle"]]
        out.append(dict(n=str(n), J=J, shape=[x[1:] for x in bl], found=(n in got), n_survivors=len(got),
                        candidates=info.get("n_candidates"), status=info.get("status", "ok"),
                        seconds=round(time.time() - t, 1)))
        print("C3", out[-1], flush=True)
    return out


def crosscheck(n1_lo, n1_hi, e):
    """Independent route (no identity windows): with n_1 in [n1_lo, n1_hi], the envelope needs
    x_3 >= e_3; enumerate first two block shapes (k1,l1,k2,l2) that can reach it, solve the
    2-adic congruence for n_1 exactly, list every n_1 in range, follow it exactly and test the
    envelope at every later block and that no element drops below n_1."""
    d = 1
    mp.dps = 60
    e2, e3 = mpf(e[2]), mpf(e[3])
    x1max = math.log2(n1_hi + 1)
    D = float(mp.log(3) / mp.log(2))
    n_combo = n_cand = 0
    fails = {}
    surv = []
    mp.dps = 60
    # rigorous pruning bounds: n_2 + 1 <= (n_1+1)(3/2)^k1 / 2^l1 + 1, likewise for n_3
    up2 = lambda k1, l1: mp.log(mpf(n1_hi + 1) * mpf(3) ** k1 / mpf(2) ** (k1 + l1) + 1, 2) + mpf(10) ** -30
    up3 = lambda x2, k2, l2: mp.log(mpf(2) ** x2 * mpf(3) ** k2 / mpf(2) ** (k2 + l2) + 1, 2) + mpf(10) ** -30
    for k1 in range(1, int(x1max) + 1):
        for l1 in range(1, 400):
            x2max = up2(k1, l1)
            if x2max < e2:
                break
            for k2 in range(1, int(x2max) + 1):
                for l2 in range(1, 800):
                    x3max = up3(x2max, k2, l2)
                    if x3max < e3:
                        break
                    n_combo += 1
                    # n_1 = a 2^k1 - 1, a odd; v2(a 3^k1 - 1) = l1; n_2 = (a 3^k1 - 1)/2^l1 with
                    # n_2 + 1 = b 2^k2 (b odd), v2(b 3^k2 - 1) = l2  <=>  n_2 = R2 mod 2^{k2+l2+1}
                    Mb = 1 << (l2 + 1)
                    b0 = (pow(3, -k2, Mb) + (1 << l2)) % Mb
                    R2 = (b0 << k2) - 1
                    mod_a = 1 << (l1 + k2 + l2 + 1)
                    A = ((1 + (R2 << l1)) * pow(3, -k1, mod_a)) % mod_a
                    if A % 2 == 0 or v2(A * 3**k1 - 1) < l1:
                        continue
                    a_lo = -(-(n1_lo + 1) // (1 << k1))
                    a_hi = (n1_hi + 1) >> k1
                    a = a_lo + ((A - a_lo) % mod_a)
                    while a <= a_hi:
                        n1 = (a << k1) - 1
                        n_cand += 1
                        p = Problem(1, K, L, M, max_depth=40, max_bits=1 << 21)
                        bl, nxt = p.blocks_from(n1, 40)
                        assert bl[0][1:] == (k1, l1) and bl[1][1:] == (k2, l2)
                        why = None
                        for j, (n, k, l) in enumerate(bl, start=1):
                            if n < n1:
                                why = f"element below n_1 at block {j}"
                                break
                            if j >= 2 and math.log2(n + 1) < float(e[j]) - 1e-9:
                                why = f"envelope at block {j}"
                                break
                        if why is None:
                            surv.append(str(n1))
                        else:
                            fails[why] = fails.get(why, 0) + 1
                        a += mod_a
    return dict(combos=n_combo, candidates=n_cand, survivors=surv, discards=fails)


def filter_tests():
    """d = 1 line: identity in d=1 form vs general-d form on controls.
    n_0 > 0 line: positivity of lambda and of every tau on the d < 0 controls."""
    import fractions
    res = {"identity_d1_form_fails_on": [], "identity_general_form_fails_on": [],
           "positivity_fails_on": [], "n_controls": 0}
    for c in load_controls():
        res["n_controls"] += 1
        d = c["d"]
        # rebuild minima and (k_i, l_i) in C_d-dynamics from the accelerated exponents
        from lib.collatz import cycle_from
        el, ex = (c["elements"], c["exps"]) if c.get("elements") else cycle_from(c["n0"], d)
        k = len(el)
        mins = [j for j in range(k) if ex[j - 1] >= 2]
        if not mins:
            res["positivity_fails_on"].append((d, c["n0"], "m = 0"))
            continue
        blocks = []
        for j in mins:
            t = j
            while ex[t % k] == 1:
                t += 1
            blocks.append((el[j], t - j + 1, ex[t % k] - 1))
        lhs = fractions.Fraction(2) ** c["S"] / fractions.Fraction(3) ** c["k"]

        def prod(dd):
            p = fractions.Fraction(1)
            for i in range(len(blocks)):
                n_next = blocks[(i + 1) % len(blocks)][0]
                l = blocks[i][2]
                p *= fractions.Fraction(n_next + dd) / (n_next + fractions.Fraction(dd, 2**l))
            return p
        if prod(d) != lhs:
            res["identity_general_form_fails_on"].append((d, c["n0"]))
        if prod(1) != lhs:
            res["identity_d1_form_fails_on"].append((d, c["n0"]))
        if not (lhs > 1 and all(n > 0 for n, _, _ in blocks)) or d < 0:
            # for d < 0 the factors (n+d)/(n+d 2^-l) are < 1: lambda < 0
            if lhs <= 1:
                res["positivity_fails_on"].append((d, c["n0"], "lambda <= 0"))
    res["n_d1_form_fail"] = len(res["identity_d1_form_fails_on"])
    res["n_general_fail"] = len(res["identity_general_form_fails_on"])
    res["n_positivity_fail"] = len(res["positivity_fails_on"])
    res["d_of_d1_failures"] = sorted({x[0] for x in res["identity_d1_form_fails_on"]})
    res["d_of_positivity_failures"] = sorted({x[0] for x in res["positivity_fails_on"]})
    return res


def main():
    t0 = time.time()
    OUT["sdw_toolbox"] = sdw_toolbox()
    print("sdw", OUT["sdw_toolbox"]["verdict"], flush=True)
    OUT["filter"] = filter_tests()
    print("filter", {k: v for k, v in OUT["filter"].items() if k.startswith("n_") or k.startswith("d_of")}, flush=True)
    OUT["C1_trivial"] = calib_trivial()
    print("C1'", all(x["ok"] for x in OUT["C1_trivial"]), flush=True)
    OUT["C1_m91_H23"] = run_target(91)
    print("C1 m=91", OUT["C1_m91_H23"]["info"].get("n_candidates"), OUT["C1_m91_H23"]["survivors"],
          OUT["C1_m91_H23"]["cycles"], flush=True)
    OUT["C2_controls"] = calib_controls()
    print("C2", sum(x["found"] for x in OUT["C2_controls"]), "/", len(OUT["C2_controls"]), flush=True)
    OUT["main_m92"] = run_target(92)
    print("main", OUT["main_m92"]["info"], OUT["main_m92"]["survivors"], OUT["main_m92"]["cycles"],
          OUT["main_m92"]["discards"], flush=True)
    p = Problem(1, K, L, M)
    n1_lo, n1_hi, X1, e, lm = p.x1_bounds()
    OUT["crosscheck"] = crosscheck(n1_lo, n1_hi, e)
    print("crosscheck", OUT["crosscheck"], flush=True)
    OUT["C3_planted"] = calib_planted()
    OUT["runtime_s"] = round(time.time() - t0, 1)
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    with open(os.path.join(HERE, "results", "stage2.json"), "w") as f:
        json.dump(OUT, f, indent=1, default=str)
    write_md()
    print("done", OUT["runtime_s"])


def write_md():
    o = OUT
    mn = o["main_m92"]
    Lm = ["# Stage 2 results (generated by stage2_run.py; do not edit)", "",
          "## SdW10 toolbox on (K, L) = (q43, p43 - q43), m = 92", "", "```",
          json.dumps(o["sdw_toolbox"], indent=1, default=str), "```", "",
          "## Main search (method M), m = 92", "", "```", json.dumps(mn, indent=1, default=str), "```", "",
          "## Independent cross-check (2-adic congruences for blocks 1-2, no identity windows)", "", "```",
          json.dumps(o["crosscheck"], indent=1, default=str), "```", "",
          "## Calibrations", "",
          f"- C1' trivial cycle and repeats r <= 6 found: {all(x['ok'] for x in o['C1_trivial'])}",
          f"- C1 m = 91 (H23 X0) candidate excluded: {not o['C1_m91_H23']['survivors'] and not o['C1_m91_H23']['cycles']}",
          f"- C2 controls (d > 0, m >= 1) whose true minimum is returned: "
          f"{sum(x['found'] for x in o['C2_controls'])}/{len(o['C2_controls'])}",
          f"- C3 planted solutions found (full shape enumeration, real scale): "
          f"{sum(x['found'] for x in o['C3_planted'])}/{len(o['C3_planted'])}",
          "", "## 3n+d filter", "", "```", json.dumps({k: v for k, v in o["filter"].items()
                                                    if not k.endswith("_on")}, indent=1, default=str), "```",
          "", f"runtime {o['runtime_s']} s"]
    with open(os.path.join(HERE, "results", "stage2.md"), "w") as f:
        f.write("\n".join(Lm) + "\n")


if __name__ == "__main__":
    main()
