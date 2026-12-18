# Direction A, Stage 2 report: the single m = 92 candidate

**One-line result:** the only surviving pair for m = 92,
(K, L) = (q43, p43 - q43) = (205 632 218 873 398 596 256, 120 287 136 981 023 372 109),
is **excluded**: no cycle of 3n+1 on positive integers has m = 92 local minima with that (K, L).
With A4, at X0 = 2^71 there is **no nontrivial 92-cycle**, so (with H23) **m >= 93**.
[PROVED, computer-assisted with exact integer and interval arithmetic; independent review by R
requested before this enters RESULTS as settled.]

Branch `agent/a-claude-stage2`. Criteria: `falsification_stage2.md` (commit 3fdf862, before any
search code). New code: `single_candidate.py` (method M, d-generic), `stage2_run.py` (driver),
`independent_bounds.py` (separate recomputation of the pinning numbers), `test_single_candidate.py`,
`f1_precorrigendum.py` (owner question 1).
Results: `results/stage2.{md,json}`, `results/f1_precorrigendum.{md,json}`.
Reproduce with:
`python3 directions/A/test_single_candidate.py && python3 directions/A/stage2_run.py && python3 directions/A/independent_bounds.py`
(about 5 minutes; needs `mpmath`).

## 0. Owner question 1: does the pre-corrigendum Theorem 21 explain the four F1 deviations?

**No. The deviations stay open.**

1. **The formula did not change.** The *statement* of Thm 21 (Thm 19 in v1) is identical in arXiv
   v1, v2 and v3, and the corrigendum re-derives exactly that statement. So the "pre-corrigendum
   formula" is the formula we used in Stage 1. The only textual variant anywhere is the last display
   of the proof, which has "+1" instead of "+73" (in all three versions). [VERIFIED: read
   v1, v2, v3 and the corrigendum]
2. **A grid of conventions does not reproduce v3.** We tried 384 conventions (`f1_precorrigendum.py`):
   - delta exact / 1.585 / 1.5849 / 1.58496;
   - log 2 exact / 0.6931 / 0.693;
   - +73 / +1;
   - tail (2^v-1)^delta or sum over l of (2^v-1)^(delta^l), i.e. the form of the erroneous derivation;
   - v with or without the m2/m factor;
   - K exact or as printed;
   - X0 exact or rounded.

   **None reproduces all 7 v3 eps values; the best is the exact baseline (4/7).**
3. **v1/v2 reproduce; the v3 step-7 value does not.** The v1/v2 chain (X0 = 512 * 2^60, m = 90)
   reproduces with the same formula: m2 and K on all four steps; the eps values on 3 of 4 steps
   by directed rounding and on step 4 only by truncation (3.959e-41 printed as 3.9e-41).
   v3 step 7 (m2 = m, where no X0 term, no 97/54 constant, no +73/+1 and no corrigendum-affected
   term matters) would need v larger by 0.196%. No convention we found produces that.

So the corrigendum is not the explanation. Steps 3 and 6 are printed 3–4% above the formula
(weaker, still valid). Step 7 is printed 10% below the formula, unexplained. All conclusions of
H23 are unaffected. As instructed, nobody was contacted.

## 1. What was attempted (with tags)

1. **SdW10 toolbox first** (as instructed).
   - Cor 5 gives x_min < 92/Lambda = 2^79.77.
   - Lemmas 6/7 (chaining) give x_min > 2^49.40 and are consistent (Lambda < 1.23e-13).
   - The lattice method (section 7) only enumerates (K, L) pairs; for a given pair it offers
     "falls when X0 >= m/Lambda", i.e. 2^79.77.
   - SdW10 section 8: single pairs "can in principle be analyzed for an integer solution of the
     matrix equation. Without any knowledge on k_i and l_i such an analysis is very inefficient".

   **Verdict: the SdW10 framework does not settle the candidate at X0 = 2^71.**
   [VERIFIED NUMERICALLY, `results/stage2.md`]
2. **Method M** (pre-registered): an exact block identity plus the K-budget pin the global
   minimum into a thin range. A 2-adic window search over the first block then leaves 75 943
   integers, each followed exactly. [PROVED, computer-assisted]
3. **An independent cross-check with a different code path:** 2-adic congruences for the first two
   blocks, no identity windows. [PROVED, computer-assisted]
4. **Calibrations C1, C1', C2, C3 and the 3n+d filter**, as pre-registered.

