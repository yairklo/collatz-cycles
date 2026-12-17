# Direction A, Stage 1 report: Diophantine bounds with X0 = 2^71

**One-line result:** X0 = 2^71 does **not** extend Hercher's m-bound past m <= 91. What it gives:
- K >= 137 528 045 312 for every nontrivial cycle (conditional on H23's computer-assisted
  Cor 29);
- stronger per-m lower bounds on K;
- the exact obstruction at m = 92: a single (K, L) candidate, which needs X0 >= 2^73.87 to fall.

Branch `agent/a-claude`. Files: `falsification.md` (criteria, committed before any code),
`dioph.py` (machinery), `reproduce.py` (step 2), `update_x0.py` (step 3),
`controls_check.py` (rule 2), `test_dioph.py` (self-tests), `obstacle.md` (step 1),
`results/*.md|json` (generated, never hand-edited).
Requires `mpmath` (`pip install mpmath`); everything else is standard library.
Reproduce with:
`python3 directions/A/test_dioph.py && python3 directions/A/reproduce.py && python3 directions/A/update_x0.py && python3 directions/A/controls_check.py`
(about 15 minutes in total, most of it in update_x0's candidate enumeration).

Primary sources downloaded and read for this stage (so their tags are now [VERIFIED: primary]):
[H23] arXiv:2201.00406v3 plus the JIS corrigendum; [SdW10] Simons–de Weger v1.44 (2010),
deweger.net. **Not read:** Rhin 1987 (the constant 13.3 in SdW10 Lemma 12), Barina 2025 (taken from
LITERATURE.md, [VERIFIED: Springer abstract]), and Hercher's Cor 29 program.

## 1. What was attempted (with tags)

1. `obstacle.md`: the full chain of inequalities, lower side (I0–I10) and upper side (U1–U4),
   with where X0 enters and where d = 1 / n_0 > 0 enter. It explains why the method stops near
   m ~ log_delta X0 and what each ingredient would need for +10. [PROVED for the arithmetic
   statements; the asymptotic explanation is HEURISTIC, as marked there.]
2. Reproduction (step 2) of SdW10 and H23 with one pipeline (`dioph.py`) in exact / interval
   arithmetic: **112 of 116 gating items match; 4 deviations, all analysed (section 3).**
   Every integer and every final bound reproduces exactly:
   - continued fraction of delta; q19–q21; all 15 SdW Cor 11 rows; K1 table 8/8;
     n(m), A(m) 4/4 ranges;
   - SdW Lemma 15 (m <= 63) and Lemma 17 (m <= 68);
   - H23 Thm 23 chain: m2 7/7, K 7/7;
   - H23 Remark 28 (3781, 2836, 1.1032e-22); H23 Table 1 Thm-21 rows (m <= 98, m <= 117).
   [VERIFIED NUMERICALLY]
3. Recomputation with X0 = 2^71 (step 3), see lemmas A1–A5 below.
4. Control-set run of every ingredient in its d = 1 form (`results/controls.md`).

## 2. Lemmas

These are re-applications of published theorems with a new X0, not new mathematics.
Their "d = 1 line" and "n_0 > 0 line" are those of the H23/SdW10 ingredients they rest on.
Each line was confirmed empirically: in its d = 1 form, each ingredient rejects some control
cycle with d != 1 or d < 0 (table at the end of this section).

**A1** [PROVED, conditional on H23 Cor 29 (computer-assisted, not re-run) and Barina 2025]
Every nontrivial cycle of 3n+1 on positive integers has K >= q23 = 137 528 045 312 odd elements
(so K > 1.375e11, confirming the RESULTS.md [INFERENCE]).
*Proof:* 2^71 >= 1536 * 2^60, the hypothesis of H23 Cor 29 (exact integer check in
`update_x0.py`). Cor 29 gives (K+L)/K < delta + 1.1032e-22. The smallest denominator in that
interval is q23 (`reproduce.py`, Remark 28 rows).
- *d = 1 line:* H23 Lemma 26 proof, case k_i = 1: "C^2(n_i) >= X0 + 1". This uses
  C^2(4a+1) = 3a+1 (d = 1) and that every n <= X0 reaches 1 (3n+1 verification). Also
  Thm 16: 2^{K+L} = prod(3 + 1/n).
- *n_0 > 0 line:* H23 Thm 16 proof, "the right-hand side is obviously larger than 3^K"
  (needs 1/n > 0). Also Remark 7, n_i > X0 > 0.
- Without the computer step (Thm 27 alone at 2^71): K >= 72 057 431 991 only.

**A2** [PROVED, given H23 Thm 21 (as corrected), H23 Lemma 22, SdW10 Lemma 10, Barina 2025;
each m checked individually with rigorous interval arithmetic]
With X0 = 2^71, an m-cycle has
- K >= 205 632 218 873 398 596 256 (= q43) for 92 <= m <= 100,
- K >= 77 692 117 359 936 589 403 (= q41) for 101 <= m <= 124,
- K >= 27 444 133 206 411 171 953 (= q39) for 125 <= m <= 186,
- K >= 4 640 282 259 296 926 456 (= q37) for 187 <= m <= 240.

This improves the Thm-21 rows of H23 Table 1, which with X0 = 704 * 2^60 had K > 7.76e19 for
m <= 98 and K > 2.74e19 for m <= 117. H23's Cor 19 rows are computer-assisted at that X0;
we did not redo them.
- *d = 1 line:* H23 Lemma 8 proof, "C^k(n) = a 3^k - 1" (feeds k_i <= log2(n_i + 1) in
  Thm 21). H23 Lemma 9 (merging of (n_i - 1)/2, the "3^{k_i} - 1)/4" computation). H23 Lemma 20
  proof, "n_{i+1} <= (a 3^{k_i} - 1)/2".
- *n_0 > 0 line:* Thm 16 lower inequality 3^K < 2^{K+L} (also: SdW10 matrix equation, "a_i > 0
  imply Delta > 0").
- *Code:* every one of these enters through `dioph.h23_eps_thm21` (the Thm 21 formula) and
  `dioph.h23_m2_admissible` (its premise). They are not re-proved in code.

**A3** [VERIFIED NUMERICALLY; a negative result]
H23's method with X0 = 2^71 proves no m >= 92 (m = 92..101 checked, both the "largest m2" rule
printed in H23 and the "best m2" rule, with start values 7e11 and SdW Lemma 10).
The smallest X0 = c * 2^60 for which the same code proves m:

| m | 92 | 93 | 96 | 101 | 110 | 120 |
|---|---|---|---|---|---|---|
| c | 14 948 | 21 896 | 39 401 | 68 575 | 12 690 925 | 28 276 453 |
| log2 X0 | 73.87 | 74.42 | 75.27 | 76.07 | 83.60 | 84.75 |

The same code with H23's X0 proves m = 91 and not m = 92 (F2). The minimal X0 for m = 91 is
539 * 2^60, below H23's 704 * 2^60, as it should be.

**A4** [PROVED, given H23 Thm 21 and SdW10 Lemma 16; candidates enumerated rigorously]
With X0 = 2^71, a nontrivial 92-cycle must have exactly K = 205 632 218 873 398 596 256 and
L = 120 287 136 981 023 372 109, i.e. (K+L)/K = p43/q43.
Number of surviving (K, L) candidates for m = 92, 93, 94, 95, 96, 97, 98, 99, 100, 101:
1, 2, 3, 4, 6, 7, 9, 11, 18, 29.
Reason: p43/q43 - delta = 6.2447e-43 (a44 = 37), while Thm 21 gives eps = 3.19e-42 at K = q43.
The next fraction above delta has denominator q43 + q44 = 7.94e21 > K2(92) = 3.42e20.
The 92-candidate needs x_min < 1.03e24 (SdW10 Cor 5). It falls by H23's method at X0 >= 2^73.87 (A3).
- *d = 1 / n_0 > 0 lines:* as in A2.

**A5** [PROVED, elementary: SdW10 Lemma 10 with X0 = 2^71]
The generalised-Crandall table at X0 = 2^71 (`results/update_x0.md`, section a). For example,
m <= 184 gives K > q36 = 4.24e18, and m <= 1 837 610 656 gives K > q23.
- *d = 1 / n_0 > 0 line:* SdW10 Cor 5, 0 < Lambda < m/X0 (Lemma 4: the chain equation with
  "-1", i.e. d = 1; "Delta > 0" from a_i > 0).

**Control-set evidence for the d = 1 / n_0 > 0 lines** (`results/controls.md`, X0 := min - 1):

| ingredient (d = 1 form) | rejects | rejects the d = 1 trivial cycle / repeats? |
|---|---|---|
| Thm 16 lower, 2^S > 3^k | all 26 d < 0 cycles | no |
| Thm 16 upper (AM-GM, d = 1) | 88 cycles, all d > 1 (e.g. d = 5: 1, 19, 23, 187, 347) | no |
| Lemma 8, n = -1 mod 2^k | 91 cycles with d != 1 | no |
| Lemma 8 with general d (n = -d mod 2^k) | 0, as expected: generic | no |
| Lemma 9 merging | 102 | no |
| Lemma 11 step (l >= 2 implies n > 2 X0) | 51 | no |
| Lemma 20 (with its hypothesis n_i > 3) | 8 (d = 19, 25, 29, 47, 49, 73, 79, 85) | no |
| Thm 27 sum bound | 6 (d = -49, -11, 5, 13, 37, 47) | no |
| "m >= 1" | d = -1, n = 1 (m = 0) | no |

Without its n_i > 3 hypothesis, Lemma 20 also rejects the trivial cycle (1 < 1^delta fails).
H23 assumes n_i > X0 > 3 there, so this is consistent.

## 3. Falsification tests

| Test | Criterion (written first, `falsification.md`, commit 7530d84) | Script | Result file | Verdict |
|---|---|---|---|---|
| F1 (step 2) | every listed published number matches (directed or nearest rounding) | `reproduce.py` | `results/reproduce.md` | **112/116; 4 deviations, so literally FAILED.** Analysis below. |
| F2 (step 3) | the same code path with H23's X0 returns H23's values; it does not prove m = 92; each claimed m exceeds K2(m) | `update_x0.py`, `reproduce.py` | `results/update_x0.md` | PASSED. Moot for the m-bound, since nothing beyond 91 is claimed. |
| F3 (rule 2) | d = 1 ingredients reject some d != 1 / d < 0 controls, never the d = 1 trivial cycle | `controls_check.py` | `results/controls.md` | PASSED |
| self-tests | brute-force checks of the Stern–Brocot routines; exact 2^p vs 3^q sides; monotonicity of eps and of the m2 premise | `test_dioph.py` | stdout | PASSED |

**The 4 F1 deviations** (full table and variants in `results/reproduce.md`):
- **SdW10 K2(64) < 6.4742e14.** Our direct value is 6.47410e14, which rounds up to 6.4741e14.
  SdW10's printed k2(64) = 1.5988 times 64 delta^64 is 6.47425e14, which rounds to the printed
  6.4742e14. So the paper evidently derived K2 from its rounded-up k2. The other 5 K2 rows are
  consistent with that too. Our value is the tighter correct one; nothing downstream uses K2(64).
- **H23 Thm 23 eps at steps 3 and 6** (printed 4.1e-38 and 5.3e-41; formula 3.96e-38 and
  5.15e-41). The printed values are 3–4% larger, i.e. weaker but still valid bounds. This is
  consistent with cruder arithmetic in the paper.
- **H23 Thm 23 eps at step 7** (printed 1.11e-43; formula 1.23e-43, 10% larger). Here m2 = m, so
  the eps formula is 3/(2^v - 1) + 3(m - 1)/(2^v - 1)^delta, with no X0 term. None of the
  variants we tried reproduces 1.11e-43: K truncated as printed, the "+1" typo in the proof of
  Thm 21, or the tail term alone. **The value printed in H23 is below what its own formula
  gives.** It is harmless: the smallest denominator is 7.94e21 for both values (that is
  q43 + q44), and that is the K H23 prints.

Our judgement: these are artefacts of the papers' arithmetic, not of our pipeline. Our pipeline
reproduces every m2, every K, every integer table entry and every final conclusion. And the one
eps that H23 prints smaller than its formula cannot be produced by any faithful implementation.
Still, the pre-registered rule said "any item". So **we report F1 as failed-as-written**, did not
loosen it, and ask the owner to rule (question 1). The step-3 results (A1–A5) use only quantities
that matched exactly, and A3 is a negative result, so it does not depend on the disputed eps values.

## 4. Proposed RESULTS.md entries

- Survived: `[PROVED, cond. on H23 Cor 29 + Barina 2025]` K >= 137 528 045 312 for every
  nontrivial cycle, confirming the [INFERENCE] (→ directions/A/report.md A1).
- Survived: `[PROVED, given H23 Thm 21 + SdW10]` with X0 = 2^71: 92 <= m <= 100 gives K >= q43 =
  2.0563e20; 101 <= m <= 124 gives K >= 7.769e19; 125 <= m <= 186 gives K >= 2.744e19 (→ A2).
- Survived: `[PROVED, given H23 Thm 21 + SdW10 Lemma 16]` with X0 = 2^71, a 92-cycle must have
  (K, L) = (205632218873398596256, 120287136981023372109) (→ A4).
- Killed: "Barina's X0 = 2^71 raises Hercher's m >= 92 bound". It does not: the method still
  stops at m <= 91, and m = 92 needs X0 >= 2^73.87; +10 needs 2^76.07 (→ A3, obstacle.md).
- Inconclusive: the H23 Thm 23 eps values are not exactly reproducible from its own Thm 21
  (step 7 printed 10% below the formula). The conclusion m <= 91 is unaffected (→ section 3).

## 5. Questions for the owner before Stage 2

1. **F1 ruling.** Do you accept the pipeline, given the 4 documented deviations? All four are
   printed-number artefacts, and all conclusions reproduce. Or should Stage 2 first ask Hercher
   about the Thm 23 step-7 eps?
2. **Stage 2 target.** Options:
   - (a) Attack the single 92-cycle candidate (K, L) = (q43, p43 - q43) directly, using SdW10's
     matrix equation / lattice method or a sharper Thm-21-type bound valid only at this K.
     Excluding one (K, L) is much easier than the general case, and would give m >= 93 at 2^71.
   - (b) Rerun Hercher's Cor 19 / Cor 29-style computer case analysis at X0 = 2^71 to lower the
     97/54 constant. That needs about 0.25 (A3 / obstacle.md) to get m = 92 this way.
   - (c) Stop direction A as "slow, X0-bound" and redirect effort.
3. **Scope.** Should Stage 2 also re-derive Rhin's constant (SdW10 Lemma 12, quoted here), or keep
   it as a cited input?
