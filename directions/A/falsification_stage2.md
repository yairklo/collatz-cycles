# Direction A, Stage 2: pre-registered criteria (written BEFORE any Stage-2 search code exists)

Target: the single surviving (K, L) for m = 92 at X0 = 2^71 (RESULTS.md, A4):
K = q43 = 205 632 218 873 398 596 256, L = p43 - q43 = 120 287 136 981 023 372 109, m = 92.
lambda := (K+L) log 2 - K log 3 = log 2 * (p43 - q43 delta) (about 8.9e-23).

## 0. Order of work (fixed)

1. SdW10 toolbox first: what do Cor 5 (x_min < m/Lambda), Lemmas 6/7 (chaining) and the lattice
   method (section 7) give for this single (K, L)? Record the outcome as is. If they settle the
   candidate, stop there; that is the result.
2. Only then the new attempt: exact block identity + finite search (method M below).

## 1. Method M (stated before coding, so the criteria refer to something definite)

For a d = 1 cycle with local minima n_1..n_m (n_1 = global minimum), runs k_i, l_i:
- (Id) exact block product identity, from the chain equation
  a_i 3^{k_i} = 2^{l_i} n_{i+1} + 1 with n_i + 1 = a_i 2^{k_i}:
      sum_i log( (n_i + 1) / (n_i + 2^{-l_{i-1}}) ) = lambda.
- (B) budget: k_i <= x_i := log2(n_i + 1) and x_{i+1} <= delta x_i - 1 + eta_i (eta tiny, bounded).
  Together with sum k_i = K this gives a lower envelope x_j >= e_j for positions j >= 2 after the
  global minimum.
- (Pin) From (Id) and the envelope, n_1 lies in a narrow interval. Given the shape (k_1, l_1) of
  the first block, n_2 is an exact affine function of n_1, and the remaining terms of (Id) are
  bounded by the envelope. So n_1 lies in an explicit window, intersected with a residue class
  mod 2^{k_1 + l_1 + 1}.
- (Ver) Every integer candidate n_1 is followed exactly (big integers) for as many blocks as
  needed. It is discarded only when an exact or interval-rigorous check fails: the shape,
  (Id) with the remaining terms bounded, the envelope, or "the trajectory goes below n_1".

## 2. Outcomes, fixed now

- **SUCCESS (pair excluded):** method M finishes with zero surviving n_1, every discarding test is
  exact or interval-rigorous with outward rounding, AND all calibrations (section 3) and filter
  tests (section 4) pass. Claim then: no cycle of 3n+1 on positive integers with m = 92 and this
  (K, L). With A4 this gives no 92-cycle at X0 = 2^71.
- **CANDIDATE SURVIVES:** some integer n_1 passes every check to the deepest block we can follow.
  Report it, the depth reached and why we cannot go deeper. Make no claim.
- **INCONCLUSIVE:** any of the following:
  - a calibration fails;
  - the number of window candidates exceeds 10^9;
  - some window cannot be made rigorous;
  - a filter test shows a step that is d-independent where we claimed a d = 1 line.

  Report what failed. Make no claim.
- An unexpectedly strong side result (e.g. the method excludes every (K, L) for every m) is to be
  treated as a bug until a planted solution (C3) is found by the same code.

## 3. Calibration (must pass BEFORE the m = 92 run is believed)

- **C1 (published exclusion):** the same code at m = 91 with H23's X0 = 704 * 2^60, on the
  corresponding candidate (K, L) = (q43, p43 - q43), i.e. the only pair left before H23's final
  step, must exclude it, as H23 does. If it cannot, the pipeline is not trustworthy at m = 92:
  stop and report.
- **C1':** for the d = 1 trivial cycle (K, L, m) = (1, 1, 1) and its repetitions (r, r, r),
  r <= 6, the same code must return n_1 = 1 (it must not exclude real solutions).
- **C2 (controls, d-generic version of M):** run the d-generic code on every control cycle with
  d > 0 and m >= 1, using its own (K, L, m) and enumerating only the first block's shape.
  It must return the cycle's true minimum among its survivors, for every such control. One miss
  makes the run INCONCLUSIVE.
- **C3 (planted solution at full scale):**
  - take random integers n ~ 1/lambda (not a cycle);
  - for each, compute its true trajectory and build a fake target lambda' from its own first
    blocks plus a fake remainder consistent with the envelope;
  - run the m = 92 code with lambda' (same K, L budget).

  It must find the planted n. A miss makes the run INCONCLUSIVE.

## 4. 3n+d filter (must pass)

- **d = 1 line:** step (Id) uses a_i 3^{k_i} - 1 = 2^{l_i} n_{i+1}, i.e. factors (n+1)/(n+2^{-l}).
  For general d the factors are (n+d)/(n+d 2^{-l}). Test: the d = 1 form must FAIL on some d != 1
  control and the general-d form must HOLD on all controls. The budget k_i <= log2(n_i + 1) is
  Lemma 8 with d = 1 (general: n = -d mod 2^k); already shown to fail on 91 controls in Stage 1.
- **n_0 > 0 line:** every term of (Id) is positive and lambda > 0; x_i = log2(n_i + 1) needs
  n_i > 0. Test: the positivity statement must FAIL on the d < 0 controls (negative 3n+1 cycles).
- **Direction C interplay** (Lemma C1, read before starting): C1 forces D(k', S') | d for
  mechanical vectors. Here gcd(K, K+L) = gcd(q43, p43) = 1 and a 92-block vector with this K is
  not mechanical (mechanical vectors with S/k ~ 1.585 have L ~ 1.2e20 blocks). So C1 does not
  apply; record that a (K, L)-specific argument here does NOT use D | d rigidity.

## 5. Prior expectation (recorded honestly before running)

From a back-of-envelope estimate: n_1 is pinned near 1/lambda ~ 2^73.25, and on the order of
10^5–10^6 window candidates exist, each expected to fail (Ver) within 2–3 blocks. Heuristic
expectation: SUCCESS. A SUCCESS that is not reproduced by C1–C3 counts as a bug.
