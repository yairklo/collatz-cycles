# Direction L — Stage 1 report: Lean 4 infrastructure

**Result in one line:** all five Stage-1 tasks are formalized in Lean 4 without `sorry` or new
axioms, and checked on all 115 control cycles plus the 6 trivial-cycle repetitions. Lean
core only, no Mathlib.

Everything lives in `directions/L/`. Lean project: `directions/L/lean/` (toolchain
`leanprover/lean4:v4.37.0`, no dependencies). To rebuild:

```bash
cd directions/L/lean && lake build
```

## 0. Environment and deviations (read first)

- `python3 tests/test_core.py`: **all 8 tests passed; 115 control cycles** (run before any work).
- Lean was not installed. I installed elan. The toolchain host `release.lean-lang.org` is blocked
  by the sandbox network, so I downloaded the same v4.37.0 release tarball from GitHub releases
  and linked it with `elan toolchain link`. This took about 5 minutes.
- **Mathlib is not used.** Its binary cache host (`cache.mathlib.org`) is blocked from the build
  machine. Building Mathlib from source on 4 cores would take hours, which README rule 4 forbids
  ("do not spend long installing them"). Lean core v4.37.0 has everything Stage 1 needs: `Int`,
  `Rat`, `omega`, `grind` (ring and field normalization) and `exact_mod_cast`. Finite sums and
  products are a small self-contained `psum`/`pprod` (`Basic.lean`), not `Finset.sum`/`Finset.prod`.
  The library still imports into any Mathlib project. Bridging `pprod` to `Finset.prod` would be a
  one-lemma addition (see question 1).
- **Branch:** the prompt asks for `agent/l-<model name>`. This session may push only to its
  assigned branch `claude/vigilant-bardeen-bizhga`, and its rules forbid model identifiers in
  pushed artifacts. The work is therefore on `claude/vigilant-bardeen-bizhga`. The manager can
  rename the branch on merge if the naming convention matters.

## 1. What was attempted (with claim tags)

| Task (DIRECTIONS §L) | Lean name | File | Tag |
|---|---|---|---|
| 1. `T_d` on odd integers; cycle with exponents | `v2`, `T`, `Cycle d`, `A`, `S`, `sigma` | `Basic.lean`, `Cycle.lean` | definitions |
| 1'. the cycle's step relation is exactly `n_{i+1} = T_d(n_i)`, `e_i = v2(3n_i+d)` | `T_spec`, `step_iff_T`, `Cycle.step_eq_T` | `Basic.lean:155–181`, `Cycle.lean:49` | `[PROVED]` (Lean, no sorry) |
| 1''. exponents ≥ 1 when d is odd | `Cycle.e_pos` | `Cycle.lean:55` | `[PROVED]` (Lean) |
| 2. cycle equation `n₀(2^S − 3^k) = dΣ`, any d | `Cycle.cycle_equation` | `Cycle.lean:91` | `[PROVED]` (Lean) |
| 3. product identity, over ℤ: `2^S ∏nᵢ = ∏(3nᵢ+d)` | `Cycle.product_identity_int` | `Cycle.lean:111` | `[PROVED]` (Lean) |
| 3. product identity, over ℚ: `2^S = ∏(3 + d/nᵢ)` | `Cycle.product_identity` | `Cycle.lean:134` | `[PROVED]` (Lean) |
| 4. d = 1, n₀ > 0 ⇒ every nᵢ > 0 | `Cycle.pos_all` | `D1.lean:15` | `[PROVED]` (Lean) |
| 4. d = 1, n₀ > 0 ⇒ `3^k < 2^S ≤ 4^k` | `Cycle.bounds_int` | `D1.lean:25` | `[PROVED]` (Lean) |
| 4. d = 1, n₀ > 0 ⇒ `S ≤ 2k` and `3^k < 2^S` (ℕ) | `Cycle.S_le_two_k`, `Cycle.three_pow_lt_two_pow` | `D1.lean:47,57` | `[PROVED]` (Lean) |
| 5. trivial cycle satisfies the equation, by `decide` | `trivial_equation_decide`, `trivial_cycle_equation_decide` | `Examples.lean` | `[PROVED]` (Lean, `decide`) |
| all general theorems instantiated on 115 controls and 6 trivial repeats | `Controls.ctrl0 … ctrl114`, `triv0 … triv5` | `Controls.lean` (generated) | `[VERIFIED NUMERICALLY]` on all 121 cycles, kernel-checked |

