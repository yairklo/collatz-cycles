# Literature brief — cycles of 3n+1 and 3n+d

Compiled 2026-12-17 by the project manager (Claude). Every number is tagged:
**[VERIFIED: source]** = checked against the paper's abstract/journal page or a primary listing;
**[SECONDARY]** = seen only in a secondary source; **[INFERENCE]** = our own deduction from verified
facts — check before relying on it. Do not upgrade a tag without reading the primary source.

Reference PDFs are **not** in this repo (copyright). Links are given; most are open access.

---

## 1. Definitions and conventions in the literature

| Term | Meaning | Our notation |
|---|---|---|
| Terras / "Collatz operator" C | n → n/2 (even), n → (3n+1)/2 (odd) | — |
| o-step / e-step (Hercher) | (3n+1)/2 step / n/2 step | an odd element with exponent e_i = one o-step + (e_i − 1) e-steps |
| K (Hercher, Eliahou) | number of o-steps = odd elements of a cycle | **k** |
| cycle length (Eliahou) | number of elements under C (odd + even) | **k + (S − k) = S** |
| m-cycle (Simons–de Weger, Hercher) | cycle with exactly m local minima (= m local maxima = m blocks of consecutive o-steps) | **m = #{i : e_i ≥ 2}** |
| 1-cycle / circuit (Steiner) | m = 1 | m = 1 |
| 3x+d / 3x+q, d ≡ ±1 (mod 6) | Lagarias's generalization | same d |
| primitive cycle | gcd(elements, d) = 1 | same |

Equivalence used everywhere: cycles of 3n+d on negative integers = cycles of 3n−d on positive
integers (Kaneda, Belaga–Mignotte). So 3n−1 on positives = 3n+1 on negatives.
[VERIFIED: Kaneda, arXiv:1010.6206]

## 2. Known results

### 2.1 Computational verification limit X0
- All n ≤ **2^71** reach 1. Barina, *Improved verification limit for the convergence of the Collatz
  conjecture*, J. Supercomputing 81 (2025), art. 810, doi:10.1007/s11227-025-07337-0.
  [VERIFIED: Springer abstract]
