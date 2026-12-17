# Direction B (Stage 1) — Pre-Registered Falsification Criteria

Written **before** running any computational experiments, per `README.md` Rule 3 and `DIRECTIONS.md` Section B.

## Notation

- $D(k, S) = 2^S - 3^k$ (nonzero for all $k \ge 1$).
- A valid cumulative-sum vector $A = (A_0, A_1, \dots, A_{k-1})$ satisfies $0 = A_0 < A_1 < \dots < A_{k-1} \le S - 1$. There are $N(k, S) = \binom{S-1}{k-1}$ such vectors.
- $\Sigma(A) = \sum_{i=0}^{k-1} 3^{k-1-i} 2^{A_i}$.
- A cycle of $T_d$ on positive odd integers satisfies $n_0 \cdot D(k, S) = d \cdot \Sigma(A)$, hence $D(k, S) \mid d \cdot \Sigma(A)$. For $d = 1$ this reduces to $D(k, S) \mid \Sigma(A)$, which in particular requires $\Sigma(A) \equiv 0 \pmod p$ for every prime $p \mid D(k, S)$.

## Primary Hypothesis & Falsification Criterion (Single-Prime Obstructions)

- **Hypothesis H1 (Single-prime obstruction to $D \mid \Sigma$ for $d = 1$):** There exist $(k, S)$ with $k \ge 6$, $S \in \text{S\_range}(k, 1)$ (i.e., $S_{\min}(k) \le S \le 2k$), and a prime $p \mid D(k, S)$ such that $\Sigma(A) \not\equiv 0 \pmod p$ for **all** valid $A$ vectors.
- **Falsification Criterion F1 (binding, from `DIRECTIONS.md` Section B):**
  - If, for **every** $(k, S)$ with $6 \le k \le 14$ and $S \in \text{S\_range}(k, 1)$, **every** prime $p \mid D(k, S)$ is hit ($\exists A$ valid with $\Sigma(A) \equiv 0 \pmod p$), then **single-prime obstructions are DEAD** — report that verdict and stop.
  - If any unhit triple $(k, S, p)$ IS found for $k \ge 6$, apply two immediate filters before claiming a structural obstruction:
    1. **Cardinality / pigeonhole filter (F1a):** Compare $p$ with $N(k, S) = \binom{S-1}{k-1}$. Under uniform residue equidistribution, a prime $p \gtrsim N(k, S)$ misses $0$ with probability $\approx (1 - 1/p)^{N(k,S)} \approx e^{-N(k,S)/p} > 0$ purely by counting. Record separately whether any unhit triple has $p \le N(k, S)$ (and specifically $N(k, S) / p \ge 10$, where uniform chance of missing $0$ is $< e^{-10} \approx 4.5 \times 10^{-5}$).
    2. **Control-set filter (F1b):** Compare against `controls/cycles.json` and the $d = 5$, $d = -1$ scans. Any unhit triple $(k, S, p)$ MUST NOT contradict any control cycle with the same $(k, S)$ and $p \nmid d$. (If $p \mid d$, e.g. $d = 5, p = 5$, then $D \mid d\Sigma$ can hold even when $\Sigma \equiv 0 \pmod p$ is never hit, provided $p^{v_p(D) - v_p(d)} \mid \Sigma$.)

## Secondary Hypotheses & Test Families (`README.md` Rule 3)

All arithmetic will be exact integer arithmetic (`int`, `Fraction`).

1. **Family (i) — Exhaustive ($1 \le k \le 14$):**
   - Exact determination of whether $0 \in \{\Sigma(A) \bmod p : A \text{ valid}\}$ for every prime $p \mid |D(k, S)|$, for:
     - $d = 1$: $S \in \text{S\_range}(k, 1)$,
     - $d = -1$: $S \in \text{S\_range}(k, -1)$,
     - $d = 5$: $S \in \text{S\_range}(k, 5)$.
   - Every `HIT` is certified by an explicit valid witness $A$ verified via exact `cycle_sum(A) % p == 0`.
   - Every `UNHIT` is certified by an exact exhaustive algorithm (bitmask DP or Meet-in-the-Middle) that has first passed a 100% agreement self-test against `all_A_vectors` for all $k \le 8$.
   - **Falsification Criterion F2 (Control consistency):** For every control cycle in `controls/cycles.json` with $d \in \{1, -1, 5\}$ and $k \le 14$, and every prime $p \mid |D(k, S)|$ with $p \nmid d$, our scan MUST report `HIT` (if it reports `UNHIT`, our code has a bug — stop and fix).

2. **Family (ii) — Random vectors for large $k$ (`random_A`):**
   - Test $k \in \{20, 30, 50, 100\}$ at $S = S_{\min}(k)$ and mid-range $S = \lfloor (S_{\min}(k) + 2k)/2 \rfloor$, factoring $D(k, S)$ (exact prime factors up to $10^6$ and complete factorization where feasible).
   - **Falsification Criterion F3:** For every prime $p \mid D(k, S)$ with $p \le 10^4$, test whether `random_A` hits $\Sigma(A) \equiv 0 \pmod p$ (and run exact bitmask DP if any $p \le 10^4$ is missed by sampling). If every such prime is hit, small-prime single-modulus obstructions do not reappear at large $k$.

3. **Family (iii) — Adversarial (`log2_3_convergents` and `tight_pairs`):**
   - Test `tight_pairs(k_max=60, top=25)` (where $2^S - 3^k > 0$ is anomalously small) and `log2_3_convergents(10)` (both $d = 1$ and $d = -1$ sides).
   - **Falsification Criterion F4:** Check whether all prime factors $p \mid |D(k, S)|$ (up to $10^6$, and all prime factors when completely factored) are hit at adversarial pairs with $k \ge 6$. Because $D$ is abnormally small at convergent pairs while $N(k, S) = \binom{S-1}{k-1}$ grows exponentially in $k$, any pigeonhole-only unhit phenomenon should disappear at adversarial pairs.

## Expected Verdict Structure

After running all tests and inspecting the saved CSV files, we will:
- Report the exact list of all unhit $(k, S, p)$ triples for $d = 1, -1, 5$ ($k \le 14$).
- Distinguish cardinality/pigeonhole misses ($p \gtrsim N(k, S)$) from genuine structural modular obstructions ($p \ll N(k, S)$), if any exist.
- State at most one precise lemma supported by the data, verified against `controls/cycles.json` via `lib.collatz.run_against_controls`, with explicit `d = 1` and `n_0 > 0` proof lines (or labeled `auxiliary tool` if neither is used).
