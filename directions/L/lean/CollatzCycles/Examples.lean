import CollatzCycles.D1

/-!
# Task 5 and the 3n+d filter, checked by `decide` (Direction L, Stage 1)

* Task 5: the trivial cycle (`n₀ = 1`, `k = 1`, `S = 2`) satisfies the cycle equation.
* Every general theorem is instantiated on control cycles with `d ≠ 1`.
* The `d = 1` theorems are shown to FAIL (conclusion false, by `decide`) on control cycles
  with `d ≠ 1`, and on the `d = 1` cycle through `−1` (`n₀ < 0`): so both hypotheses are
  genuinely needed.
-/

namespace Collatz

/-- Build the element function of a cycle from its list of elements (periodic mod `k`). -/
def mkN (l : List Int) : Nat → Int := fun i => l.getD (i % l.length) 0

/-- Build the exponent function from the list of exponents. -/
def mkE (l : List Nat) : Nat → Nat := fun i => l.getD i 0

/-- Package a concrete cycle; all fields are proved by `decide` at the use site. -/
abbrev mkCycle (d : Int) (ns : List Int) (es : List Nat)
    (hk : 0 < ns.length := by decide)
    (ho : ∀ i, i < ns.length → mkN ns i % 2 = 1 := by decide)
    (hs : ∀ i, i < ns.length → 2 ^ mkE es i * mkN ns (i + 1) = 3 * mkN ns i + d := by decide)
    (hc : mkN ns ns.length = mkN ns 0 := by decide) : Cycle d :=
  { k := ns.length, n := mkN ns, e := mkE es, k_pos := hk, odd := ho, step := hs, close := hc }

/-! ## Task 5: the trivial cycle -/

/-- Task 5, decidable check of the bare equation: `1 · (2^2 − 3^1) = 1 · 3^0 · 2^0`. -/
theorem trivial_equation_decide : (1 : Int) * (2 ^ 2 - 3 ^ 1) = 1 * (3 ^ 0 * 2 ^ 0) := by decide

/-- The trivial cycle `1 → 1` (`3·1 + 1 = 4 = 2^2`) as a `Cycle 1`. -/
def trivialCycle : Cycle 1 := mkCycle 1 [1] [2]

theorem trivial_k : trivialCycle.k = 1 := by decide
theorem trivial_S : trivialCycle.S = 2 := by decide
theorem trivial_sigma : trivialCycle.sigma = 1 := by decide
/-- Task 5 via the definitions: `n₀(2^S − 3^k) = d Σ` evaluates to true. -/
theorem trivial_cycle_equation_decide :
    trivialCycle.n 0 * (2 ^ trivialCycle.S - 3 ^ trivialCycle.k) = 1 * trivialCycle.sigma := by
  decide
/-- ...and the general theorems apply to it (they are not vacuous for d = 1). -/
example := trivialCycle.cycle_equation
example := trivialCycle.product_identity
example : trivialCycle.S ≤ 2 * trivialCycle.k := trivialCycle.S_le_two_k (by decide)
example : 3 ^ trivialCycle.k < 2 ^ trivialCycle.S := trivialCycle.three_pow_lt_two_pow (by decide)

/-! ## Instantiation on control cycles with `d ≠ 1` -/

/-- 3n+5: `19 → 31 → 49 → 19`, exponents `1, 1, 3` (README worked example). -/
def c5_19 : Cycle 5 := mkCycle 5 [19, 31, 49] [1, 1, 3]
theorem c5_19_S : c5_19.S = 5 := by decide
theorem c5_19_sigma : c5_19.sigma = 19 := by decide
theorem c5_19_eq : (19 : Int) * (2 ^ 5 - 3 ^ 3) = 5 * 19 := by
  have h := c5_19.cycle_equation
  rw [c5_19_S, c5_19_sigma] at h
  exact h