## 2. Lemmas

Notation: Terras map C(n) = n/2 or (3n+d)/2. Local minima n_1..n_m in cyclic order, n_1 the
**global** minimum. Block i is k_i o-steps then l_i e-steps:
n_i + d = a_i 2^{k_i} (a_i odd), a_i 3^{k_i} - d = 2^{l_i} n_{i+1}. Also K = sum k_i, L = sum l_i,
delta = log2 3, x_i = log2(n_i + 1),
lambda = (K+L) log 2 - K log 3 = 8.9007552245656391e-23 for the target.

**Lemma S1 (block product identity)** [PROVED; auxiliary for general d]
  2^{K+L}/3^K = prod_i (n_{i+1} + d)/(n_{i+1} + d 2^{-l_i}).
*Proof.* Multiply a_i 3^{k_i} = 2^{l_i} n_{i+1} + d over the cycle, and likewise
a_{i+1} 2^{k_{i+1}} = n_{i+1} + d. Divide: (3/2)^K = prod (2^{l_i} n_{i+1} + d)/(n_{i+1} + d). Rearrange. QED.
Exact check on every control with m >= 1 (`test_single_candidate.py`).
- **d = 1 line:** for d = 1 the factors are (n+1)/(n+2^{-l}). Hence, with
  tau_i := log((n_i+1)/(n_i+2^{-l_{i-1}})): **sum tau_i = lambda and
  0 < tau_i < log(1 + 1/n_i)**. Filter test: the d = 1 form fails on 113/115 controls (all d != 1;
  the remaining one is (d, n) = (-1, 1) with m = 0, no minima). The general form holds on 115/115.
- **n_0 > 0 line:** tau_i > 0 and lambda > 0 need n_i > 0, d > 0. Filter test: lambda <= 0 on
  exactly the 26 d < 0 controls.

**Lemma S2 (budget and growth)** [PROVED]
k_i <= x_i, and x_{i+1} <= delta x_i - 1 + eta_i with eta_i <= log2(1 + 2 (n_i+1)^{-delta}).
*Proof.* 2^{k_i} divides n_i + 1 (H23 Lemma 8). Then
n_{i+1} + 1 = (n_i+1)(3/2)^{k_i}/2^{l_i} + (1 - 2^{-l_i}) <= (n_i+1)^delta/2 + 1,
using (3/2)^{k_i} <= (n_i+1)^{delta-1} and l_i >= 1. QED.
- *d = 1 line:* 2^{k_i} | n_i + 1 (for general d: 2^{k_i} | n_i + d). In Stage 1 the d = 1 form
  already failed on 91 controls.
- *n_0 > 0 line:* x_i = log2(n_i + 1) needs n_i > 0.

**Lemma S3 (envelope)** [PROVED]
With c = (1 - eta_max)/(delta - 1), G_r = (delta^r - 1)/(delta - 1) and x_1 <= X1, every position
j >= 2 after the global minimum satisfies
  x_j >= e_j := c + (K - A_j - (m-j+1) c)/G_{m-j+1},  A_j = sum_{i<j} [c + (X1 - c) delta^{i-1}].
*Proof.* By S2, x_{i+1} - c <= delta (x_i - c). Bound x_i for i < j by the chain from x_1 and for
i >= j by the chain from x_j. Then K = sum k_i <= sum x_i. Solve for x_j. QED.
- *d = 1 / n_0 > 0 lines:* inherited from S2 and from K, the number of odd steps of a d = 1 cycle.

**Lemma S4 (pinning, for the target pair)** [PROVED, interval arithmetic; recomputed independently
by `independent_bounds.py`]
For (K, L, m) = (q43, p43 - q43, 92):
- e_2 = 77.3041, e_3 = 121.5242, e_92 = 1.078e19;
- l_92 >= 1.078e19;
- 11 235 001 691 093 021 257 301 <= n_1 <= 11 954 868 071 480 911 159 299,
  i.e. log2 n_1 in [73.25042, 73.34002].

*Proof.* Iterate four steps:
- (i) S3 gives e_j given the current X1.
- (ii) 2^{l_92} n_1 >= n_92 + 1/2 and n_92 + 1 >= 2^{e_92}; this bounds l_92 from below.
- (iii) tau_1 <= lambda with that l_92; this bounds n_1 from below (n_1 >= 1/(e^lambda - 1) - tiny).
- (iv) Case split: if x_1 >= y then every minimum is >= 2^y - 1, so
  sum_j log(1 + 1/max(2^y - 1, 2^{e_j} - 1)) >= lambda is needed. The smallest y where this fails
  bounds x_1 from above.

