# Results ledger

Maintained by the manager. Updated only when a PR is merged. Every agent reads this at the start
of every stage. One line per item; link to the report that supports it.

## Baseline (Stage 0, manager, 2026-12-17)

- `[VERIFIED NUMERICALLY]` Conventions (cycle equation, cumulative sums, m = #{e_i ≥ 2}, product
  identity) checked on all 115 control cycles and on the trivial cycle repeated 1–6 times.
  → `tests/test_core.py`
- `[VERIFIED NUMERICALLY up to 10^9]` Control set: all primitive cycles of T_d on positive odd
  integers with minimum < 10^9, for all odd |d| ≤ 100 with 3 ∤ d: 115 cycles across 46 values of d.
  The set did not change between search bounds 10^5, 10^7 and 10^9. → `controls/cycles.json`
- `[VERIFIED NUMERICALLY]` Two independent methods agree on small cycles: the C orbit search and
  a brute force over every parity vector via the cycle equation (d ∈ {1, −1, 5, −5, 7, 11},
  k ≤ 5–10). → `test_brute_force_matches_controls`
- `[VERIFIED NUMERICALLY]` d = 1, every parity vector with k ≤ 10: only the trivial cycle and its
  repetitions. (A pipeline check, not a result — far weaker than the known bounds.)
- `[PROVED]` (standard) d = 1, positive cycle ⇒ 3^k < 2^S ≤ 4^k, from 2^S = Π(3 + 1/n_i).
- `[INFERENCE]` K ≥ 1.375·10^11 odd elements, from Hercher 2023 (condition X0 ≥ 3·2^69) and
  Barina 2025 (X0 = 2^71). Not yet seen in print. To be confirmed by direction A.

## Survived (lemmas that passed the filter, the numerics and review)

_none yet_

## Killed (ideas that failed, and why — so nobody repeats them)

_none yet_

## Inconclusive

_none yet_
