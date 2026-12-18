"""Stage 2, owner question 1: do the H23 Thm 23 eps values come from the PRE-corrigendum Thm 21?

Facts established by reading the three arXiv versions (v1 2022-01, v2, v3 2023-04) and the JIS
corrigendum:
  * The STATEMENT of Thm 21 (Thm 19 in v1) is literally the same in v1, v2 and v3:
      eps = (1/(3K log 2)) [ (97(m-m2)+73)/(54 X0) + 3/(2^v - 1) + 3(m2-1)/(2^v - 1)^delta ],
      v = (m2/m) K (delta-1)/(delta^m2 - 1),  with special cases m2 = m-1 (first term 3/X0)
      and m2 = m (first term 0).
  * The corrigendum repairs only the DERIVATION of T(n_{m-m2+1+l}) < 3/(2^v-1)^delta and
    re-obtains exactly that statement.  So "the pre-corrigendum formula" = the formula we used.
  * The only textual variant anywhere is the proof's last display, which has "+1" in place of
    "+73" (all three versions).
This script evaluates a grid of plausible formula / arithmetic conventions against BOTH printed
chains: v1/v2 (X0 = 512*2^60, m = 90, K0 = 1e17) and v3 (X0 = 704*2^60, m = 91, K0 = 7e11).

Run: python3 directions/A/f1_precorrigendum.py  -> results/f1_precorrigendum.{md,json}
"""
from __future__ import annotations

import itertools
import json
import os
import sys
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from dioph import h23_chain, mp, mpf, sig_down, sig_near, sig_up  # noqa: E402

CHAINS = {
    "v3 (X0=704*2^60, m=91)": dict(
        X0=704 * 2**60, m=91, K0=7 * 10**11, target=int(2.2e20),
        printed=[(47, "6.9e-32", "5.2e15"), (67, "5.1e-36", "3.97e17"), (77, "4.1e-38", "4.64e18"),
                 (82, "2.3e-39", "2.74e19"), (86, "2.3e-40", "7.76e19"), (88, "5.3e-41", "2.05e20"),
                 (91, "1.11e-43", "7.94e21")]),
    "v1/v2 (X0=512*2^60, m=90)": dict(
        X0=512 * 2**60, m=90, K0=10**17, target=int(1.3e20),
        printed=[(74, "2.5e-37", "4.6e18"), (82, "2.8e-39", "2.74e19"), (86, "2.6e-40", "7.7e19"),
                 (89, "3.9e-41", "2e20")]),
}


def eps_variant(m, m2, K, X0, *, delta, ln2, first_c, tail, vform, X0used):
    mp.dps = 60
    d = delta
    pref = 1 / (K * 3 * ln2)
    v = mpf(m2) / m * K * (d - 1) / (d**m2 - 1) if vform == "m2/m" else K * (d - 1) / (d**m2 - 1)
    if tail == "delta":
        t = 3 / (2**v - 1) + 3 * (m2 - 1) / (2**v - 1) ** d
    else:  # erroneous-derivation style: l-th later minimum bounded via delta^l
        t = 3 / (2**v - 1) + sum(3 / (2**v - 1) ** (d**l) for l in range(1, m2))
    if m2 == m:
        f = 0
    elif m2 == m - 1:
        f = mpf(3) / X0used
    else:
        f = (97 * (m - m2) + first_c) / (54 * mpf(X0used))
    return pref * (f + t)


def digits(s):
    return len(s.split("e")[0].replace(".", ""))


def matches(val, printed):
    n = digits(printed)
    return {"up": sig_up(val, n) == printed, "near": sig_near(val, n) == printed,
            "trunc": sig_down(val, n) == printed}


