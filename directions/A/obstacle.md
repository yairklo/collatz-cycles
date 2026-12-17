# Direction A, Stage 1, task 1: the chain of inequalities for m-cycles, and where it breaks

Sources: [H23] Hercher, arXiv:2201.00406v3 + JIS corrigendum; [SdW10] Simons–de Weger v1.44
(2010), the version H23 cites as [12]. Line references are to those texts. Every number here is
produced by `reproduce.py` / `update_x0.py`; see `results/`.

Notation (H23 = SdW10): a nontrivial cycle of C(n) = n/2 or (3n+1)/2 has K odd elements and
L even elements; K + L = our S, K = our k. Local minima n_1..n_m, run lengths k_i (o-steps) and
l_i (e-steps), sum k_i = K, sum l_i = L. delta = log 3 / log 2.
Lambda = (K+L) log 2 - K log 3. T(n_i) = sum_{t<k_i} 1/C^t(n_i).

## The chain (lower bound on K, from below)

| # | Inequality | Source | X0? | d = 1 / n_0 > 0 line |
|---|---|---|---|---|
| I0 | every element of a nontrivial cycle is > X0 | Barina 2025 (X0 = 2^71) | **defines X0** | **d = 1**: a computation about 3n+1 only. **n_0 > 0**: it covers positive integers only. |
| I1 | 2^{K+L} = prod_{odd n}(3 + 1/n) | H23 Thm 16 proof | – | **d = 1**: the "+1/n". **n_0 > 0**: "obviously larger than 3^K" needs 1/n > 0. |
| I2 | delta < (K+L)/K < delta + (1/(3K log 2)) sum_i T(n_i) | H23 Thm 16 (AM-GM) | – | inherits I1 |
| I3 | T(n_i) < 3/n_i < 3/X0 | H23 Remark 7 | yes | C(n) > 3n/2 needs d > 0 |
| I4 | n_i = -1 mod 2^{k_i}, so k_i <= log2(n_i + 1) | H23 Lemma 8 | – | **d = 1**: C^k(a 2^k - 1) = a 3^k - 1 |
| I5 | l_i >= 2 implies (n_i - 1)/2 merges into the cycle, so (n_i - 1)/2 > X0 | H23 Lemma 9 + I0 | yes | **d = 1** in both halves |
| I6 | sum_{i<=m1} T(n_i) < (97 m1 + 73)/(54 X0) | H23 Cor 13, Thm 14 (case analysis on k_i, l_i using I3–I5) | yes | inherits I4, I5 |
| I7 | n_{i+1} < n_i^delta | H23 Lemma 20 = SdW10 Lemma 6 | needs n_i > 3 | **d = 1**: C^{k_i}(n_i) = a 3^{k_i} - 1 |
| I8 | Thm 21: if (delta^{m2}-1)/(delta-1) log2(162 X0/97) <= (m2/m) K, then sum T < (97(m-m2)+73)/(54 X0) + 3/(2^v - 1) + 3(m2-1)/(2^v - 1)^delta, with v = (m2/m) K (delta-1)/(delta^{m2}-1) | H23 Thm 21 + corrigendum | **twice**: the premise and the first term | inherits I4–I7 |
| I9 | so (K+L)/K lies in (delta, delta + eps(m, K, X0)), and eps decreases in K | I2 + I8 | yes | – |
| I10 | K >= smallest denominator of a fraction in (delta, delta + eps); iterate | H23 Lemma 22 (Legendre / Stern–Brocot) | – | auxiliary (pure Diophantine approximation) |
| I0' | start of the iteration: K > q_n whenever q_n + q_{n+1} <= log2 X0 / m | SdW10 Lemma 10 (from Lambda < m/X0, SdW10 Cor 5) | yes | inherits I1 |

## The chain (upper bound on K, from above). X0 enters only negligibly (through SdW10's b)

