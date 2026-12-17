/-!
# Collatz cycles — basic definitions (Direction L, Stage 1)

Lean core only (no Mathlib: its binary cache host was unreachable from the build machine).

Conventions follow `README.md` of the repository:
* `T d n = (3n + d) / 2^{v2(3n+d)}` on odd integers;
* a cycle has odd elements `n 0, …, n (k-1)` (with `n k = n 0`) and exponents
  `e 0, …, e (k-1)` ≥ 1, where `e i` is the exponent of the step `n i ↦ n (i+1)`
  (README's `e_{i+1}`);
* `A j = e 0 + … + e (j-1)` (so `A 0 = 0`), `S = A k`;
* `Σ = ∑_{i<k} 3^(k-1-i) * 2^(A i)`.
-/

namespace Collatz

/-! ## Finite sums and products over `0 … j-1` (self-contained, no Mathlib) -/

/-- `psum f j = f 0 + … + f (j-1)`. -/
def psum {α : Type} [Add α] [OfNat α 0] (f : Nat → α) : Nat → α
  | 0 => 0
  | j + 1 => psum f j + f j

/-- `pprod f j = f 0 * … * f (j-1)`. -/
def pprod {α : Type} [Mul α] [OfNat α 1] (f : Nat → α) : Nat → α
  | 0 => 1
  | j + 1 => pprod f j * f j

theorem psum_congr {α : Type} [Add α] [OfNat α 0] {f g : Nat → α} :
    ∀ {j : Nat}, (∀ i, i < j → f i = g i) → psum f j = psum g j
  | 0, _ => rfl
  | j + 1, h => by
    simp only [psum]
    rw [psum_congr (fun i hi => h i (Nat.lt_succ_of_lt hi)), h j (Nat.lt_succ_self j)]

theorem pprod_congr {α : Type} [Mul α] [OfNat α 1] {f g : Nat → α} :
    ∀ {j : Nat}, (∀ i, i < j → f i = g i) → pprod f j = pprod g j
  | 0, _ => rfl
  | j + 1, h => by
    simp only [pprod]
    rw [pprod_congr (fun i hi => h i (Nat.lt_succ_of_lt hi)), h j (Nat.lt_succ_self j)]

theorem psum_mul_left (c : Int) (f : Nat → Int) :
    ∀ j, psum (fun i => c * f i) j = c * psum f j
  | 0 => by simp [psum]
  | j + 1 => by simp only [psum]; rw [psum_mul_left c f j, Int.mul_add]

theorem pprod_mul (f g : Nat → Int) :
    ∀ j, pprod (fun i => f i * g i) j = pprod f j * pprod g j
  | 0 => by simp [pprod]
  | j + 1 => by simp only [pprod]; rw [pprod_mul f g j]; grind

/-- Shift identity: `∏_{i<j} f (i+1) * f 0 = ∏_{i<j} f i * f j`. -/
theorem pprod_shift (f : Nat → Int) :
    ∀ j, pprod (fun i => f (i + 1)) j * f 0 = pprod f j * f j
  | 0 => by simp [pprod]
  | j + 1 => by
    simp only [pprod]
    have ih := pprod_shift f j
    grind

theorem pprod_const (c : Int) : ∀ j, pprod (fun _ => c) j = c ^ j
  | 0 => by simp [pprod]
  | j + 1 => by simp only [pprod]; rw [pprod_const c j, Int.pow_succ]

theorem pprod_pos {f : Nat → Int} : ∀ {j}, (∀ i, i < j → 0 < f i) → 0 < pprod f j
  | 0, _ => by simp [pprod]
  | j + 1, h => by
    simp only [pprod]
    exact Int.mul_pos (pprod_pos (fun i hi => h i (Nat.lt_succ_of_lt hi)))
      (h j (Nat.lt_succ_self j))

/-- Monotonicity of products of positive integers. -/
theorem pprod_le {f g : Nat → Int} : ∀ {j},
    (∀ i, i < j → 0 < f i) → (∀ i, i < j → f i ≤ g i) → pprod f j ≤ pprod g j
  | 0, _, _ => by simp [pprod]
  | j + 1, hf, hfg => by
    simp only [pprod]
    have h1 := pprod_le (fun i hi => hf i (Nat.lt_succ_of_lt hi))
      (fun i hi => hfg i (Nat.lt_succ_of_lt hi))
    have h2 := pprod_pos (fun i hi => hf i (Nat.lt_succ_of_lt hi))
    have h3 := hf j (Nat.lt_succ_self j)
    have h4 := hfg j (Nat.lt_succ_self j)
    exact Int.mul_le_mul h1 h4 (Int.le_of_lt h3) (Int.le_trans (Int.le_of_lt h2) h1)

/-- Strict monotonicity (needs at least one factor). -/
theorem pprod_lt {f g : Nat → Int} : ∀ {j}, 0 < j →
    (∀ i, i < j → 0 < f i) → (∀ i, i < j → f i < g i) → pprod f j < pprod g j
  | 0, h, _, _ => absurd h (Nat.lt_irrefl 0)
  | j + 1, _, hf, hfg => by
    simp only [pprod]
    have h1 := pprod_le (fun i hi => hf i (Nat.lt_succ_of_lt hi))
      (fun i hi => Int.le_of_lt (hfg i (Nat.lt_succ_of_lt hi)))
    have h2 := pprod_pos (fun i hi => hf i (Nat.lt_succ_of_lt hi))
    have h3 := hf j (Nat.lt_succ_self j)
    have h4 := hfg j (Nat.lt_succ_self j)
    -- a*b < a*b' ≤ a'*b'
    have h5 : pprod f j * f j < pprod f j * g j := Int.mul_lt_mul_of_pos_left h4 h2
    have h6 : pprod f j * g j ≤ pprod g j * g j :=
      Int.mul_le_mul_of_nonneg_right h1 (Int.le_of_lt (Int.lt_trans h3 h4))
    exact Int.lt_of_lt_of_le h5 h6

/-! ## The map `T_d` -/

/-- 2-adic valuation of an integer (`v2 0 = 0` by convention). -/
def v2 (x : Int) : Nat :=
  if h : x ≠ 0 ∧ x % 2 = 0 then v2 (x / 2) + 1 else 0
termination_by x.natAbs
decreasing_by omega

/-- The accelerated map `T_d(n) = (3n + d) / 2^{v2(3n+d)}`. -/
def T (d n : Int) : Int := (3 * n + d) / 2 ^ v2 (3 * n + d)

/-- Odd part decomposition: every `x` is `2^(v2 x) * m`, with `m` odd when `x ≠ 0`. -/
theorem v2_decomp (x : Int) : ∃ m, x = 2 ^ v2 x * m ∧ (x ≠ 0 → m % 2 = 1) := by
  unfold v2
  split
  · rename_i hx
    obtain ⟨m, hm, hodd⟩ := v2_decomp (x / 2)
    refine ⟨m, ?_, fun _ => hodd (by omega)⟩
    rw [Int.pow_succ]
    have : x = 2 * (x / 2) := by omega
    rw [this, hm]; grind
  · refine ⟨x, by simp, fun hx => ?_⟩
    omega
termination_by x.natAbs
decreasing_by omega

/-- If `x = 2^e * m` with `m` odd, then `v2 x = e`. -/
theorem v2_eq_of_odd : ∀ (e : Nat) (m : Int), m % 2 = 1 → v2 (2 ^ e * m) = e
  | 0, m, hm => by
    simp only [Int.pow_zero, Int.one_mul]
    unfold v2
    split
    · omega
    · rfl
  | e + 1, m, hm => by
    have ih := v2_eq_of_odd e m hm
    have hne : (2 : Int) ^ e * m ≠ 0 := by
      intro h0
      rcases Int.mul_eq_zero.mp h0 with h | h
      · exact absurd h (Int.ne_of_gt (Int.pow_pos (by decide)))
      · omega
    have hx : (2 : Int) ^ (e + 1) * m = 2 * (2 ^ e * m) := by rw [Int.pow_succ]; grind
    rw [hx]
    unfold v2
    split
    · rename_i h
      have : 2 * (2 ^ e * m) / 2 = 2 ^ e * m := Int.mul_ediv_cancel_left _ (by decide)
      rw [this, ih]
    · rename_i h
      exfalso; apply h; constructor <;> omega

/-- The defining property of `T`: `2^(v2(3n+d)) * T d n = 3n + d`, and `T d n` is odd. -/
theorem T_spec (d n : Int) :
    2 ^ v2 (3 * n + d) * T d n = 3 * n + d ∧ (3 * n + d ≠ 0 → T d n % 2 = 1) := by
  obtain ⟨m, hm, hodd⟩ := v2_decomp (3 * n + d)
  have hpos : (2 : Int) ^ v2 (3 * n + d) ≠ 0 := Int.ne_of_gt (Int.pow_pos (by decide))
  have hT : T d n = m := by
    unfold T
    have h1 : (3 * n + d) / 2 ^ v2 (3 * n + d) = (2 ^ v2 (3 * n + d) * m) / 2 ^ v2 (3 * n + d) :=
      congrArg (· / 2 ^ v2 (3 * n + d)) hm
    rw [h1]
    exact Int.mul_ediv_cancel_left _ hpos
  rw [hT]; exact ⟨hm.symm, hodd⟩

/-- A step `2^e * m = 3n + d` with `m` odd is exactly one application of `T_d`
with exponent `v2(3n+d)`. (Auxiliary tool: holds for every d.) -/
theorem step_iff_T (d n m : Int) (e : Nat) (hm : m % 2 = 1) :
    2 ^ e * m = 3 * n + d ↔ (e = v2 (3 * n + d) ∧ m = T d n) := by
  constructor
  · intro h
    have he : v2 (3 * n + d) = e := by rw [← h]; exact v2_eq_of_odd e m hm
    refine ⟨he.symm, ?_⟩
    have := (T_spec d n).1
    rw [he, ← h] at this
    exact (Int.eq_of_mul_eq_mul_left (Int.ne_of_gt (Int.pow_pos (by decide))) this).symm
  · rintro ⟨he, hT⟩
    rw [he, hT]; exact (T_spec d n).1

end Collatz
