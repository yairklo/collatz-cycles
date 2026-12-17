"""Stage 1, step 2: reproduce published numbers of SdW10 and H23 with the pipeline in dioph.py.

Run:  python3 directions/A/reproduce.py      (needs mpmath; ~10 s)
Writes results/reproduce.json and results/reproduce.md.
Criterion (fixed before running): falsification.md, section F1.
"""
from __future__ import annotations

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from dioph import (delta_cf, delta_convergents, eps_eliahou, eps_thm27, h23_chain,  # noqa: E402
                   lemma10_K_lower, min_denominator_above_delta, mp, mpf, sdw_b, sdw_cm,
                   sdw_J2K2, sdw_K1, sdw_K2, sdw_lemma10_rows, sdw_nA, sig_down, sig_near, sig_up)

ROWS: list[dict] = []
EPS_NOTES = {
    3: "printed eps is 3.6% ABOVE the Thm 21 formula (weaker, still valid); same K results",
    6: "printed eps is 2.9% ABOVE the Thm 21 formula (weaker, still valid); same K results",
    7: "printed eps is 10% BELOW the Thm 21 formula (m2 = m case, no X0 term); not reproduced by "
       "truncated-K, '+1'-typo or tail-only variants (see eps_variants in results); "
       "the resulting K (smallest denominator) is identical for both values",
}


def check(item, published, ours_down=None, ours_up=None, ours_near=None, exact=None, gating=True,
          note=""):
    """Record a comparison. 'exact' for integers; otherwise a value is a match if the directed
    rounding OR nearest rounding equals the printed value (nearest is flagged)."""
    if exact is not None:
        ok, how = (str(exact) == str(published)), "exact"
        ours = str(exact)
    else:
        directed = ours_down if ours_down is not None else ours_up
        if directed == published:
            ok, how = True, "directed"
        elif ours_near == published:
            ok, how = True, "nearest (flagged)"
        else:
            ok, how = False, "MISMATCH"
        ours = f"{directed} (nearest {ours_near})"
    ROWS.append(dict(item=item, published=str(published), ours=ours, ok=ok, how=how, gating=gating,
                     note=note))