def main():
    mp.dps = 60
    D = mp.log(3) / mp.log(2)
    L2 = mp.log(2)
    knobs = dict(
        delta={"exact": D, "1.585": mpf("1.585"), "1.5849": mpf("1.5849"), "1.58496": mpf("1.58496")},
        ln2={"exact": L2, "0.6931": mpf("0.6931"), "0.693": mpf("0.693")},
        first_c={"+73 (statement)": 73, "+1 (proof display)": 1},
        tail={"(2^v-1)^delta": "delta", "sum (2^v-1)^(delta^l)": "deltal"},
        vform={"(m2/m) K ...": "m2/m", "K ... (no m2/m)": "K"},
        Kin={"exact q (our chain)": "exact", "as printed (truncated)": "printed"},
        X0used={"exact": "exact", "rounded (8.1e20 / 5.9e20)": "rounded"},
    )
    out = {"chains": {}, "best": {}}
    for cname, C in CHAINS.items():
        ours = h23_chain(C["m"], C["K0"], C["X0"], K_target=C["target"])
        Kin_exact = [r["K_in"] for r in ours]
        Kin_print = [C["K0"]] + [int(mpf(p[2])) for p in C["printed"][:-1]]
        rows = []
        names = list(knobs)
        for combo in itertools.product(*[list(knobs[k].items()) for k in names]):
            cfg = dict(zip(names, combo))
            per = []
            for i, (m2, ep, _) in enumerate(C["printed"]):
                K = Kin_exact[i] if cfg["Kin"][1] == "exact" else Kin_print[i]
                X0u = C["X0"] if cfg["X0used"][1] == "exact" else (mpf("8.1e20") if C["X0"] == 704 * 2**60 else mpf("5.9e20"))
                e = eps_variant(C["m"], m2, K, C["X0"], delta=cfg["delta"][1], ln2=cfg["ln2"][1],
                                first_c=cfg["first_c"][1], tail=cfg["tail"][1], vform=cfg["vform"][1],
                                X0used=X0u)
                mt = matches(e, ep)
                per.append(dict(step=i + 1, printed=ep, value=sig_near(e, 4), **mt))
            score = sum(1 for p in per if p["up"] or p["near"])
            score_any = sum(1 for p in per if p["up"] or p["near"] or p["trunc"])
            rows.append(dict(config={k: v[0] for k, v in cfg.items()}, score=score, score_any=score_any, steps=per))
        rows.sort(key=lambda r: (-r["score_any"], -r["score"]))
        out["chains"][cname] = dict(n_configs=len(rows), n_steps=len(C["printed"]),
                                    full_match_up_or_near=[r["config"] for r in rows if r["score"] == len(C["printed"])],
                                    full_match_any_rounding=[r["config"] for r in rows if r["score_any"] == len(C["printed"])],
                                    baseline=next(r for r in rows if r["config"] == {
                                        "delta": "exact", "ln2": "exact", "first_c": "+73 (statement)",
                                        "tail": "(2^v-1)^delta", "vform": "(m2/m) K ...",
                                        "Kin": "exact q (our chain)", "X0used": "exact"}),
                                    top=rows[:3])
        # step-7 specific: which v would be needed?
    # what K or v reproduces v3 step 7 (m2 = m = 91: no X0 term at all)
    mp.dps = 60
    K6 = h23_chain(91, 7 * 10**11, 704 * 2**60, K_target=int(2.2e20))[-1]["K_in"]
    target = mpf("1.11e-43")
    f = lambda v: (3 / (2**v - 1) + 270 / (2**v - 1) ** D) / (3 * K6 * L2) - target
    lo, hi = mpf(70), mpf(80)
    for _ in range(200):
        mid = (lo + hi) / 2
        if f(mid) > 0:
            lo = mid
        else:
            hi = mid
    v_ours = K6 * (D - 1) / (D**91 - 1)
    out["step7"] = dict(K_in=K6, v_formula=mp.nstr(v_ours, 8), v_needed_for_1_11e_43=mp.nstr(lo, 8),
                        ratio=mp.nstr(lo / v_ours, 8),
                        eps_range_for_printed_1_11=[mp.nstr(f(lo) + target, 4)],
                        note="m2 = m: eps depends only on K and v; no X0, no 97/54, no +73/+1, "
                             "no corrigendum-affected tail term matters at this size "
                             "(the (2^v-1)^delta term is ~1e-14 of the first).")
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    with open(os.path.join(HERE, "results", "f1_precorrigendum.json"), "w") as fo:
        json.dump(out, fo, indent=1, default=str)
    L = ["# F1 follow-up: pre-corrigendum formula vs printed H23 eps (generated; do not edit)", ""]
    for cname, c in out["chains"].items():
        b = c["baseline"]
        L += [f"## {cname}: {c['n_configs']} conventions tried", "",
              f"- configurations matching ALL {c['n_steps']} printed eps (round up or nearest): "
              f"{len(c['full_match_up_or_near'])}",
              f"- configurations matching ALL printed eps allowing truncation too: {len(c['full_match_any_rounding'])}",
              "", "Baseline (statement formula = pre- and post-corrigendum, exact arithmetic):", "",
              "| step | printed | formula | up | nearest | trunc |", "|---|---|---|---|---|---|"]
        for p in b["steps"]:
            L.append(f"| {p['step']} | {p['printed']} | {p['value']} | {p['up']} | {p['near']} | {p['trunc']} |")
        L += ["", "Best configurations:", ""]
        for r in c["top"]:
            L.append(f"- {r['config']}: {r['score']}/{c['n_steps']} (up/near), {r['score_any']}/{c['n_steps']} (any rounding)")
        L.append("")
    L += ["## v3 step 7 (m2 = m = 91)", "", "```", json.dumps(out["step7"], indent=1, default=str), "```"]
    with open(os.path.join(HERE, "results", "f1_precorrigendum.md"), "w") as fo:
        fo.write("\n".join(L) + "\n")
    for cname, c in out["chains"].items():
        print(cname, "full(up/near):", len(c["full_match_up_or_near"]), "full(any):", len(c["full_match_any_rounding"]),
              "best:", c["top"][0]["score"], c["top"][0]["score_any"], c["top"][0]["config"])
    print(out["step7"])


if __name__ == "__main__":
    main()