The starting X1 is SdW10 Cor 5 (2^79.77). Iterate to a fixed point. QED.
- *d = 1 lines:* S1's d = 1 form and S2.
- *n_0 > 0 line:* lambda > 0 and tau_i > 0.

Note: S1–S4 alone pin the minimum to [2^73.25, 2^73.34], which is above 2^71. **No size-only
argument can exclude this pair at X0 = 2^71:** the size constraints are consistent there, and
integrality has to be used. That is what S5 does.

**Theorem S5 (exclusion)** [PROVED, computer-assisted]
No cycle of 3n+1 on positive integers has m = 92 and (K, L) = (q43, p43 - q43).

*Proof (route A, pre-registered method M).* Let n_1 be the global minimum and (k_1, l_1) its first
block.
- The block fixes n_1 mod 2^{k_1+l_1+1} exactly (`residue`), and n_2 is an affine function of n_1.
- S1 gives lambda - R <= tau_1 + tau_2 <= lambda, with 0 <= R <= sum_{j>=3} log(1 + 1/max(n_1, 2^{e_j} - 1))
  = 2.616e-37. tau_1 + tau_2 is decreasing in n_1, so n_1 lies in an explicit window.
- Over all 1 290 shapes allowed by S4 (k_1 <= x_1, n_2 >= n_1, x_2 >= e_2), 55 windows contain
  integers of the right residue: **75 943 integers in total**.
- Each was followed exactly with Python integers and discarded by a necessary condition:
  - **74 842** fall below the envelope (x_j < e_j, Lemma S3) at some block;
  - **1 101** have a later minimum below n_1, so n_1 is not the global minimum.

  **No survivor, no cycle.** QED.

*Proof (route B, independent cross-check).* No identity window is used beyond S4's range for n_1.
- x_3 >= e_3 = 121.52 requires the first two blocks to grow fast. Enumerate every
  (k_1, l_1, k_2, l_2) for which rigorous upper bounds still allow x_2 >= e_2 and x_3 >= e_3.
- For each, solve the 2-adic congruence that fixes a = (n_1+1)/2^{k_1} modulo
  2^{l_1+k_2+l_2+1}, and list every n_1 in S4's range.
- **Result: no admissible n_1 exists for any of the shape combinations** (count in
  `results/stage2.md`). Reason: the growth needed (k_1 + k_2 >= 82 + 1.71 (l_1 + l_2)) fixes more
  than 85 low bits of n_1, while S4's range holds only ~2^69.4 integers. QED.
- *d = 1 / n_0 > 0 lines:* S1 (d = 1 form), S2, and the trajectories themselves, which are those of
  3n+1. Every discarding step is a d = 1 statement; the d-generic code with d = 5, 7, ... finds
  the controls (C2).

**Interaction with direction C (Lemma C1)** (read before starting, as instructed):
- C1's force is D(k', S') | d for *mechanical* vectors.
- Here gcd(K, K+L) = gcd(q43, p43) = 1, D = 2^{p43} - 3^{q43} is astronomically larger than 1,
  and a 92-block vector with this K is far from mechanical (mechanical vectors with
  S/k ~ 1.585 have L ~ 1.2e20 blocks).
- S5 does **not** use D | Sigma rigidity at all. It uses integrality only through 2-adic
  congruences on n_1 (the first k_i + l_i + 1 bits of each block), plus the exact trajectory.

**Corollary S6** [PROVED, given A4 (H23 Thm 21 + SdW10 Lemma 16) + Barina 2025 + S5]
There is no nontrivial 92-cycle of 3n+1. With H23 Thm 23 (m <= 91): **every nontrivial cycle has
m >= 93 local minima.**
- *Where X0 enters:* only through A4 (the candidate list). S5 itself does not use X0.

## 3. Falsification tests