| # | Inequality | Source |
|---|---|---|
| U1 | 0 < Lambda < sum 1/x_i <= m / x_min | SdW10 Lemma 4, Cor 5 (d = 1 in the chain equation 3^{k_i} a_i - 1 = 2^{k_{i+1}+l_i} a_{i+1} - 2^{l_i}) |
| U2 | x_{i+1} < b^delta x_i^delta, so Lambda < m c_m 2^{-K (delta-1)/(delta^m - 1)} | SdW10 Lemmas 6, 7 |
| U3 | Lambda > exp(-13.3 (0.46057 + log K)) | SdW10 Lemma 12, from Rhin 1987. **Quoted, not re-derived** (Rhin's paper is not checked) |
| U4 | U2 + U3 give K < K1(m); Legendre + the largest even-index partial quotient A(m) before q_{n(m)} give K < K2(m) ~ 1.45 m delta^m (m near 90–100) | SdW10 Lemmas 14, 16 |

A nontrivial m-cycle is excluded when the bootstrap I0' → I10 pushes K above K2(m).

## Why it stops near m = 92, and why it gives nothing for m much larger than about 100

1. **Two regimes of I8.** While K < K*(m) := (delta^m - 1)/(delta - 1) * log2(162 X0/97), the
   best admissible m2 is < m. Then eps >= (97(m - m2) + 73)/(54 X0) / (3K log 2): the gain is only
   ~1/(K X0). A generic interval of width eps has smallest denominator ~ eps^{-1/2}, so the
   iteration settles at K = O(X0) times continued-fraction luck. Once K >= K*(m), m2 = m is
   admissible, eps ~ 2^{-v}/K with v ~ K / delta^m, and the bootstrap runs away. This is how H23
   reaches 7.94e21 at m = 91.
   [PROVED, as arithmetic on H23 Thm 21; the K*(m) values are in `results/update_x0.json`.]
2. **The runaway threshold and the upper bound grow at the same rate delta^m.**
   K*(m)/K2(m) ~ log2(1.67 X0) / ((delta - 1) k2(m) m), about 86/m at X0 = 2^71. To reach the
   runaway, the pre-runaway level (~X0) must already exceed a constant times delta^m. That
   holds only for m <~ log_delta X0 - O(log log X0), which is ~96–107 at X0 = 2^71.
   Beyond that, I0'–I10 can never meet U4.
   [HEURISTIC: an order-of-magnitude reading. The exact behaviour is in the min-X0 table below.]
3. **The concrete obstruction at m = 92 is one fraction.** At X0 = 2^71, the iteration for
   92 <= m <= 100 stalls at K = q43 = 205 632 218 873 398 596 256. The convergent
   p43/q43 = 325 919 355 854 421 968 365 / q43 is followed by the partial quotient a44 = 37, so
   it is an exceptionally good upper approximation: p43/q43 - delta = 6.2447e-43. At K = q43,
   I8 with m = 92 gives eps = 3.19e-42 (best m2 = 91), which is 5.1 times too large to exclude it.
   The next fraction above delta has denominator q43 + q44 = 7.94e21, larger than
   K2(92) = 3.42e20. **So a nontrivial 92-cycle must have exactly K = q43 and
   L = 120 287 136 981 023 372 109** (`results/update_x0.md`, section d). This is the
   analogue of SdW10 Lemma 18's candidate lists. [PROVED, given H23 Thm 21 and SdW10 Lemma 16.]
4. **X0 plays two roles in I8.** A larger X0 shrinks the first term, but it also raises the
   premise log2(162 X0/97). At K = q43 the premise for m2 = m - 1 = 91 has very little margin
   ((delta^91 - 1)/(delta - 1) * log2(1.67 * 2^71) = 1.96e20 against (91/92) q43 = 2.03e20).
   So a modest increase of X0 can push the best m2 down and make the first term larger.
   That is why m = 92 needs X0 >= 7.3 * 2^71, not the 5.1 * 2^71 from point 3.

## How much each ingredient would have to improve to add +10 (i.e. m <= 101)

Baseline: X0 = 2^71 proves m <= 91 (no change from H23). Numbers from `results/update_x0.md`.

| Ingredient | Needed for m <= 92 | Needed for m <= 101 (+10) | Comment |
|---|---|---|---|
| X0 (I0) | >= 14 948 * 2^60 = 2^73.87 (7.3x) | >= 68 575 * 2^60 = 2^76.07 (33.5x) | [VERIFIED NUMERICALLY] Bisection with a monotonicity spot check. m = 110 needs 2^83.6 and m = 120 needs 2^84.8. At the 2020–2025 rate (2^68 → 2^71, i.e. ~0.6 bit/year [SECONDARY: LITERATURE.md]), 2^76 is ~8 years away. [HEURISTIC] |
| Constant 97/54 in I6 (per-minimum average of T) | <= 0.246 (factor 0.137) | <= 0.0536 (factor 0.0299) | [VERIFIED NUMERICALLY] Since T(n_i) >= 1/n_i and minima can sit near X0, a constant this small cannot come from local case analysis alone. [HEURISTIC] H23 Cor 19's computer search reached about 1 (at 704 * 2^60). |
| Upper bound K2(m) (U2–U4) | must drop by factor 1.67 | factor 300 (K2(101) = 2.33e22 vs the stall 7.77e19) | Improving Rhin's constant (U3) cannot do it: it acts only through A(m). Even A(m) = 0 gives J2(92) = 3.21e20 > q43. The delta^m in U2 would have to improve; SdW10 section 8 believe it is essentially sharp [quoted opinion]. |
| Premise of Thm 21 (I8): the factor log2(162 X0/97) | – | – | Any idea that lets m2 = m be used at K ~ X0 * const instead of K ~ delta^m log X0 would change the picture qualitatively. No such idea is known to us. [CONJECTURE: this is where a Stage-2 "new idea" would have to act.] |

## Status of the K bound (all m)

H23 Cor 29 (computer-assisted, 5 weeks of CPU; not re-run by us): X0 >= 3 * 2^69 implies
K > 1.375e11. Barina's 2^71 satisfies this, so **K >= q23 = 137 528 045 312**.
[PROVED, conditional on H23 Cor 29 and Barina 2025.] Without the computer step, H23 Thm 27 at
2^71 gives only K >= 72 057 431 991 (the old 7.2e10 level). The next level, K >= 890 638 885 193,
needs X0 >= 2^75.0 with Thm 27, or 2^75.4 with the Eliahou bound.
