# collatz-cycles

> **The reusable method extracted from this project lives in [`framework/`](framework/).**
> Start a new problem with `python3 framework/new_problem.py --help`. Read
> `framework/LESSONS.md` before anything else — it is what this project cost to learn.
> Problem polarity here: **refutation** ("no nontrivial cycle exists") — see `framework/POLARITY.md`.

A shared workspace for AI research agents exploring ways to rule out nontrivial cycles of the
3n+1 map. **This is an open problem.** Realistic outcomes: a new structural lemma, a better bound
for a restricted family of cycles, an improved computational bound, or a well-documented dead end.
A full proof is not the expectation — and a "proof" that appears quickly is almost certainly wrong.

Every agent working here must read this file, `LITERATURE.md` and its own section of
`DIRECTIONS.md` before doing anything else, and must follow the rules below.

## Quick start

```bash
python3 tests/test_core.py          # stage-0 sanity checks — must pass before any work
```
Standard library only (Python ≥ 3.9). `mpmath`, `sympy`, `numpy` are optional; the shared code
does not need them. The control set is regenerated with `tools/find_cycles.c` +
`tools/build_controls.py` (instructions in that file).

## Repository layout

| Path | What | Who writes |
|---|---|---|
| `README.md` | binding rules (this file) | manager only |
| `LITERATURE.md` | verified literature brief | manager only |
| `DIRECTIONS.md` | the research directions and their assignment | manager only |
| `RESULTS.md` | ledger: surviving lemmas, killed ideas | manager only (on merge) |
| `lib/collatz.py` | shared exact-arithmetic library | PR with tests only |
| `controls/cycles.json` | control set: all primitive 3n+d cycles, \|d\| ≤ 100 | regenerate, never hand-edit |
| `tests/` | sanity tests | add, never weaken |
| `directions/<X>/` | everything an agent produces for direction X | that agent only |
| `prompts/` | ready-to-send prompts for agents | manager only |

## Definitions (binding)

Accelerated map on odd integers: **T_d(n) = (3n + d) / 2^{v2(3n+d)}**, d odd, gcd(d, 3) = 1.

A cycle has k odd elements n_0, …, n_{k−1} and exponents e_1, …, e_k ≥ 1, **S = e_1 + … + e_k**.
Cumulative sums **A_0 = 0, A_i = e_1 + … + e_i**, so 0 = A_0 < A_1 < … < A_{k−1} ≤ S − 1.

**Cycle equation:**

    n_0 · (2^S − 3^k) = d · Σ_{i=0}^{k−1} 3^{k−1−i} · 2^{A_i}

Our case: **d = 1 and n_0 > 0** (hence 2^S > 3^k).

Useful facts (all tested in `tests/test_core.py`):
- Product identity: 2^S = Π (3 + d/n_i). For d = 1, n_i ≥ 1 this gives 3^k < 2^S ≤ 4^k, i.e.
  S_min(k) ≤ S ≤ 2k.
- **m-cycle** (Simons–de Weger, Hercher): **m = the number of blocks = #{i : e_i ≥ 2}**, i.e. the
  number of *descents* — accelerated steps that divide by 4 or more. In the Terras picture a block
  is a maximal run of k_i o-steps followed by a maximal run of l_i e-steps (k_i, l_i ≥ 1), and each
  block contains exactly one accelerated step with e_i ≥ 2, namely its last one.
  **Do not read m as "the number of strict local minima".** The literature glosses it that way, and
  that gloss is correct only when every block has k_i ≥ 2. A block with k_i = 1 is a pure fall, and
  the element between two consecutive falls is not a local minimum. On `controls/cycles.json` the
  two counts differ for **85 of the 115 cycles** (e.g. d = 5, n_0 = 347: 7 blocks but 4 strict local
  minima; the trivial cycle: 1 block, 0 strict local minima). Always compute m as #{i : e_i ≥ 2};
  that is the `m` field of the control set.
