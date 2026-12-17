import CollatzCycles.Cycle

/-!
# Task 4: for `d = 1` and `n₀ > 0`: `3^k < 2^S` and `S ≤ 2k`

The two hypotheses that make this a statement about 3n+1 (and not about every 3n+d) are
marked in the proof with `-- [d = 1 LINE]` and `-- [n₀ > 0 LINE]`. `Examples.lean` shows,
by `decide`, that each conclusion is false for a control cycle with `d ≠ 1` or `n₀ < 0`.
-/

namespace Collatz
namespace Cycle

/-- For `d = 1`, positivity propagates around the cycle: `n₀ > 0 ⇒ nᵢ > 0` for all `i ≤ k`. -/
theorem pos_all (c : Cycle 1) (h0 : 0 < c.n 0) : ∀ i, i ≤ c.k → 0 < c.n i
  | 0, _ => h0                                             -- [n₀ > 0 LINE]
  | i + 1, hi => by
    have ih := pos_all c h0 i (Nat.le_of_succ_le hi)
    have hs := c.step i hi
    -- 2^e · n_{i+1} = 3 nᵢ + 1 > 0                          -- [d = 1 LINE] (uses d ≥ 0)
    have hpos : 0 < (2 : Int) ^ c.e i * c.n (i + 1) := by rw [hs]; omega
    exact Int.pos_of_mul_pos_right hpos (Int.pow_pos (by decide))

/-- **Task 4.** `d = 1`, `n₀ > 0` ⇒ `3^k < 2^S` and `2^S ≤ 4^k` (as integers). -/
theorem bounds_int (c : Cycle 1) (h0 : 0 < c.n 0) :
    (3 : Int) ^ c.k < 2 ^ c.S ∧ (2 : Int) ^ c.S ≤ 4 ^ c.k := by
  have hpos : ∀ i, i < c.k → 0 < c.n i := fun i hi => c.pos_all h0 i (Nat.le_of_lt hi)
  have hP : 0 < pprod c.n c.k := pprod_pos hpos
  have hid := c.product_identity_int
  -- lower: ∏ 3nᵢ < ∏ (3nᵢ + 1)
  have hlo : pprod (fun i => 3 * c.n i) c.k < pprod (fun i => 3 * c.n i + 1) c.k :=
    pprod_lt c.k_pos (fun i hi => by have := hpos i hi; omega)
      (fun i hi => by omega)                               -- [d = 1 LINE] (uses d > 0)
  -- upper: ∏ (3nᵢ + 1) ≤ ∏ 4nᵢ
  have hhi : pprod (fun i => 3 * c.n i + 1) c.k ≤ pprod (fun i => 4 * c.n i) c.k :=
    pprod_le (fun i hi => by have := hpos i hi; omega)
      (fun i hi => by have := hpos i hi; omega)            -- [d = 1 LINE] (uses d ≤ nᵢ)
  have e3 : pprod (fun i => 3 * c.n i) c.k = 3 ^ c.k * pprod c.n c.k := by
    rw [pprod_mul (fun _ => 3) c.n, pprod_const]
  have e4 : pprod (fun i => 4 * c.n i) c.k = 4 ^ c.k * pprod c.n c.k := by
    rw [pprod_mul (fun _ => 4) c.n, pprod_const]
  rw [e3, ← hid] at hlo
  rw [e4, ← hid] at hhi
  exact ⟨Int.lt_of_mul_lt_mul_right hlo (Int.le_of_lt hP), Int.le_of_mul_le_mul_right hhi hP⟩

/-- **Task 4.** `d = 1`, `n₀ > 0` ⇒ `S ≤ 2k`. -/
theorem S_le_two_k (c : Cycle 1) (h0 : 0 < c.n 0) : c.S ≤ 2 * c.k := by
  have h := (c.bounds_int h0).2
  have h4 : (4 : Int) ^ c.k = 2 ^ (2 * c.k) := by
    rw [Int.pow_mul]; rfl
  rw [h4] at h
  have : (2 : Nat) ^ c.S ≤ 2 ^ (2 * c.k) := by
    exact_mod_cast h
  exact (Nat.pow_le_pow_iff_right (by decide)).mp this

/-- **Task 4.** `d = 1`, `n₀ > 0` ⇒ `2^S > 3^k` (as natural numbers). -/
theorem three_pow_lt_two_pow (c : Cycle 1) (h0 : 0 < c.n 0) : 3 ^ c.k < 2 ^ c.S := by
  have h := (c.bounds_int h0).1
  exact_mod_cast h

end Cycle
end Collatz
