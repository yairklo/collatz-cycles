import CollatzCycles.Basic

/-!
# Cycles of `T_d`, the cycle equation and the product identity (Direction L, Stage 1)

Tasks 1–4 of DIRECTIONS.md §L, Stage 1.
-/

namespace Collatz

/-- A cycle of `T_d` with `k ≥ 1` odd elements `n 0, …, n (k-1)` and exponents
`e 0, …, e (k-1)`. The step `n i ↦ n (i+1)` divides `3 n i + d` by `2 ^ e i`
(README's `e_{i+1}`); the cycle closes: `n k = n 0`.
By `Cycle.step_eq_T`, the step field says exactly `n (i+1) = T d (n i)` and
`e i = v2 (3 n i + d)`. Elements are integers of either sign (sign is a hypothesis of
the theorems that need it, never part of the definition). -/
structure Cycle (d : Int) where
  k : Nat
  n : Nat → Int
  e : Nat → Nat
  k_pos : 0 < k
  odd : ∀ i, i < k → n i % 2 = 1
  step : ∀ i, i < k → 2 ^ e i * n (i + 1) = 3 * n i + d
  close : n k = n 0

namespace Cycle

variable {d : Int} (c : Cycle d)

/-- Cumulative exponent sums: `A j = e 0 + … + e (j-1)`, `A 0 = 0`. -/
def A (j : Nat) : Nat := psum c.e j

/-- `S = e 0 + … + e (k-1)`. -/
def S : Nat := c.A c.k

/-- `Σ = ∑_{i<k} 3^(k-1-i) * 2^(A i)`. -/
def sigma : Int := psum (fun i => (3 : Int) ^ (c.k - 1 - i) * 2 ^ c.A i) c.k

theorem n_odd_all (i : Nat) (hi : i ≤ c.k) : c.n i % 2 = 1 := by
  rcases Nat.lt_or_eq_of_le hi with h | h
  · exact c.odd i h
  · rw [h, c.close]; exact c.odd 0 c.k_pos

theorem n_ne_zero (i : Nat) (hi : i ≤ c.k) : c.n i ≠ 0 := by
  have := c.n_odd_all i hi; omega

/-- Task 1 consistency: the step relation is exactly one application of `T_d`, with
exponent `v2(3n+d)`. (Auxiliary tool: valid for every `d`.) -/
theorem step_eq_T (i : Nat) (hi : i < c.k) :
    c.n (i + 1) = T d (c.n i) ∧ c.e i = v2 (3 * c.n i + d) := by
  have h := (step_iff_T d (c.n i) (c.n (i + 1)) (c.e i) (c.n_odd_all (i + 1) hi)).mp (c.step i hi)
  exact ⟨h.2, h.1⟩

/-- Exponents are ≥ 1 when `d` is odd (then `3n + d` is even). (Auxiliary tool.) -/
theorem e_pos (hd : d % 2 = 1) (i : Nat) (hi : i < c.k) : 1 ≤ c.e i := by
  have hs := c.step i hi
  have ho := c.odd i hi
  have ho' := c.n_odd_all (i + 1) hi
  cases h : c.e i with
  | zero => rw [h] at hs; simp at hs; omega
  | succ _ => omega

/-- Partial cycle equation along the path `n 0 → … → n j`:
`2^(A j) n j = 3^j n 0 + d ∑_{i<j} 3^(j-1-i) 2^(A i)`. (Auxiliary tool.) -/
theorem path_equation : ∀ j, j ≤ c.k →
    2 ^ c.A j * c.n j
      = 3 ^ j * c.n 0 + d * psum (fun i => (3 : Int) ^ (j - 1 - i) * 2 ^ c.A i) j
  | 0, _ => by simp [A, psum]
  | j + 1, hj => by
    have ih := path_equation j (Nat.le_of_succ_le hj)
    have hs := c.step j hj
    have hA : c.A (j + 1) = c.A j + c.e j := rfl
    have hP : psum (fun i => (3 : Int) ^ (j + 1 - 1 - i) * 2 ^ c.A i) (j + 1)
        = 3 * psum (fun i => (3 : Int) ^ (j - 1 - i) * 2 ^ c.A i) j + 2 ^ c.A j := by
      simp only [psum, Nat.add_sub_cancel, Nat.sub_self, Int.pow_zero, Int.one_mul]
      rw [← psum_mul_left]
      congr 1
      apply psum_congr
      intro i hi
      have : j - i = (j - 1 - i) + 1 := by omega
      rw [this, Int.pow_succ]; grind
    rw [hA, Int.pow_add, hP, Int.pow_succ]
    calc 2 ^ c.A j * 2 ^ c.e j * c.n (j + 1)
        = 2 ^ c.A j * (2 ^ c.e j * c.n (j + 1)) := by rw [Int.mul_assoc]
      _ = 2 ^ c.A j * (3 * c.n j + d) := by rw [hs]
      _ = 3 * (2 ^ c.A j * c.n j) + d * 2 ^ c.A j := by grind
      _ = _ := by rw [ih]; grind

/-- **Task 2. Cycle equation** for every `d`: `n₀ (2^S − 3^k) = d Σ`.
(Auxiliary tool: holds for all `d`, both signs of `n₀`; it cannot by itself rule out cycles.) -/
theorem cycle_equation : c.n 0 * (2 ^ c.S - 3 ^ c.k) = d * c.sigma := by
  have h := c.path_equation c.k (Nat.le_refl _)
  rw [c.close] at h
  unfold S sigma
  rw [Int.mul_sub, Int.mul_comm (c.n 0), h]
  grind

/-- Product identity along the path, over `ℤ`. (Auxiliary tool.) -/
theorem path_product : ∀ j, j ≤ c.k →
    2 ^ c.A j * pprod (fun i => c.n (i + 1)) j = pprod (fun i => 3 * c.n i + d) j
  | 0, _ => by simp [A, psum, pprod]
  | j + 1, hj => by
    have ih := path_product j (Nat.le_of_succ_le hj)
    have hs := c.step j hj
    have hA : c.A (j + 1) = c.A j + c.e j := rfl
    simp only [pprod]
    rw [hA, Int.pow_add, ← hs, ← ih]
    grind

/-- **Task 3 (integer form).** `2^S · ∏ nᵢ = ∏ (3 nᵢ + d)`. (Auxiliary tool.) -/
theorem product_identity_int :
    2 ^ c.S * pprod c.n c.k = pprod (fun i => 3 * c.n i + d) c.k := by
  have h := c.path_product c.k (Nat.le_refl _)
  have hsh := pprod_shift c.n c.k
  rw [c.close] at hsh
  have h0 := c.n_ne_zero 0 (Nat.zero_le _)
  have : pprod (fun i => c.n (i + 1)) c.k = pprod c.n c.k :=
    Int.eq_of_mul_eq_mul_right h0 hsh
  unfold S; rw [← this]; exact h

theorem pprod_intCast (f : Nat → Int) : ∀ j, ((pprod f j : Int) : Rat) = pprod (fun i => (f i : Rat)) j
  | 0 => by simp [pprod]
  | j + 1 => by simp only [pprod]; rw [Rat.intCast_mul, pprod_intCast f j]

theorem pprod_ne_zero_of {f : Nat → Int} : ∀ {j}, (∀ i, i < j → f i ≠ 0) → pprod f j ≠ 0
  | 0, _ => by simp [pprod]
  | j + 1, h => by
    simp only [pprod]
    exact Int.mul_ne_zero (pprod_ne_zero_of (fun i hi => h i (Nat.lt_succ_of_lt hi)))
      (h j (Nat.lt_succ_self j))

/-- **Task 3. Product identity over `ℚ`:** `2^S = ∏_{i<k} (3 + d / nᵢ)`. (Auxiliary tool:
every control cycle satisfies it — see `Controls.lean`.) -/
theorem product_identity :
    (2 : Rat) ^ c.S = pprod (fun i => (3 : Rat) + (d : Rat) / (c.n i : Rat)) c.k := by
  have hZ := congrArg (fun z : Int => (z : Rat)) c.product_identity_int
  simp only [Rat.intCast_mul, Rat.intCast_pow, pprod_intCast] at hZ
  have hne : ∀ i, i < c.k → (c.n i : Rat) ≠ 0 := by
    intro i hi h
    exact c.n_ne_zero i (Nat.le_of_lt hi) (Rat.intCast_inj.mp (by simpa using h))
  -- ∏ (3 + d/nᵢ) · ∏ nᵢ = ∏ (3nᵢ + d)
  have hfac : pprod (fun i => (3 : Rat) + (d : Rat) / (c.n i : Rat)) c.k
      * pprod (fun i => (c.n i : Rat)) c.k
      = pprod (fun i => ((3 * c.n i + d : Int) : Rat)) c.k := by
    have key : ∀ j, j ≤ c.k →
        pprod (fun i => (3 : Rat) + (d : Rat) / (c.n i : Rat)) j
          * pprod (fun i => (c.n i : Rat)) j
          = pprod (fun i => ((3 * c.n i + d : Int) : Rat)) j := by
      intro j
      induction j with
      | zero => intro _; simp [pprod]
      | succ j ih =>
        intro hj
        simp only [pprod]
        rw [← ih (Nat.le_of_succ_le hj)]
        have hx := hne j hj
        simp only [Rat.intCast_add, Rat.intCast_mul]
        have : ((3 : Int) : Rat) = 3 := rfl
        rw [this]
        have hdiv : (d : Rat) / (c.n j : Rat) * (c.n j : Rat) = d := by
          rw [Rat.div_def, Rat.mul_assoc, Rat.inv_mul_cancel _ hx, Rat.mul_one]
        grind
    exact key c.k (Nat.le_refl _)
  have hPne : pprod (fun i => (c.n i : Rat)) c.k ≠ 0 := by
    rw [← pprod_intCast]
    intro h
    exact pprod_ne_zero_of (fun i hi => c.n_ne_zero i (Nat.le_of_lt hi))
      (Rat.intCast_inj.mp (by simpa using h))
  have h2 : ((2 : Int) : Rat) = 2 := rfl
  rw [h2] at hZ
  rw [← hfac] at hZ
  grind

end Cycle
end Collatz
