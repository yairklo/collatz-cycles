"""Stage 1, step 3: recompute H23's K bound and m bound with X0 = 2^71 (Barina 2025),
and quantify the obstacle (inputs for obstacle.md).

Run:  python3 directions/A/update_x0.py      (~1-3 min)
Writes results/update_x0.json and results/update_x0.md.
Criterion (fixed before running): falsification.md, section F2.
Same code path as reproduce.py; only the X0 argument changes.
"""
from __future__ import annotations

import json
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from dioph import (h23_candidates, h23_step, delta_bounds, delta_cf, delta_convergents, eps_eliahou, eps_thm27,  # noqa: E402
                   h23_chain, h23_eps_thm21, h23_largest_m2, iv_bounds, lemma10_K_lower,
                   min_denominator_above_delta, mp, mpf, sdw_K2, sdw_lemma10_rows, sig_down,
                   sig_near, sig_up)

XH = 704 * 2**60   # H23's X0
XB = 2**71         # Barina 2025
OUT: dict = {}
MD: list[str] = []


def start_K(m, X0):
    """Starting lower bound: SdW10 Lemma 10 recomputed with this X0 (elementary, no computer
    proof needed).  For the H23 reproduction itself H23 used 7e11 (SdW10 Thm 3(d))."""
    return lemma10_K_lower(m, X0, 80)


def chain_result(m, X0, choose="best", K0=None, first_scale=1, upper=None):
    T = int(upper if upper is not None else sdw_K2(m, X0)) + 1
    K0 = K0 if K0 is not None else start_K(m, X0)
    rows = h23_chain(m, K0, X0, K_target=T, choose=choose, first_scale=first_scale)
    last = rows[-1]
    Ks = [r["K_out"] for r in rows if r.get("K_out")]
    return dict(proved=bool(last.get("contradiction")), K_final=max(Ks) if Ks else K0, steps=len(rows),
                K2=T - 1, m2_path=[r["m2"] for r in rows])


def min_X0_multiplier(m, first_scale=1, choose="best"):
    """Smallest integer c with the chain proving m at X0 = c*2^60 (bisection; monotonicity
    spot-checked)."""
    p = lambda c: chain_result(m, c * 2**60, choose, first_scale=first_scale)["proved"]
    hi = 1
    while not p(hi):
        hi *= 2
    lo = hi // 2
    while lo + 1 < hi:
        mid = (lo + hi) // 2
        if p(mid):
            hi = mid
        else:
            lo = mid
    spot = all(p(c) for c in (hi + 1, 2 * hi)) and not p(max(1, lo))
    return hi, spot