- History of the same project: 2^68 (2020), 2^69 (2021), 2^70 (Sept 2023), 1.5·2^70 (Nov 2023),
  2^71 (Jan 2025). [SECONDARY: HLF blog summarising Barina's project page]
- Earlier paper: Barina, *Convergence verification of the Collatz problem*, J. Supercomputing 77
  (2021) 2681–2688 (2^68). [VERIFIED: reference list of Hercher 2023]
- New algorithm (Feb 2026) claims < 2× cost per extra bit and discusses negative n:
  Angeltveit, arXiv:2602.10466. [VERIFIED: arXiv abstract] — no new limit claimed in the abstract.

### 2.2 m-cycles (blocks)
- **Steiner (1977)**: no nontrivial 1-cycles (circuits). R. P. Steiner, *A theorem on the Syracuse
  problem*, Proc. 7th Manitoba Conference on Numerical Mathematics (1977). Method: Baker-type
  linear forms in logs + continued fraction of log2 3. [VERIFIED: title/venue via Simons 2005 refs]
  Steiner also treated qx+1 for q = 5, 7 (Fibonacci Quarterly 19.3, 1981). [VERIFIED: FQ scan]
- **Simons (2005)**: no nontrivial 2-cycles, Math. Comp. 74 (2005) 1565–1572. Lower bound on cycle
  length from ratios of elements; upper bound from Laurent–Mignotte–Nesterenko (linear forms in
  two logarithms); then convergents of log2 3. [VERIFIED: AMS abstract]
- **Simons & de Weger (2005)**: no nontrivial m-cycles for **m ≤ 68**, Acta Arith. 117 (2005)
  51–70, doi:10.4064/aa117-1-3. Transcendence theory + computational Diophantine approximation
  + generalization of Steiner/Simons. [VERIFIED: journal abstract]
  Updated to m ≥ 76 with a later X0 (2010); m ≥ 83 with X0 known in 2022.
  [VERIFIED: Hercher 2023 abstract]
> ### ⚠ 2026 UPDATE — THE m-BOUND HAS MOVED WELL PAST 91. READ THIS FIRST.
> This brief was written on 2026-12-17 with m ≤ 91 as the state of the art. That was **wrong**:
> the bound moved several times during 2026, after the manager's knowledge cutoff, and the
> stage-0 searches did not surface it. Current picture, checked 2026-12-18:
> - **Hercher, m ≤ 91** (JIS 26, Art. 23.3.5, 2023) — **corrigendum dated 14 June 2026**; the
>   error it repairs was found by **Xinjun Wang**. [VERIFIED]
> - **Wang, m ≤ 95**, *Integers* (2026). Peer-reviewed journal. [SECONDARY — seen in another
>   project's reference list; confirm against the journal before citing]
> - **Alick, m ≤ 101** — Lean 4, kernel-checked: `Collatz.no_101_cycle_2_71` proves every positive
>   cycle other than 1→2→1 has **≥ 102 local minima**, from two hypotheses (Barina's X0 = 2^71 and
>   Rhin's bound, both parameters of the theorem, not axioms). Axiom audit: only propext,
>   Classical.choice, Quot.sound; no `sorry`, no `native_decide`, CI-enforced. **Not refereed**;
>   written with AI assistance. Method: a "two-rise bound" (finite 2-adic computation, kernel-checked
>   for N ≤ 23 446) plus a "chain bound" on consecutive minima, with per-m certificates for
>   m = 92..101. Its worst case is m = 101 at K = q41 = 77 692 117 359 936 589 403.
>   github.com/justinalick/collatz-m-cycles-101-lean [VERIFIED: repo page]
> - **Sadeghi (2026)**: an independent Lean proof through m ≤ 91. [SECONDARY: MathWorld]
> - Claims of **m ≤ 110** and **m ≤ 126** exist as self-published, AI-generated pre-releases
>   (github LeeMarshall1113/collatz-m-cycles; Abd0r/collatz-m-cycles-launch-gate). **Unverified —
>   do not cite, and do not assume they are wrong either.** [VERIFIED: the claims exist]
>
> **Consequence for this project:** direction A's Stage-2 result (m ≥ 93) is **superseded**, and
> Alick's method is essentially A's, further developed. See RESULTS.md.

- **Hercher (2023)**: no nontrivial m-cycles for **m ≤ 91**. *There are no Collatz m-cycles with
  m ≤ 91*, J. Integer Sequences 26 (2023), Article 23.3.5; arXiv:2201.00406 (v1–v2 said m ≤ 90).
  **A corrigendum exists** (error in the proof of Theorem 21) — read it together with the paper:
  https://cs.uwaterloo.ca/journals/JIS/VOL26/Hercher/corrigendum.pdf [VERIFIED]

### 2.3 Number of odd elements / length
- **Eliahou (1993)**: a nontrivial cycle has at least **17 087 915** elements (under C).
  Discrete Math. 118 (1993) 45–56, doi:10.1016/0012-365X(93)90052-U. [VERIFIED: UNIGE abstract]
  Length must be of the form 301994a + 17087915b + 85137581c (a,b,c ≥ 0, b ≥ 1, ac = 0) for the
  X0 of 1993. [SECONDARY: arXiv:2008.11103]
- Hercher & Puchert (Die Wurzel, 2018): **K > 7.2·10^10** odd elements.
  [VERIFIED: stated in Hercher 2023; the Wurzel papers themselves are in German, not checked]
- Hercher 2023 shows: if all n ≤ **3·2^69** converge, then **K ≥ 1.375·10^11**.
  [VERIFIED: Hercher 2023 abstract]
- **[INFERENCE]** Barina's 2^71 ≥ 3·2^69 = 1.5·2^70, so the hypothesis is satisfied and
  K ≥ 1.375·10^11 should now hold unconditionally. We have not seen this stated in print. Also,
  re-running Hercher's m-bound computation with X0 = 2^71 may raise m ≥ 92 → see DIRECTIONS.md (A).
- Halbeisen & Hungerbühler, *Optimal bounds for the length of rational Collatz cycles*, Acta
  Arith. 78.3 (1997), starting p. 227: log2(3 + 1/M) < |Ω|/|Ω1| ≤ log2(3 + 1/m) with m = min, M = max.
  [VERIFIED: paper first page; the inequality form via Martiny 2015 slides — SECONDARY]

### 2.4 The 3x+d family (our control systems)
- **Lagarias (1990)**, *The set of rational cycles for the 3x+1 problem*, Acta Arith. 56 (1990)
  33–53. Cycles of 3x+d with gcd(n,d)=1 = rational cycles of 3x+1 with denominator d.
  [VERIFIED: IMPAN + Bell–Lagarias 2015 intro]
- **Belaga & Mignotte (1998)**, *Embedding the 3x+1 conjecture in a 3x+d context*, Exp. Math. 7(2)
  145–151. Uses linear forms in logarithms; lists d=−1 cycles {5,7}, {17,…,91} and d=5 cycles
  {19,31,49}, {23,37,29} — matching our controls/cycles.json. [VERIFIED: Project Euclid PDF]
- Belaga (2003), *Effective polynomial upper bounds to perigees and numbers of (3x+d)-cycles of a
  given oddlength*, Acta Arith. 106(2) 197–206; short proof in Kaneda, Fibonacci Quart. 53(2) /
  arXiv:1010.6206. [VERIFIED: Lagarias bibliography II, Kaneda abstract]
- Belaga & Mignotte (2000), report with extensive 3x+d cycle data (HAL hal-00129656).
  [VERIFIED: Lagarias bibliography II]
- Conjectures (open): every d ≡ ±1 (mod 6) has finitely many primitive cycles; d > 0 has at
  least one. [VERIFIED: Holden, Fibonacci Quart. 49.2; Kaneda]

### 2.5 Background / surveys
- Lagarias, annotated bibliographies arXiv:math/0309224 (1963–1999) and arXiv:math/0608208
  (2000–2009); book *The Ultimate Challenge: The 3x+1 Problem*, AMS 2010. [VERIFIED]
- Böhm & Sontacchi (1978): the cycle equation / rational cycles. [SECONDARY: cited by Belaga–
  Mignotte and Brent; original not checked]
- Tao, *Almost all orbits of the Collatz map attain almost bounded values*, Forum Math. Pi 10
  (2022) e12. Not about cycles; do not use as a cycle result. [VERIFIED: reference list]

## 3. Techniques and what limits them

1. **Linear forms in logarithms (Baker; Laurent–Mignotte–Nesterenko for two logs; Rhin).**
   Lower-bounds |S·log2 − k·log3|, hence 2^S − 3^k ≥ 3^k · exp(−c·log k·…) — only polynomially
   small relative to 3^k. Combined with n_0 = Σ/(2^S−3^k) this caps n_0 from above for a given
   *shape* of cycle; X0 then forces k large. Limitation: the bound on n_0 depends on how Σ is
   controlled, which is easy for 1 block (Steiner) and gets weaker as the number of blocks m grows.
2. **Continued fractions of log2 3 (convergents 1, 2, 3/2, 8/5, 19/12, 65/41, 84/53, 485/306, …).**
   Turns "k must be large" into "S/k must be an extremely good approximation". Limitation: only
   excludes ranges; it cannot exclude infinitely many k.
3. **Computational verification (X0).** Every bound above is "nontrivial cycle ⇒ min element > X0".
   Growth of the m-bound is roughly tied to log X0, so it is slow.
4. **Rational-cycle / 3x+d embedding (Lagarias, Belaga–Mignotte).** Shows any structural argument
   must distinguish d = 1 from d = 5, −1, … — the source of our mandatory filter.

## 4. Known dead ends and warnings

- **Pure size / growth arguments** ("the product of (3 + 1/n_i) can't equal 2^S") — the identity
  2^S = Π(3 + d/n_i) is satisfied by every control cycle; any argument using only it fails the filter.
- **Divisibility of Σ by 2^S − 3^k without using d = 1**: for d = 5 the cycle 19 → 31 → 49 has
  2^5 − 3^3 = 5 = d; arguments must explain why D | Σ fails for d = 1 but D | 5Σ succeeds.
- **Many "proofs" of no nontrivial cycles exist and are not accepted** — e.g. arXiv:2112.12962
  (math.GM, 16 versions), Zenodo records 17266036 and 17233993 (2025, "Skeleton bound" /
  "Δk automaton"), arXiv:1507.05039, arXiv:2309.09991. Do **not** cite them as results. If your
  argument resembles one of them, that is a red flag: find where it fails on controls/cycles.json.
- Extending m-bounds is known to scale slowly with X0 (Simons–de Weger estimated the growth from
  the rate of X0 increase; see Hercher 2023 §1). Expect small increments, not breakthroughs.