def main():
    # ---------------------------------------------------------------- SdW10, X0 = 5 * 2^60
    X0 = 5 * 2**60
    cf = delta_cf(16)
    check("SdW10 CF of delta (16 terms)", "[1, 1, 1, 2, 2, 3, 1, 5, 2, 23, 2, 2, 1, 1, 55, 1]",
          exact=list(cf))
    conv = delta_convergents(80)
    for n, v in ((19, 397573379), (20, 6189245291), (21, 6586818670)):
        check(f"SdW10 Cor 2: q{n}", v, exact=conv[n][1])
    check("SdW10 b", "0.64576", ours_down=f"{float(mp.floor(sdw_b(X0) * 10**5) / 10**5):.5f}")
    check("SdW10 c_2", "0.76479", ours_down=f"{float(mp.floor(sdw_cm(2, X0) * 10**5) / 10**5):.5f}")
    check("SdW10 c_m < 0.30577 for m >= 30", "True",
          exact=str(all(sdw_cm(m, X0) < mpf("0.30577") for m in range(30, 400))))

    cor11 = [  # (n, m_lo, m_hi, printed q_n lower bound)
        (34, 1, 6, "2.6711e17"), (33, 7, 10, "1.3044e17"), (32, 11, 29, "6.2345e15"),
        (31, 30, 333, "5.7509e15"), (30, 334, 640, "4.8361e14"), (29, 641, 4367, "4.3116e14"),
        (28, 4368, 8262, "5.2449e13"), (27, 8263, 62412, "1.1571e13"),
        (26, 62413, 225312, "6.1624e12"), (25, 225313, 345300, "5.4093e12"),
        (24, 345301, 648401, "7.5311e11"), (23, 648402, 4486354, "1.3752e11"),
        (22, 4486355, 19683486, "6.5470e10"), (21, 19683487, 55451899, "6.5868e9"),
        (20, 55451900, 312750582, "6.1892e9")]
    rows = {r[0]: r for r in sdw_lemma10_rows(X0)}
    for n, lo, hi, qs in cor11:
        r = rows.get(n)
        check(f"SdW10 Cor 11 row n={n}: m-range", f"{lo}..{hi}", exact=f"{r[1]}..{r[2]}" if r else None)
        check(f"SdW10 Cor 11 row n={n}: q_n >", qs, ours_down=sig_down(conv[n][1], 5),
              ours_near=sig_near(conv[n][1], 5))

    d = mp.log(3) / mp.log(2)
    k1tab = {2: ("61.456", "3.0877e2"), 10: ("35.843", "3.5858e4"), 63: ("19.158", "4.8181e15"),
             64: ("19.102", "7.7350e15"), 100: ("17.798", "1.7876e23"), 511: ("15.739", "1.3035e106"),
             512: ("15.738", "2.0698e106"), 1000: ("15.453", "1.6144e204")}
    for m, (k1s, K1s) in k1tab.items():
        K1 = sdw_K1(m, X0)
        check(f"SdW10 Lemma 14: K1({m}) <", K1s, ours_up=sig_up(K1, 5), ours_near=sig_near(K1, 5))
        k1 = K1 / (m * d**m)
        k1f = f"{float(mp.ceil(k1 * 1000) / 1000):.3f}"
        k1n = f"{float(mp.nint(k1 * 1000) / 1000):.3f}"
        check(f"SdW10 Lemma 14: k1({m}) <", k1s, ours_up=k1f, ours_near=k1n)

    nAtab = [(64, 511, 218, 55, "1.3133e106"), (512, 551, 230, 100, "1.7807e114"),
             (552, 816, 330, 964, "2.6341e167"), (817, 1340, 528, 2436, "2.3119e272")]
    conv700 = delta_convergents(700)
    for lo, hi, n, A, qs in nAtab:
        got = {sdw_nA(m, X0) for m in (lo, hi)}
        check(f"SdW10 n(m),A(m) for m={lo}..{hi} (endpoints)", f"{{({n}, {A})}}", exact=str(got))
        nm = sdw_nA(hi, X0)[0]
        check(f"SdW10 q_(n(m)-1) for m={lo}..{hi} >", qs, ours_down=sig_down(conv700[nm - 1][1], 5),
              ours_near=sig_near(conv700[nm - 1][1], 5))
        if lo > 64:
            check(f"SdW10 n(m) changes exactly at m={lo}", "True",
                  exact=str(sdw_nA(lo - 1, X0) != sdw_nA(lo, X0)))

    jk = {64: ("1.4664", "5.9379e14", "1.5988", "6.4742e14"), 67: ("1.4547", "2.4553e15", "1.5810", "2.6686e15"),
          68: ("1.4510", "3.9396e15", "1.5754", "4.2776e15"), 90: ("1.3881", "1.2542e20", "1.4817", "1.3388e20"),
          91: ("1.3859", "2.0068e20", "1.4784", "2.1408e20"), 100: ("1.3677", "1.3737e22", "1.4518", "1.4582e22")}
    for m, (j2s, J2s, k2s, K2s) in jk.items():
        n, A = sdw_nA(m, X0)
        J2 = sdw_J2K2(m, X0, 2)
        K2 = sdw_J2K2(m, X0, A + 2)
        md = m * d**m
        f4 = lambda x: f"{float(mp.ceil(x * 10**4) / 10**4):.4f}"
        f4n = lambda x: f"{float(mp.nint(x * 10**4) / 10**4):.4f}"
        check(f"SdW10 Lemma 16 table: j2({m}) <", j2s, ours_up=f4(J2 / md), ours_near=f4n(J2 / md))
        check(f"SdW10 Lemma 16 table: J2({m}) <", J2s, ours_up=sig_up(J2, 5), ours_near=sig_near(J2, 5))
        check(f"SdW10 Lemma 16 table: k2({m}) <", k2s, ours_up=f4(K2 / md), ours_near=f4n(K2 / md))
        note = ""
        if m == 64:
            alt = mpf(k2s) * md
            note = (f"printed k2 x m delta^m = {mp.nstr(alt, 8)} -> 6.4742e14 when rounded to nearest: "
                    "SdW10 evidently computed K2 from the rounded-up k2. Our direct value is 6.47410e14.")
        check(f"SdW10 Lemma 16 table: K2({m}) <", K2s, ours_up=sig_up(K2, 5), ours_near=sig_near(K2, 5),
              note=note)

    def largest_m(up):
        M = 0
        for m in range(2, 300):
            if up(m) < lemma10_K_lower(m, X0):
                M = m
            else:
                break
        return M
    check("SdW10 Lemma 15: no m-cycles for m <=", 63, exact=largest_m(lambda m: sdw_K1(m, X0)))
    check("SdW10 Lemma 17: no m-cycles for m <=", 68,
          exact=largest_m(lambda m: sdw_K2(m, X0) if m >= 64 else sdw_K1(m, X0)))
    check("SdW10 Thm 3(d): K2(m) < 1.4784 m delta^m for 91 <= m <= 130 (spot range)", "True",
          exact=str(all(sdw_K2(m, X0) < mpf("1.4784") * m * d**m for m in range(91, 131))), gating=False)

    # ---------------------------------------------------------------- H23, X0 = 704 * 2^60
    XH = 704 * 2**60
    chain = h23_chain(91, 7 * 10**11, XH, K_target=int(mpf("2.2e20")))
    pub = [(47, "6.9e-32", "5.2e15"), (67, "5.1e-36", "3.97e17"), (77, "4.1e-38", "4.64e18"),
           (82, "2.3e-39", "2.74e19"), (86, "2.3e-40", "7.76e19"), (88, "5.3e-41", "2.05e20"),
           (91, "1.11e-43", "7.94e21")]
    chain_out = []
    for i, ((m2p, ep, Kp), row) in enumerate(zip(pub, chain)):
        check(f"H23 Thm 23 step {i+1}: m2", m2p, exact=row["m2"])
        sd = len(ep.split("e")[0].replace(".", ""))
        check(f"H23 Thm 23 step {i+1}: eps <", ep, ours_up=sig_up(row["eps_hi"], sd),
              ours_near=sig_near(row["eps_hi"], sd), note=EPS_NOTES.get(i + 1, ""))
        sk = len(Kp.split("e")[0].replace(".", ""))
        check(f"H23 Thm 23 step {i+1}: K >", Kp, ours_down=sig_down(row["K_out"], sk),
              ours_near=sig_near(row["K_out"], sk))
        chain_out.append(dict(m2=row["m2"], eps_hi=float(row["eps_hi"]), K_in=row["K_in"], K_out=row["K_out"]))
    check("H23 Thm 23: chain length", 7, exact=len(chain))
    # variants tried to explain the eps mismatches (diagnostic only, not a criterion)
    from dioph import iv, iv_bounds, h23_eps_thm21
    truncK = [7 * 10**11, int(5.2e15), int(3.97e17), int(4.64e18), int(2.74e19), int(7.76e19), int(2.05e20)]
    variants = []
    for i, row in enumerate(chain):
        m2, K = row["m2"], row["K_in"]
        iv.dps = 60
        dd = iv.log(iv.mpf(3)) / iv.log(iv.mpf(2))
        l2 = iv.log(iv.mpf(2))
        v = iv.mpf(m2) / 91 * K * (dd - 1) / (dd**m2 - 1)
        tail = 3 / (iv.mpf(2)**v - 1) + 3 * (m2 - 1) / (iv.mpf(2)**v - 1)**dd
        first_plus1 = (97 * (91 - m2) + 1) / (54 * iv.mpf(XH)) if m2 < 90 else iv.mpf(0)
        variants.append(dict(step=i + 1, published=pub[i][1],
                             formula=sig_near(row["eps_hi"], 3),
                             truncated_K_input=sig_near(iv_bounds(h23_eps_thm21(91, m2, truncK[i], XH))[1], 3),
                             proof_typo_plus1=sig_near(iv_bounds(1 / (K * 3 * l2) * (first_plus1 + tail))[1], 3),
                             tail_only=sig_near(iv_bounds(1 / (K * 3 * l2) * tail)[1], 3)))
    check("H23 Thm 23: final K exceeds SdW upper bound 2.2e20 (and K2(91))", "True",
          exact=str(chain[-1]["K_out"] > sdw_K2(91, XH) and chain[-1]["K_out"] > 2.2e20))

    q23 = conv[23][1]

    def min_c(f):
        lo, hi = 1, 10**6
        while lo < hi:
            mid = (lo + hi) // 2
            if min_denominator_above_delta(f(mid * 2**60)) >= q23:
                hi = mid
            else:
                lo = mid + 1
        return lo
    cE, cT = min_c(eps_eliahou), min_c(eps_thm27)
    check("H23 Remark 28: X0 needed (Eliahou bound) = c*2^60, c", 3781, exact=cE)
    check("H23 Remark 28: X0 needed (Thm 27) = c*2^60, c", 2836, exact=cT)
    check("H23 Remark 28: eps 1/(3 log2 X0) at 3781*2^60", "1.1032e-22",
          ours_up=sig_up(eps_eliahou(3781 * 2**60), 5), ours_near=sig_near(eps_eliahou(3781 * 2**60), 5))

    # ---------------------------------------------------------------- H23 Table 1 (secondary)
    # first two lines "follow from Theorem 21": m <= 98 -> K > 7.76e19 ; m <= 117 -> K > 2.74e19
    def stall(m):
        r = h23_chain(m, 7 * 10**11, XH, K_target=None)
        return max(x["K_out"] for x in r)
    s98, s99, s117, s118 = stall(98), stall(99), stall(117), stall(118)
    check("H23 Table 1: m <= 98 -> K >", "7.76e19", ours_down=sig_down(s98, 3), ours_near=sig_near(s98, 3),
          gating=False)
    check("H23 Table 1: the 7.76e19 level ends at m = 98", "True", exact=str(s99 < s98), gating=False)
    check("H23 Table 1: m <= 117 -> K >", "2.74e19", ours_down=sig_down(s117, 3),
          ours_near=sig_near(s117, 3), gating=False)
    check("H23 Table 1: the 2.74e19 level ends at m = 117", "True", exact=str(s118 < s117), gating=False)

    # ---------------------------------------------------------------- output
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    globals()["VARIANTS"] = variants
    g = [r for r in ROWS if r["gating"]]
    summary = dict(total=len(ROWS), gating=len(g), gating_ok=sum(r["ok"] for r in g),
                   gating_failed=[r["item"] for r in g if not r["ok"]],
                   nongating_failed=[r["item"] for r in ROWS if not r["gating"] and not r["ok"]],
                   flagged_nearest=[r["item"] for r in ROWS if r["how"].startswith("nearest")])
    with open(os.path.join(HERE, "results", "reproduce.json"), "w") as f:
        json.dump(dict(summary=summary, rows=ROWS, h23_chain=chain_out, eps_variants=variants), f, indent=1,
                  default=str)
    with open(os.path.join(HERE, "results", "reproduce.md"), "w") as f:
        f.write("# Reproduction of published numbers (generated by reproduce.py; do not edit)\n\n")
        f.write(f"Gating items: {summary['gating_ok']}/{summary['gating']} match. "
                f"Failed gating: {summary['gating_failed']}. Failed secondary: {summary['nongating_failed']}.\n\n")
        f.write("| item | published | ours | match | gating | note |\n|---|---|---|---|---|---|\n")
        for r in ROWS:
            f.write(f"| {r['item']} | {r['published']} | {r['ours']} | {r['how']} | "
                    f"{'yes' if r['gating'] else 'no'} | {r['note']} |\n")
        f.write("\n## eps variants tried for the H23 chain (diagnostic)\n\n| step | published | formula | truncated-K input | '+1' typo | tail only |\n|---|---|---|---|---|---|\n")
        for v in variants:
            f.write(f"| {v['step']} | {v['published']} | {v['formula']} | {v['truncated_K_input']} | "
                    f"{v['proof_typo_plus1']} | {v['tail_only']} |\n")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