def main():
    t0 = time.time()
    conv = delta_convergents(120)
    q = [c[1] for c in conv]
    p = [c[0] for c in conv]

    # ------------------------------------------------------------ (a) K bound, all m
    a = {}
    a["cor29_hypothesis_2^71>=1536*2^60"] = XB >= 1536 * 2**60
    a["q23"] = q[23]
    a["thm27_at_2^71_min_denominator"] = min_denominator_above_delta(eps_thm27(XB))
    a["eliahou_at_2^71_min_denominator"] = min_denominator_above_delta(eps_eliahou(XB))
    # next level above q23 and the X0 the elementary bounds would need for it
    lvl = []
    for name, f in (("Eliahou 1/(3 log2 X0)", eps_eliahou), ("H23 Thm 27", eps_thm27)):
        target = q[23] + 1
        lo, hi = 1, 1
        while min_denominator_above_delta(f(hi * 2**60)) < target:
            hi *= 2
        lo = hi // 2
        while lo + 1 < hi:
            mid = (lo + hi) // 2
            if min_denominator_above_delta(f(mid * 2**60)) >= target:
                hi = mid
            else:
                lo = mid
        lvl.append(dict(bound=name, next_level=min_denominator_above_delta(f(hi * 2**60)),
                        X0_needed=f"{hi}*2^60 = 2^{60 + math.log2(hi):.3f}"))
    a["next_level_beyond_q23"] = lvl
    a["sdw_lemma10_rows_at_2^71"] = [dict(n=n, m_lo=lo, m_hi=hi, q_n=qn) for n, lo, hi, qn in
                                     sdw_lemma10_rows(XB, 80) if n >= 20]
    a["sdw_lemma10_rows_at_H23_X0"] = [dict(n=n, m_lo=lo, m_hi=hi, q_n=qn) for n, lo, hi, qn in
                                       sdw_lemma10_rows(XH, 80) if n >= 20]
    OUT["a_K_bound"] = a

    # ------------------------------------------------------------ (b) m bound
    b = {"per_m": []}
    for m in range(91, 102):
        row = dict(m=m, K2=None)
        for X0, lab in ((XH, "H23_X0"), (XB, "2^71")):
            for ch in ("largest", "best"):
                r = chain_result(m, X0, ch)
                row[f"{lab}_{ch}"] = dict(proved=r["proved"], K_final=r["K_final"], m2_path=r["m2_path"])
                row["K2"] = r["K2"]
            # robustness: H23's own starting value
            r = chain_result(m, X0, "best", K0=7 * 10**11)
            row[f"{lab}_best_K0=7e11"] = dict(proved=r["proved"], K_final=r["K_final"])
        row["uniform_1.4784_m_delta^m"] = float(mpf("1.4784") * m * (mp.log(3) / mp.log(2)) ** m)
        b["per_m"].append(row)
    b["largest_m_proved_2^71"] = max([r["m"] for r in b["per_m"] if r["2^71_best"]["proved"]
                                      and all(x["2^71_best"]["proved"] for x in b["per_m"] if x["m"] <= r["m"])])
    b["F2_H23_X0_does_not_prove_92"] = not any(b["per_m"][1][f"H23_X0_{c}"]["proved"] for c in ("largest", "best"))
    b["min_X0"] = []
    for m in list(range(91, 102)) + [110, 120]:
        c, spot = min_X0_multiplier(m)
        b["min_X0"].append(dict(m=m, c=c, X0=f"{c}*2^60", log2X0=round(60 + math.log2(c), 3),
                                factor_over_2_71=round(c / 2048, 2), monotone_spotcheck=spot))
    OUT["b_m_bound"] = b

    # New per-m lower bounds on K at X0 = 2^71 from H23 Thm 21 alone (no computer proof),
    # compared with H23 Table 1 rows that come from Thm 21 (m <= 98: 7.76e19; m <= 117: 2.74e19).
    levels = {}
    for m in range(92, 241):
        Kf = chain_result(m, XB, "best", upper=10**40)["K_final"]
        levels.setdefault(Kf, []).append(m)
    tab = []
    for Kf, ms in sorted(levels.items(), key=lambda kv: -kv[0]):
        tab.append(dict(K_lower=Kf, m_min=min(ms), m_max=max(ms), contiguous=(max(ms) - min(ms) + 1 == len(ms))))
    OUT["new_table_2^71_thm21"] = tab

    # ------------------------------------------------------------ (c) obstacle quantification
    c = {}
    lo, hi = delta_bounds(200)
    n43 = 43
    c["q43"], c["p43"] = q[n43], p[n43]
    c["a43..a46"] = list(delta_cf(50)[43:47])
    c["gap_p43/q43-delta"] = sig_near(mpf(p[n43]) / q[n43] - mpf(lo.numerator) / lo.denominator, 5)
    c["stall_equals_q43_at_2^71_m92"] = chain_result(92, XB, "best")["K_final"] == q[n43]
    m = 92
    m2 = h23_largest_m2(m, q[n43], XB)
    e = iv_bounds(h23_eps_thm21(m, m2, q[n43], XB))[1]
    c["m92_at_K=q43"] = dict(largest_m2=m2, eps=sig_up(e, 4),
                             eps_over_gap=sig_near(e / (mpf(p[n43]) / q[n43] - mpf(lo.numerator) / lo.denominator), 4))
    # m2 = m needs (delta^m - 1)/(delta - 1) log2(162/97 X0) <= K: the K at which the runaway starts
    d = mp.log(3) / mp.log(2)
    c["K_for_m2=m"] = {str(mm): sig_up((d**mm - 1) / (d - 1) * mp.log(mpf(162) / 97 * XB) / mp.log(2), 4)
                       for mm in (91, 92, 96, 101)}
    # sensitivity: factor on the X0-term of Thm 21 (the 97/54 constant of H23 Thm 14) needed at 2^71
    sens = []
    for mm in (92, 96, 101):
        lo_s, hi_s = mpf(0), mpf(1)
        for _ in range(30):
            mid = (lo_s + hi_s) / 2
            if chain_result(mm, XB, "best", first_scale=mid)["proved"]:
                lo_s = mid
            else:
                hi_s = mid
        sens.append(dict(m=mm, max_scale_that_proves=sig_down(lo_s, 4),
                         i_e_constant_97_54_would_have_to_become=sig_down(lo_s * mpf(97) / 54, 4)))
    c["sensitivity_thm14_constant"] = sens
    # sensitivity: how much the upper bound K2(m) would have to drop
    c["upper_bound_drop_needed"] = [dict(m=r["m"], K2=r["K2"], stall=r["2^71_best"]["K_final"],
                                         factor=sig_up(mpf(r["K2"]) / r["2^71_best"]["K_final"], 3))
                                    for r in b["per_m"] if not r["2^71_best"]["proved"]]
    OUT["c_obstacle"] = c

    # ------------------------------------------------------------ (d) surviving (K, L) per m
    dd = []
    for m in range(92, 102):
        up = int(sdw_K2(m, XB))
        r = chain_result(m, XB, "best")
        Kl = r["K_final"]
        _, e = h23_step(m, Kl, XB, "best")
        cands = h23_candidates(m, XB, Kl, up, e)
        # SdW10 Cor 5: x_min < m / Lambda, Lambda = (K+L) log 2 - K log 3 (upper bound on min element)
        for x in cands:
            lam = mp.log(2) * (x["K"] + x["L"]) - mp.log(3) * x["K"]
            x["xmin_upper_SdW_Cor5"] = sig_up(m / lam, 4)
            x["log2_xmin_upper"] = round(float(mp.log(m / lam, 2)), 2)
        dd.append(dict(m=m, K_lower=Kl, K2=up, n_candidates=len(cands), candidates=cands))
    OUT["d_candidates_2^71"] = dd
    OUT["runtime_s"] = round(time.time() - t0, 1)

    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    with open(os.path.join(HERE, "results", "update_x0.json"), "w") as f:
        json.dump(OUT, f, indent=1, default=str)
    write_md()
    print(json.dumps({k: OUT[k] for k in ("runtime_s",)}, default=str))


