# Direction C (Stage 1) — Pre-Registered Falsification Criteria

*Written before running any Stage-1 experiment script (per `README.md` rule 3 and `DIRECTIONS.md` §C).*

## 1. Family Definition and Exact Count

For integers $k \ge 1$ and $S \ge k$, define the **mechanical (balanced / Sturmian) parity vector family** $\mathcal{M}(k, S)$ to be the set of all cumulative-sum vectors
$$A^{(t)} = \bigl(A^{(t)}_0, A^{(t)}_1, \dots, A^{(t)}_{k-1}\bigr), \qquad A^{(t)}_i = \left\lfloor \frac{i \cdot S + t}{k} \right\rfloor \quad (0 \le i \le k - 1),$$
as $t$ ranges over $\{0, 1, \dots, k - 1\}$.

- Note that $A^{(0)}_i = \lfloor i \cdot S / k \rfloor$ and $A^{(k-1)}_i = \lceil i \cdot S / k \rceil$, so $\mathcal{M}(k, S)$ includes both canonical mechanical vectors listed in `DIRECTIONS.md` together with all their cyclic shifts.
- Every $A^{(t)} \in \mathcal{M}(k, S)$ satisfies $0 = A^{(t)}_0 < A^{(t)}_1 < \dots < A^{(t)}_{k-1} \le S - 1$ (since $S \ge k$) and has exponents $e_j = A^{(t)}_j - A^{(t)}_{j-1} \in \{\lfloor S/k \rfloor, \lceil S/k \rceil\}$ (with $A^{(t)}_k := S$).
- **Exact cardinality per $(k, S)$:** Let $g = \gcd(k, S)$, $k' = k / g$, $S' = S / g$. Then $|\mathcal{M}(k, S)| = k' = k / \gcd(k, S)$ distinct vectors, forming a single cyclic equivalence class of minimal period $k'$.
- **Why not covered by $m$-cycle bounds:** For $d = 1$, $n_0 > 0$, and nontrivial $S_{\min}(k) \le S < 2k$, every exponent lies in $\{1, 2\}$ and the number of blocks is $m = \#\{j : e_j \ge 2\} = S - k \ge S_{\min}(k) - k > 0.58496\,k - 1$. Thus for all $k \ge 156$, $m \ge 92$, outside Hercher's (2023) $m \le 91$ bound.

## 2. Candidate Lemma Under Test

For $A \in \mathcal{M}(k, S)$ with $g = \gcd(k, S)$, $k' = k/g$, $S' = S/g$:

1. **(Reduction & coprimality — auxiliary, all $d$, any sign of $n_0$):**
   $\Sigma(A) / D(k, S) = \Sigma(A') / D(k', S')$ for the reduced vector $A' \in \mathcal{M}(k', S')$, and
   $$\gcd\bigl(\Sigma(A'),\, |D(k', S')|\bigr) = 1,$$
   hence $\gcd(\Sigma(A), |D(k, S)|) = |D(k, S) / D(k', S')|$.
   Consequently, if $(A, S)$ generates a cycle of $T_d$, then $D(k', S') \mid d$; and $(A, S)$ generates a primitive positive cycle of $T_d$ (with minimal period $k = k'$) if and only if $\gcd(k, S) = 1$ and $2^S - 3^k = d$.
2. **(Target case $d = 1, n_0 > 0$):**
   The only positive cycles of $T_1$ in $\mathcal{M}(k, S)$ have $(k', S') = (1, 2)$, i.e., $S = 2k$, $n_0 = 1$ (the trivial cycle and its $k$-fold repetitions).

## 3. Pre-Registered Falsification Criteria

All arithmetic in tests will be exact (`int` / `Fraction`; `Decimal` with $\ge 60$ digits for $\log_2 3$).

- **F1 (Control-set richness & exact match):**
  Inspect all 115 control cycles in `controls/cycles.json` (plus `trivial_repeats`).
  - *Falsified if:* $\mathcal{M}(k, S)$ contains zero $d \ne 1$ control cycles and no structural explanation is visible; OR if ANY control cycle belonging to $\mathcal{M}(k, S)$ fails $2^S - 3^k = d$ (with $\gcd(k, S) = 1$); OR if ANY coprime pair $(k, S)$ with $|2^S - 3^k| \le 100$ and $S \ge k \ge 1$ fails to match a primitive mechanical cycle in `controls/cycles.json`; OR if `lib.collatz.run_against_controls` flags any violation of Lemma C1.

- **F2 (Exact coprimality and reduction identity across $(k, S)$):**
  Verify $\gcd(\Sigma(A^{(0)}), |D(k, S)|) = |D(k, S) / D(k', S')|$ (and $= 1$ whenever $\gcd(k, S) = 1$) on:
  1. Exhaustive $(k, S)$ with $1 \le k \le 300$ and all $S \in S_{\text{range}}(k, d)$ for $d \in \{1, -1, 5, 7\}$.
  2. All $1 \le k \le 2000$ at critical $S$-values near $S_{\min}(k)$ ($S \in [S_{\min}(k) - 3,\, S_{\min}(k) + 3] \cap S_{\text{range}}(k, d)$, plus endpoints $S = k$ for $d = -1$, $S = 2k$ for $d = 1$, $S = 3k$ for $d = 5$).
  3. Adversarial convergent pairs $(k, S)$ of $\log_2 3$ up to $k = 79335$ (`log2_3_convergents`), plus the top 50 `tight_pairs(2000)`.
  - *Falsified if:* Even ONE pair $(k, S)$ has $\gcd(\Sigma(A^{(0)}), |D(k, S)|) \ne |D(k, S) / D(k', S')|$.

- **F3 (Distance of $d \cdot \Sigma / D$ to nearest odd integer for $d \in \{1, -1, 5, 7\}$):**
  Compute the exact distance $\mathrm{dist}_{\text{odd}}(d \cdot \Sigma(A^{(0)}) / D(k, S)) = \min_{m \text{ odd}} |d \cdot \Sigma / D - m|$ over all tested $(k, S)$ for $d \in \{1, -1, 5, 7\}$.
  - *Falsified if:*
    - For $d = 1$: ANY pair with $(k', S') \ne (1, 2)$ has $\mathrm{dist}_{\text{odd}} = 0$.
    - For $d = -1$: ANY pair with $(k', S') \notin \{(1, 1), (2, 3)\}$ has $\mathrm{dist}_{\text{odd}} = 0$.
    - For $d = 5$: ANY pair with $(k', S') \notin \{(1, 2), (1, 3), (3, 5)\}$ has $\mathrm{dist}_{\text{odd}} = 0$ (where $(1, 2)$ is the non-primitive scaled cycle $n_0 = 5$, and $(1, 3), (3, 5)$ are the primitive controls $n_0 = 1, 23$).
    - For $d = 7$: ANY pair with $(k', S') \ne (1, 2)$ has $\mathrm{dist}_{\text{odd}} = 0$ (where $(1, 2)$ is the non-primitive scaled cycle $n_0 = 7$).

- **F4 (Three test families from `README.md` rule 3 — non-vacuity check):**
  1. Exhaustive `all_A_vectors` for $1 \le k \le 12$, all $S \in S_{\text{range}}(k, 1)$: verify the exact count $|\mathcal{M}(k, S)| = k / \gcd(k, S)$ and confirm that $\gcd(\Sigma(A), |D(k, S)|) > 1$ DOES occur for non-mechanical vectors in `all_A_vectors` (proving coprimality is specific to $\mathcal{M}(k, S)$ and not a vacuous property of all vectors).
  2. Random vectors `random_A` for $k \in \{20, 50, 100, 500, 1000\}$ at $S = S_{\min}(k)$: compare coprimality rate against $\mathcal{M}(k, S)$.
  3. Adversarial `log2_3_convergents` and `tight_pairs(2000)`: record exact $\gcd(\Sigma, D)$ and distance to nearest odd integer.
  - *Falsified if:* The count $|\mathcal{M}(k, S)|$ disagrees with $k / \gcd(k, S)$ for any $(k, S)$ with $k \le 12$, OR any mechanical vector fails F2/F3.