None of this is new mathematics. Tasks 2–4 are standard facts already listed in README.md and
RESULTS.md (Stage-0 baseline). The contribution is that they are now machine-checked against one
shared set of definitions that later stages can import.

**Design notes** (relevant to anyone building on this):

- `Cycle d` stores integer elements of either sign. Sign is never part of the definition, only a
  hypothesis of the theorems that need it. The d = −1 controls and the d = 1 cycles on negative
  integers are therefore valid `Cycle` values, which is what makes the filter checks below
  possible.
- Indexing is 0-based. `e i` is the exponent of the step `n i ↦ n (i+1)` (README's `e_{i+1}`), and
  `A j = e 0 + … + e (j−1)`. This matches `lib/collatz.py`. `Controls.lean` checks that Lean's S
  and Σ equal the Python values on all 121 cycles.
- Primitivity and minimality of the period are not required. Repetitions such as `triv1 … triv5`
  are valid cycles, as README requires.

## 2. Lemmas with their "d = 1 line" and "n₀ > 0 line"

| Lemma | d = 1 line | n₀ > 0 line | Status |
|---|---|---|---|
| `v2_decomp`, `v2_eq_of_odd`, `T_spec`, `step_iff_T`, `step_eq_T`, `e_pos` | none | none | **auxiliary tool** (holds for every d and both signs) |
| `cycle_equation` (Task 2), `path_equation` | none | none | **auxiliary tool**: holds for all 115 controls (checked) |
| `product_identity_int`, `product_identity` (Task 3) | none | none | **auxiliary tool**: holds for all 115 controls (checked) |
| `pos_all` | `D1.lean:20–21` (`3nᵢ + 1 > 0`, uses d ≥ 0) | `D1.lean:16` (`h0`) | uses both |
| `bounds_int`, `S_le_two_k`, `three_pow_lt_two_pow` (Task 4) | `D1.lean:33` (`3nᵢ < 3nᵢ + 1`, uses d > 0) and `D1.lean:37` (`3nᵢ + 1 ≤ 4nᵢ`, uses d ≤ nᵢ) | through `pos_all` (`D1.lean:27`) | uses both |

The hypotheses are genuinely needed. `Examples.lean` shows by `decide` that each Task-4
conclusion is false for a cycle that drops one of them:

- d = −1, n₀ = 1 (`filter_d_neg1`) and d = −1, n₀ = 5 (`filter_d_neg1_5`): `3^k < 2^S` fails.
- d = 5, n₀ = 1 (`filter_d5`): `S ≤ 2k` fails (S = 3, k = 1).
- d = 1 on the negative cycles through −1 and −5 (`filter_n0_neg`, `filter_n0_neg5`): `3^k < 2^S`
  fails.

Task 4 does **not** rule out any cycle. The trivial cycle and all its repetitions satisfy it, and
`Controls.lean` applies it to `triv0 … triv5`. It is a size bound, the kind of argument
LITERATURE §4 lists as unable to exclude cycles on its own.

## 3. Falsification tests

**Criterion** (`directions/L/falsification_criterion.md`). It was committed alone, before any
Lean source (commit `6a8afa3`). The formalization counts as falsified if any of the following
holds:

1. `lake build` fails or reports `sorry`.
2. A `sorry`, `admit`, `native_decide`, `axiom`, `implemented_by` or `extern` appears in the
   sources.
3. `#print axioms` lists anything beyond `propext`, `Classical.choice` and `Quot.sound`.
4. Some control cycle or trivial repeat cannot be packaged as a `Cycle d`, or its Lean S or Σ
   differs from Python's, or a theorem cannot be applied to it.
5. A d = 1 theorem can be applied without `d = 1` or `n₀ > 0`.
6. The trivial cycle fails the equation by `decide`.

| # | Script / command | Result file | Verdict |
|---|---|---|---|
| 1 | `cd directions/L/lean && rm -rf .lake/build && lake build` | `results/lake_build.log` (exit 0, 15 jobs, 0 warnings) | **pass** |
| 2 | `grep -rnE "sorry\|admit\|native_decide\|^axiom\|implemented_by\|@\[extern"` | `results/forbidden_grep.log` (no matches) | **pass** |
| 3 | `lake env lean CheckAxioms.lean` | `results/axioms.log`: main theorems use `[propext, Classical.choice, Quot.sound]`, the `decide` checks use `[propext, Classical.choice]` | **pass** |
| 4 | `python3 directions/L/gen_controls.py` → `Controls.lean`, then `lake build` | `results/gen_controls.log` (121 cycles, 114 with d ≠ 1, Python exact-integer checks OK); build OK | **pass** |
| 5 | `Examples.lean`: `filter_d_neg1`, `filter_d_neg1_5`, `filter_d5`, `filter_n0_neg`, `filter_n0_neg5` | build log | **pass** (each conclusion is false without the hypothesis) |
| 6 | `Examples.lean`: `trivial_equation_decide`, `trivial_cycle_equation_decide` | build log | **pass** |

**Mutation check of the test harness.** I changed Σ of `ctrl101` (d = 85, k = 56, S = 100) by +2,
and the exponent of `ctrl1` (d = −1, n₀ = 1) from 1 to 2. The build failed at exactly those
`decide` and `cycle_equation` lines, and the file was then restored. This confirms the control
checks are not vacuous.

## 4. Proposed RESULTS.md entries

- **Survived** `[PROVED]` (Lean 4 core, no sorry, standard axioms only). Definitions of `T_d` and
  `Cycle d`; the cycle equation and product identity (ℤ and ℚ) for every d; d = 1, n₀ > 0 ⇒
  3^k < 2^S ≤ 4^k and S ≤ 2k. Auxiliary tools, except Task 4, which uses d = 1 and n₀ > 0.
  → `directions/L/report.md`
- **Survived** `[VERIFIED NUMERICALLY]`. All 115 control cycles and 6 trivial repeats are
  kernel-checked as `Cycle d`; Lean's S and Σ match `lib/collatz.py` on all 121.
  → `directions/L/lean/CollatzCycles/Controls.lean`
- **Inconclusive / infrastructure note.** Mathlib is unavailable in this sandbox
  (`cache.mathlib.org` blocked). The library is Lean-core-only, toolchain v4.37.0.

## 5. Questions for the owner before Stage 2

1. **Mathlib.** Should Stage 2 depend on Mathlib? It would need `cache.mathlib.org` allowed in
   the agent environment. The alternative is to stay core-only and add a bridge lemma
   `pprod = Finset.prod` in a separate optional file.
2. **Shape of the shared API.** Should other directions state their lemmas against
   `Collatz.Cycle d` exactly as defined here (0-based, `e i` for the step `n i ↦ n (i+1)`)? Or do
   you prefer a parity-vector-first interface (`A`, `S` given; `n₀` derived), which matches
   `lib.collatz.is_cycle_vector`?
3. **Which lemma to formalize next.** Possible Stage-2 targets: the m-cycle count
   `m = #{i : e i ≥ 2}` and rotation invariance, or a `Decidable` checker for "the vector (A, S)
   gives a d = 1 cycle" (to cross-check direction C's exhaustive searches inside the kernel).
