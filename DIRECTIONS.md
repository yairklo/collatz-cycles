# Research directions

Four directions, chosen to be different in method so they can run in parallel without
overlapping, plus one adversarial role. Each worker does **Stage 1 only**, opens a PR, and stops.

| ID | Direction | Character | Suggested model |
|---|---|---|---|
| A | Diophantine bounds updated to X0 = 2^71 | computational, most likely to give a real (small) result | strongest at careful math + code |
| B | Modular / p-adic obstructions to D \| Σ | exploratory, high risk | strongest at number theory |
| C | Restricted families of parity vectors | exploratory, medium risk | any strong model |
| L | Lean 4 infrastructure | engineering, low risk | strongest at Lean |
| R | Refuter (reviews other PRs) | adversarial, no own research | a model that did not write the PR |

Notation: D = 2^S − 3^k, Σ = Σ 3^{k−1−i} 2^{A_i}. A d = 1 cycle ⇔ D | Σ with quotient n_0 odd and
the exponents matching (see `lib.collatz.is_cycle_vector`).

---

## A — Diophantine bounds with X0 = 2^71

**Idea.** Every known nonexistence result (Steiner, Simons–de Weger, Hercher) combines three
inputs: a lower bound on |S·log2 − k·log3| (linear forms in logarithms), an upper bound on n_0 in
terms of the block structure of the cycle, and the verification bound X0 ("nontrivial cycle ⇒ all
elements > X0"). X0 has moved from Hercher's value to **2^71** (Barina 2025). Hercher states that
X0 ≥ 3·2^69 suffices for K ≥ 1.375·10^11, and 2^71 exceeds that.

**Stage-1 tasks.**
1. Write `directions/A/obstacle.md`: the actual chain of inequalities (not prose) for an m-cycle —
   which bound is used for each block, where X0 enters, and why the method gives nothing for
   m much larger than ~100. State how much each ingredient would have to improve to add +10 to m.
2. Reproduce one known number exactly from the papers' method: Steiner's 1-cycle exclusion, or
   Simons–de Weger's per-m bound for small m. Use exact arithmetic and `log2_3_convergents`.
3. With X0 = 2^71, recompute (a) Hercher's K bound and (b) the m bound, as far as the method in
   Hercher 2023 (read with its corrigendum) allows.

**Falsification test (fix before running).** Step 2 must reproduce the published number exactly.
If it does not, stop — your pipeline is wrong, and step 3 means nothing. In step 3, a claimed
improvement must also be re-derived with Hercher's original X0 and give his published values back.

**Where d = 1 enters.** The verification bound X0 is specific to 3n+1; for 3n+5 there is no such
statement. Also the upper bound on elements uses 3 + 1/n_i (d = 1). Make both explicit.

**Realistic payoff.** A citable small improvement: "no m-cycles for m ≤ 92+x" and/or
K ≥ 1.375·10^11 stated and checked. Also a precise description of the obstacle, shared with all.

---

## B — Modular and p-adic obstructions to D | Σ

**Idea.** A d = 1 cycle needs D | Σ. Look for (k, S) or for families of parity vectors where
Σ mod p (for primes p | D) or Σ mod 2^j, 3^j is structurally constrained so that 0 is never hit
**for d = 1 while it is hit for d = 5 or d = −1**. Candidate handles: the multiplicative order of
2 and 3 mod p; the 2-adic expansion of n_0 = Σ/D determined by the parity vector (each parity
vector of length S fixes n_0 mod 2^S); 3-adic: Σ ≡ 2^{A_{k−1}} (mod 3).

**Stage-1 tasks.**
1. For every k ≤ 14 and every valid S: compute, for each prime p | D, whether some valid A has
   Σ ≡ 0 (mod p). Record the (k, S, p) triples where 0 is never hit. Save as CSV.
2. Same computation with d = 5 and d = −1 (with their own S ranges, `lib.collatz.S_range`) and
   compare with the control set.
3. From the data, state at most one precise lemma.

**Falsification test (fix before running).** If, for every tested (k, S) with k ≥ 6, every prime
p | D is hit (Σ ≡ 0 mod p for some A), then single-prime obstructions are dead — report that and
stop. If an obstruction is found, it must not also exclude any control cycle with the same (k, S)
for d ≠ 1 in a way that contradicts the control data.

**Warning.** The number of vectors C(S−1, k−1) grows fast; residues mod a fixed p equidistribute
quickly. Expect the "every prime is hit" outcome; documenting it carefully is a valid result.

---

## C — Restricted families of parity vectors

**Idea.** Prove nonexistence for an infinite, explicitly described family of parity vectors that
is not covered by m-cycle results, e.g.:
- **balanced (Sturmian / mechanical) words**: A_i = ⌈i·S/k⌉ or ⌊i·S/k⌋ — the "most uniform" cycles;
- vectors that are periodic with a small defect (a power of a short block plus one change);
- vectors where all e_i ∈ {1, 2} (so S ≤ 2k is tight, and the structure is a binary word).

**Stage-1 tasks.**
1. Pick one family. Give its exact definition and count how many vectors it has per (k, S).
2. For that family, compute Σ/D exactly for all k ≤ 2000 (or as far as feasible) and record how
   close Σ/D is to an odd integer (distance, and gcd(Σ, D)).
3. Run the same computation with d = 5, d = −1, d = 7 and check whether control cycles belong to
   the family. If a control cycle with d ≠ 1 is in the family, your argument must explain why it
   is allowed there.
4. State at most one precise lemma.

**Falsification test (fix before running).** If the family contains no d ≠ 1 control cycle **and**
no structural reason is visible, the family is too thin to teach anything — pick another before
proving. If a claimed lemma is contradicted by any computed member, it is dead.

---

## L — Lean 4 infrastructure

**Idea.** A small, reusable Lean 4 + Mathlib library that every other direction can build on.

**Stage-1 tasks.** Check Lean/Mathlib availability first; if unavailable and not installable in
reasonable time, report and stop. Otherwise formalize, without `sorry`:
1. Definition of T_d on odd integers and of a cycle with exponents e_1..e_k.
2. The cycle equation n_0(2^S − 3^k) = d·Σ for any d (as a theorem about the definitions).
3. The product identity 2^S = Π (3 + d/n_i) (over ℚ).
4. For d = 1, n_i ≥ 1: S ≤ 2k, and 2^S > 3^k.
5. A decidable check that the trivial cycle (n_0 = 1, k = 1, S = 2) satisfies the equation.

**Falsification test.** `lake build` passes with no `sorry`, no new `axiom`. Each statement must
be checked by instantiating it on at least one control cycle (`#eval` / `decide`) with d ≠ 1.

---

## R — Refuter (reviews, does not do own research)

Runs on another agent's PR. Receives only the lemma statements and claimed tags, not the reasoning
behind them. For each lemma: (1) try to break it on `controls/cycles.json` and with adversarial
(k, S) from `tight_pairs` / `log2_3_convergents`; (2) find the "d = 1 line" and "n_0 > 0 line" in
the proof — if missing, mark "auxiliary only"; (3) check every citation against `LITERATURE.md`.
Output: `directions/<X>/review-<model>.md` with a verdict per lemma: holds / broken (with the
counterexample) / unproven (with the gap).
