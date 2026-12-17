# Direction A, Stage 1: falsification criteria (written BEFORE any computation was run)

Committed before any script in this directory existed. The git history is the timestamp.

Sources read for this stage (primary, downloaded 2026-12-17):
- [H23] C. Hercher, *There are no Collatz m-cycles with m <= 91*, arXiv:2201.00406v3 (4 Apr 2023),
  plus the JIS corrigendum (cs.uwaterloo.ca/journals/JIS/VOL26/Hercher/corrigendum.pdf).
- [SdW10] J. Simons, B. de Weger, *Theoretical and computational bounds for m-cycles of the 3n+1
  problem*, version 1.44 (31 Aug 2010), deweger.net/papers/[35a]SidW-3n+1-v1.44[2010].pdf.
  This is the "updated version [12]" that H23 cites. The Acta Arith. 2005 version is v1.3.

## Matching rule ("exactly")

A published number counts as reproduced when our exactly computed value, written with the
paper's number of significant digits, equals the printed value. We round in the direction of
the printed inequality: down for "X > value", up for "X < value". Rounding to nearest also counts
as a match, but the report must flag it. Integers (q_n, m-range endpoints, m2, n(m), A(m)) must
match digit for digit. Any other difference is a **mismatch**.

## F1: gating test for step 2 (the pipeline). If ANY item fails, STOP: step 3 means nothing.

F1a, SdW10 with X0 = 5*2^60:
 - continued fraction of delta = log 3 / log 2 starts [1;1,1,2,2,3,1,5,2,23,2,2,1,1,55,...];
   q19 = 397 573 379, q20 = 6 189 245 291, q21 = 6 586 818 670;
 - b = 0.64576..., c_2 = 0.76479...;
 - Corollary 11 (generalised Crandall, Lemma 10): all 15 Lemma-10 rows, i.e. the m-ranges
   (integers, exact) and the printed lower bounds on q_n;
 - Lemma 14 table: K1(m) for m = 2, 10, 63, 64, 100, 511, 512, 1000;
 - n(m), A(m) table: the rows 64..511, 512..551, 552..816, 817..1340;
 - Lemma 16 table: J2(m), K2(m) for m = 64, 67, 68, 90, 91, 100;
 - Lemma 15 (m <= 63) and Lemma 17 (m <= 68): the same comparison must give exactly 63 and 68.
   (A pipeline that proves 69 with SdW's inputs is also a mismatch.)

F1b, H23 Theorem 23 with X0 = 704*2^60, starting bound K > 7*10^11 and m = 91: the full chain
 (m2, eps, K) = (47, 6.9e-32, 5.2e15), (67, 5.1e-36, 3.97e17), (77, 4.1e-38, 4.64e18),
 (82, 2.3e-39, 2.74e19), (86, 2.3e-40, 7.76e19), (88, 5.3e-41, 2.05e20), (91, 1.11e-43, 7.94e21).
 Here m2 is the largest admissible m2 (Theorem 21 premise), eps is Theorem 21's bound, and K is the
 smallest denominator of a fraction in (delta, delta + eps) (Lemma 22).

F1c, H23 Remark 28: eps = 1/(3 log2 X0) at X0 = 3781*2^60 gives 1.1032e-22. 3781 and 2836
 (= 3781 * 3/4, rounded up) are the smallest multipliers c for which X0 = c*2^60 gives
 smallest denominator >= 1.3752e11 (= q23), for the Eliahou bound and for Theorem 27 respectively.

Secondary (recorded but not gating; a mismatch must be explained in the report): H23 Table 1.

## F2: falsification test for step 3 (the update to X0 = 2^71)

 - The SAME code path, run with X0 = 704*2^60 (and the same starting K), must return exactly the
   F1b values. Only the X0 argument may change between the two runs.
 - With X0 = 704*2^60, the per-m procedure must NOT prove m = 92. If it does, either H23 missed it
   or we have a bug. Then we stop and investigate before claiming anything.
 - Every claimed "no m-cycle for m <= M" must hold for EACH m in the range separately: the final
   lower bound on K must exceed the upper bound K2(m), recomputed per m by the F1a code.
   It must also exceed the uniform bound 1.4784*m*delta^m that SdW10 Thm 3(d) states for
   91 <= m <= 515619.
 - Rigour: delta and every eps are computed in interval arithmetic (mpmath.iv, >= 100 digits).
   Every comparison that decides a bound uses the conservative endpoint. Integer quantities
   (q_n, m-ranges) are exact.

## F3: control-set / 3n+d filter

Every ingredient lemma we use (H23 Lemma 8, Lemma 20, Theorem 16, the T-sum bound of Theorem 27)
is checked on controls/cycles.json, with "X0" read as (smallest element - 1). Expectation:
the d = 1-specific ingredients FAIL on some d != 1 or d = -1 control cycles. If an ingredient is
accepted by every control cycle, its proof does not use d = 1 / n_0 > 0. We then mark it
"auxiliary tool" and look elsewhere in the chain for the d = 1 line.
