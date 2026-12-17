"""Build controls/cycles.json from the raw output of tools/find_cycles.c.

Usage:
  gcc -O3 -march=native -o find_cycles tools/find_cycles.c
  ./find_cycles 100 1000000000 > raw.txt
  python3 tools/build_controls.py raw.txt 1000000000 > controls/cycles.json

Every cycle is re-derived in exact arithmetic from its minimal element and checked against the
cycle equation and the product identity before it is written.
"""
import json
import sys
from math import gcd
import os

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lib.collatz import (cumulative, cycle_from, check_equation, product_identity,  # noqa: E402
                         m_blocks, rotate_to_min)


def main(raw_path: str, bound: int) -> None:
    seen = set()
    with open(raw_path) as f:
        for line in f:
            d, n, k, S = map(int, line.split())
            seen.add((d, n))
    cycles = []
    for d, n in sorted(seen, key=lambda t: (abs(t[0]), -t[0], t[1])):
        if gcd(n, abs(d)) != 1:
            continue  # non-primitive: a scaled copy of a cycle of 3n + d/g
        elems, exps = rotate_to_min(*cycle_from(n, d))
        assert elems[0] == n
        A, S = cumulative(exps)
        k = len(exps)
        assert check_equation(n, exps, d), (d, n)
        assert product_identity(elems, S, d), (d, n)
        if d == 1:
            note = "TARGET SYSTEM: the trivial cycle 1 -> 4 -> 2 -> 1. Must never be excluded."
        elif d == -1:
            note = f"= cycle of 3n+1 on NEGATIVE integers through {-n}. Excluded only by using n_0 > 0."
        else:
            note = f"3n{d:+d}; equivalently 3n{-d:+d} on negative integers through {-n}."
        cycles.append({
            "d": d, "n0": n, "k": k, "S": S, "m": m_blocks(exps),
            "exps": exps, "A": A,
            "elements": elems if k <= 60 else None,
            "note": note,
        })
    trivial_repeats = []
    for r in range(1, 7):
        exps = [2] * r
        A, S = cumulative(exps)
        trivial_repeats.append({"d": 1, "n0": 1, "k": r, "S": S, "m": r, "exps": exps, "A": A,
                                "elements": [1] * r,
                                "note": f"trivial cycle traversed {r} times: a valid solution of the "
                                        "cycle equation that any parity-vector lemma must allow"})
    out = {
        "description": ("All primitive cycles (gcd(n0, d) = 1) of T_d(n) = (3n+d)/2^v2(3n+d) on POSITIVE "
                        "odd integers, for all odd d with |d| <= 100 and gcd(d, 3) = 1, whose smallest "
                        f"element is below {bound}. Negative cycles of 3n+d appear as positive cycles "
                        "of 3n-d. Every entry is verified in exact arithmetic against the cycle "
                        "equation and the product identity 2^S = prod(3 + d/n_i)."),
        "search_bound": bound,
        "convention": "n0 = smallest element; exps start at n0; A = cumulative sums; m = #{e_i >= 2}",
        "cycles": cycles,
        "trivial_repeats": trivial_repeats,
    }
    json.dump(out, sys.stdout, indent=1)


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]))