theorem c5_19_prod :
    (2 : Rat) ^ 5 = (3 + 5 / 19) * (3 + 5 / 31) * (3 + 5 / 49) := by
  have h := c5_19.product_identity
  rw [c5_19_S] at h
  rw [h]
  have e : ∀ i, c5_19.n i = mkN [19, 31, 49] i := fun _ => rfl
  have hk : c5_19.k = 3 := rfl
  simp only [hk, pprod, e]
  have n0 : mkN [19, 31, 49] 0 = 19 := by decide
  have n1 : mkN [19, 31, 49] 1 = 31 := by decide
  have n2 : mkN [19, 31, 49] 2 = 49 := by decide
  rw [n0, n1, n2]
  grind
/-- Integer form of the same instance, by `decide`: `2^5 · (19·31·49) = 62·98·152`. -/
theorem c5_19_prod_int : (2 : Int) ^ 5 * (19 * 31 * 49) = 62 * 98 * 152 := by
  have h := c5_19.product_identity_int
  rw [c5_19_S] at h
  exact h

/-- 3n−1 on positives = 3n+1 on negatives: `5 → 7 → 5`, exponents `1, 2`. -/
def cm1_5 : Cycle (-1) := mkCycle (-1) [5, 7] [1, 2]
theorem cm1_5_S : cm1_5.S = 3 := by decide
theorem cm1_5_sigma : cm1_5.sigma = 5 := by decide
theorem cm1_5_eq : (5 : Int) * (2 ^ 3 - 3 ^ 2) = -1 * 5 := by
  have h := cm1_5.cycle_equation
  rw [cm1_5_S, cm1_5_sigma] at h
  exact h
example := cm1_5.product_identity
example := cm1_5.step_eq_T

/-! ## The filter: the `d = 1` conclusions are false without `d = 1` or without `n₀ > 0` -/

/-- `d = −1`, minimum 1: `3·1 − 1 = 2`, `k = 1`, `S = 1`. -/
def cm1_1 : Cycle (-1) := mkCycle (-1) [1] [1]
/-- `2^S > 3^k` FAILS for this d = −1 cycle (n₀ = 1 > 0): the d = 1 hypothesis is needed. -/
theorem filter_d_neg1 : cm1_1.n 0 > 0 ∧ ¬ (3 ^ cm1_1.k < 2 ^ cm1_1.S) := by decide
/-- Same for the d = −1 cycle `5 → 7`: `2^3 < 3^2`. -/
theorem filter_d_neg1_5 : cm1_5.n 0 > 0 ∧ ¬ (3 ^ cm1_5.k < 2 ^ cm1_5.S) := by decide

/-- `d = 5`, minimum 1: `3·1 + 5 = 8 = 2^3`, `k = 1`, `S = 3`. -/
def c5_1 : Cycle 5 := mkCycle 5 [1] [3]
/-- `S ≤ 2k` FAILS for this d = 5 cycle (n₀ = 1 > 0): the d = 1 hypothesis is needed. -/
theorem filter_d5 : c5_1.n 0 > 0 ∧ ¬ (c5_1.S ≤ 2 * c5_1.k) := by decide

/-- `d = 1` on NEGATIVE integers: `−1 → −1` (`3·(−1) + 1 = −2`), `k = 1`, `S = 1`. -/
def c1_neg1 : Cycle 1 := mkCycle 1 [-1] [1]
/-- `2^S > 3^k` FAILS for this d = 1 cycle with n₀ = −1: the n₀ > 0 hypothesis is needed. -/
theorem filter_n0_neg : c1_neg1.n 0 < 0 ∧ ¬ (3 ^ c1_neg1.k < 2 ^ c1_neg1.S) := by decide
/-- d = 1 on negatives, `−5 → −7 → −5` (exponents 1, 2): also violates `2^S > 3^k`. -/
def c1_neg5 : Cycle 1 := mkCycle 1 [-5, -7] [1, 2]
theorem filter_n0_neg5 : c1_neg5.n 0 < 0 ∧ ¬ (3 ^ c1_neg5.k < 2 ^ c1_neg5.S) := by decide

end Collatz