| Test | Criterion (pre-registered) | Script | Result | Verdict |
|---|---|---|---|---|
| SdW10 first | record what Cor 5 / Lemma 7 / lattice give | `stage2_run.py` | 2^49.40 < x_min < 2^79.77; lattice does not analyse single pairs | not settled. Recorded. |
| C1 | m = 91, H23 X0, pair (q43, p43 - q43) must be excluded | `stage2_run.py` | excluded before any search: e_2 = 121.5 > delta * 73.34 - 1 = 115.2 | PASS |
| C1' | trivial cycle and repeats r <= 6 must be returned | `stage2_run.py`, `test_single_candidate.py` | n_1 = 1 for all r | PASS |
| C2 | every d > 0, m >= 1 control: true minimum returned | `stage2_run.py` | 89/89 | PASS |
| C3 | planted real-scale solutions must be found | `stage2_run.py` | 12/12, each the only candidate over the full shape enumeration | PASS (scope below) |
| filter d = 1 | d = 1 identity fails on d != 1 controls; general form holds on all | `stage2_run.py` | 113/115 fail (the other two: d = 1, and m = 0); general 115/115 | PASS |
| filter n_0 > 0 | positivity fails on d < 0 controls | `stage2_run.py` | exactly the 26 d < 0 controls | PASS |
| main | SUCCESS / SURVIVES / INCONCLUSIVE as defined | `stage2_run.py` | 75 943 candidates, 0 survivors | **SUCCESS** |
| cross-check | (added, not pre-registered) independent route B | `stage2_run.py` | 0 admissible n_1 | agrees |
| independent numbers | (added) S4 constants recomputed without shared code | `independent_bounds.py` | identical to all printed digits | agrees |

**Scope of C3 (honest limitation).** A planted solution cannot reproduce the real problem's
envelope: no integer near 2^73.3 grows fast enough over two blocks (that is the content of S5).
So C3 plants a real integer, declares positions >= 3 to be virtual minima >= 2^400 (instead of
the budget envelope) and switches the budget off. It thereby tests the shape enumeration, windows,
residues and verification at full numeric scale, but not the envelope formula. The envelope
formula is tested by:
- C2, at small scale;
- the closed-form recomputation in `independent_bounds.py`;
- route B, which shares e_2, e_3 but none of the window code.

**How we handled the bug rule.** Pre-registration said a SUCCESS counts as a bug until C3 finds a
planted solution. The first two C3 versions *failed*, so the success was not believed at that
point. The cause in both cases was test-harness design (a too-weak fake envelope hit the candidate
cap; K' = 1 tripped the separate check sum k <= K), not the search. Both were fixed in the harness
only; the search code was untouched between the main run and the passing C3 run.

## 4. Proposed RESULTS.md entries

- Survived: `[PROVED, computer-assisted]` no cycle of 3n+1 on positive integers has m = 92,
  K = 205632218873398596256, L = 120287136981023372109 (→ report_stage2.md S5). Pending review by R.
- Survived: `[PROVED, given A4 + Barina 2025 + S5]` **no nontrivial m-cycle for m <= 92**
  (improves H23's m <= 91 by one) (→ S6). Pending review by R.
- Survived (tool): `[PROVED]` block product identity
  2^{K+L}/3^K = prod (n_{i+1}+d)/(n_{i+1}+d 2^{-l_i}) (auxiliary for all d; its d = 1 form
  plus the K-budget pins the global minimum of a given (K, L, m) to a thin window) (→ S1–S4).
- Inconclusive (unchanged): H23 Thm 23 eps values. **The corrigendum is ruled out as the
  explanation**: the Thm 21 statement is identical in v1/v2/v3 and the corrigendum; 0/384
  conventions reproduce all v3 values; v3 step 7 needs a 0.196% larger v that no convention gives
  (→ section 0).

## 5. Questions for the owner before Stage 3

1. **Review.** S5 is a computer-assisted exclusion of one (K, L). Should the R role review it
   before it is written into RESULTS? R would recheck in particular Lemma S3's envelope and the
   exactness of `residue`/`verify`. Separately: should S1–S5 be formalised in Lean (direction L)?
   S1 is a short algebraic identity; S5 would need a checked certificate (the 1 290 shapes /
   55 windows list).
2. **Stage 3 target.** At X0 = 2^71 the surviving pairs for m = 93..101 number
   2, 3, 4, 6, 7, 9, 11, 18, 29 (A4). The same code applies to each pair unchanged. Should Stage 3
   run it on them? If all fall, that would give m >= 102 at the current X0 without waiting for X0
   to grow. Or do you prefer to stop at m >= 93 and have it reviewed first?
3. **Write-up.** If S5/S6 survive review, do you want a short self-contained note (identity +
   pinning + certificate) aimed at being checkable by outsiders?