def write_md():
    a, b, c = OUT["a_K_bound"], OUT["b_m_bound"], OUT["c_obstacle"]
    L = ["# X0 = 2^71 update (generated by update_x0.py; do not edit)", ""]
    L += ["## (a) Lower bound on K (all m)", "",
          f"- H23 Cor 29 hypothesis X0 >= 1536*2^60 holds for 2^71: **{a['cor29_hypothesis_2^71>=1536*2^60']}** "
          f"=> K >= q23 = {a['q23']} (> 1.375e11).",
          f"- H23 Thm 27 alone (no computer proof) at 2^71: K >= {a['thm27_at_2^71_min_denominator']}.",
          f"- Eliahou-type bound at 2^71: K >= {a['eliahou_at_2^71_min_denominator']}.", ""]
    for r in a["next_level_beyond_q23"]:
        L.append(f"- next level beyond q23 via {r['bound']}: K >= {r['next_level']} needs X0 >= {r['X0_needed']}")
    L += ["", "SdW10 Lemma 10 (generalised Crandall) rows, n >= 20:", "",
          "| n | m range at 2^71 | q_n |", "|---|---|---|"]
    for r in a["sdw_lemma10_rows_at_2^71"]:
        L.append(f"| {r['n']} | {r['m_lo']}..{r['m_hi']} | {r['q_n']} |")
    L += ["", "## (b) m bound", "", "| m | K2(m) | H23 X0: stall K / proved | 2^71: stall K / proved | 2^71, K0=7e11 |",
          "|---|---|---|---|---|"]
    for r in b["per_m"]:
        h, n, n7 = r["H23_X0_best"], r["2^71_best"], r["2^71_best_K0=7e11"]
        L.append(f"| {r['m']} | {sig_up(r['K2'], 4)} | {sig_down(h['K_final'], 5)} / {h['proved']} | "
                 f"{sig_down(n['K_final'], 5)} / {n['proved']} | {sig_down(n7['K_final'], 5)} / {n7['proved']} |")
    L += ["", f"'largest' vs 'best' choice of m2 agree on every row: "
          f"{all(r['H23_X0_largest']['proved'] == r['H23_X0_best']['proved'] and r['2^71_largest']['proved'] == r['2^71_best']['proved'] for r in b['per_m'])}",
          f"", f"Largest M with every m <= M proved at 2^71: **{b['largest_m_proved_2^71']}**. "
          f"F2 (H23 X0 does not prove m = 92): **{b['F2_H23_X0_does_not_prove_92']}**.", "",
          "Smallest X0 = c*2^60 for which the same chain proves m:", "",
          "| m | c | log2 X0 | X0 / 2^71 | monotone spot-check |", "|---|---|---|---|---|"]
    for r in b["min_X0"]:
        L.append(f"| {r['m']} | {r['c']} | {r['log2X0']} | {r['factor_over_2_71']} | {r['monotone_spotcheck']} |")
    L += ["", "New per-m lower bounds on K at X0 = 2^71 from H23 Thm 21 only (m = 92..240):", "",
          "| m range | K >= | contiguous |", "|---|---|---|"]
    for r in OUT["new_table_2^71_thm21"]:
        L.append(f"| {r['m_min']}..{r['m_max']} | {r['K_lower']} ({sig_down(r['K_lower'], 4)}) | {r['contiguous']} |")
    L += ["", "## (d) Surviving (K, L) for 92 <= m <= 101 at X0 = 2^71 (K_lower <= K <= K2(m))", "",
          "| m | # candidates | smallest K | its L | its m2 | x_min < (SdW10 Cor 5) |", "|---|---|---|---|---|---|"]
    for r in OUT["d_candidates_2^71"]:
        cs = sorted(r["candidates"], key=lambda x: x["K"])
        c0 = cs[0] if cs else {}
        L.append(f"| {r['m']} | {r['n_candidates']} | {c0.get('K')} | {c0.get('L')} | {c0.get('m2')} | "
                 f"{c0.get('xmin_upper_SdW_Cor5')} (2^{c0.get('log2_xmin_upper')}) |")
    L += ["", "Full lists in update_x0.json (key d_candidates_2^71)."]
    L += ["", "## (c) Obstacle quantification", "", "```", json.dumps(c, indent=1, default=str), "```"]
    with open(os.path.join(HERE, "results", "update_x0.md"), "w") as f:
        f.write("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