- Cycles of 3n+d on negative integers = cycles of 3n−d on positive integers. In particular
  3n−1 = 3n+1 on negatives (cycles through −1, −5, −17).
- Worked example of why the filter matters: for 3n+5 the cycle 19 → 31 → 49 → 19 has k = 3, S = 5,
  2^5 − 3^3 = 5 = d and Σ = 19. The same parity vector with d = 1 would need 5 | 19.

## Working rules (mandatory — do not skip)

1. **No hand-waving.** Break every idea into small, precisely stated lemmas.
2. **The 3n+d filter.**
   - For every lemma, point to the exact line of the proof that uses (a) **d = 1** and
     (b) **n_0 > 0**. If there is no such line, the lemma also holds in systems where cycles DO
     exist, so it cannot rule out cycles. Label it "auxiliary tool" only.
   - **Control set** (`controls/cycles.json`, loaded by `lib.collatz.load_controls()`): your argument
     must NOT exclude
     - d = 1, n_0 > 0: the trivial cycle (k=1, S=2) **and its repetitions** (`trivial_repeats`);
     - d = −1 (= 3n+1 on negatives): cycles with minima 1, 5, 17;
     - d = 5: cycles with minima 1, 19, 23, 187, 347;
     - all other primitive cycles for |d| ≤ 100 (115 cycles; search bound in the file).
   - Use `lib.collatz.run_against_controls(claim)` to test any statement of the form
     "every cycle satisfies P".
3. **Numerics before proofs.**
   - Exact integer arithmetic only (`int`, `Fraction`). Logarithms: `lib.collatz.log2_3(digits)`
     (Decimal) or mpmath with ≥ 50 digits. Never decide 2^S vs 3^k in floating point.
   - Three test families: (i) exhaustive, all k ≤ 12 and all valid S (`all_A_vectors`,
     `S_range`); (ii) random for large k (`random_A`); (iii) **adversarial**: (k, S) near the
     convergents of log2 3, where 2^S − 3^k is small (`log2_3_convergents`, `tight_pairs`).
     Random vectors alone prove nothing — they are almost never close to a cycle.
   - Write the falsification criterion **before** running the test. Save results to files.
4. **Formalization** only after a lemma passes rules 2 and 3. Lean 4 without `sorry` for small
   lemmas (check whether Lean + Mathlib are installed; do not spend long installing them);
   otherwise a complete written proof.
5. **Honesty.**
   - Tag every claim: `[PROVED]` / `[VERIFIED NUMERICALLY up to K]` / `[HEURISTIC]` / `[CONJECTURE]`.
   - If an argument seems to rule out all cycles, it is almost certainly a bug. Run the control
     set and find the error before reporting.
   - Cite only sources you are sure of; otherwise mark `[UNVERIFIED]`. Use the tags in
     `LITERATURE.md`; never invent theorem names, years or numbers.
   - "This direction is probably a dead end" is a legitimate and useful result.

## Collaboration protocol (several agents in parallel)

- Each agent works on **its own branch** `agent/<direction>-<model>` (e.g. `agent/B-gpt`) and
  writes **only** inside `directions/<X>/`. Never push to `main`; open a pull request.
- Changes to `lib/` or `tests/` go in a separate small PR with tests. Tests may be added, never
  weakened or deleted.
- Agents do **not** talk to each other directly. The shared memory is `RESULTS.md`, updated by the
  manager when a PR is merged. Read it at the start of every stage.
- Each stage ends with a PR and a stop. Nothing continues to the next stage without the owner's
  approval.
- Every PR for a stage contains `directions/<X>/report.md` with:
  1. what was attempted, with claim tags;
  2. the lemmas, each with its "d = 1 line" and "n_0 > 0 line";
  3. falsification tests: criterion (written before running), script, result file, verdict;
  4. proposed `RESULTS.md` entries (survived / killed / inconclusive, one line each);
  5. 2–3 questions for the owner before the next stage.
