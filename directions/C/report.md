# Direction C — Stage 1 Report: Mechanical (Balanced / Sturmian) Parity Vectors

**Branch:** `agent/c-gemini`
**Scope:** Stage 1 of Direction C (`DIRECTIONS.md` §C), following all rules in `README.md`.

---

## 1. What Was Attempted (with Claim Tags)

We investigated the first restricted family proposed in `DIRECTIONS.md` §C: **mechanical (balanced / Sturmian) parity vectors** $\mathcal{M}(k, S)$, which generalize $A_i = \lfloor i \cdot S / k \rfloor$ and $A_i = \lceil i \cdot S / k \rceil$ to all their cyclic rotations.

### Family definition and exact count
For integers $k \ge 1$ and $S \ge k$, define
$$\mathcal{M}(k, S) = \Bigl\{ A^{(t)} = \bigl(A^{(t)}_0, \dots, A^{(t)}_{k-1}\bigr) : 0 \le t \le k - 1 \Bigr\}, \qquad A^{(t)}_i = \left\lfloor \frac{i \cdot S + t}{k} \right\rfloor.$$

- `[PROVED]` **Validity:** For every $S \ge k$ and $0 \le t < k$, $A^{(t)}_0 = \lfloor t/k \rfloor = 0$, $A^{(t)}_i - A^{(t)}_{i-1} \ge \lfloor S/k \rfloor \ge 1$ for $1 \le i \le k - 1$, and $A^{(t)}_{k-1} = \lfloor S - (S - t)/k \rfloor \le S - 1$ (since $S - t \ge 1$). Thus every $A^{(t)} \in \mathcal{M}(k, S)$ is a valid parity vector with exponents $e_j = A^{(t)}_j - A^{(t)}_{j-1} \in \{\lfloor S/k \rfloor, \lceil S/k \rceil\}$ (taking $A^{(t)}_k := S$).
- `[PROVED]` **Inclusion of both canonical forms:** $t = 0$ gives $A^{(0)}_i = \lfloor i \cdot S / k \rfloor$, and $t = k - 1$ gives $A^{(k-1)}_i = \lfloor (i \cdot S + k - 1) / k \rfloor = \lceil i \cdot S / k \rceil$.
- `[PROVED]` **Exact count per $(k, S)$:** Writing $g = \gcd(k, S)$, $k' = k / g$, $S' = S / g$, we have
  $$|\mathcal{M}(k, S)| = k' = \frac{k}{\gcd(k, S)}$$
  distinct vectors, forming a single cyclic equivalence class of minimal period $k'$. (Proof: for $t = g t' + u$ with $0 \le t' < k'$ and $0 \le u < g$, Euclidean division $i S' + t' = q k' + r$ with $0 \le r < k'$ gives $0 \le r g + u \le g k' - 1 < g k'$, so $\lfloor (i S + t)/k \rfloor = \lfloor (i S' + t')/k' \rfloor$; distinctness of $t' = 0, \dots, k' - 1$ follows from strict monotonicity in $t'$ shown in Step 4 below.)
- `[PROVED]` **Not covered by $m$-cycle results:** For $d = 1$, $n_0 > 0$, and nontrivial $S_{\min}(k) \le S < 2k$, every exponent lies in $\{1, 2\}$, so the block count (Simons–de Weger / Hercher) is $m = \#\{j : e_j \ge 2\} = S - k \ge S_{\min}(k) - k > 0.58496\,k - 1$. For all $k \ge 156$ we have $m \ge 92$, outside Hercher's (2023) $m \le 91$ bound (`LITERATURE.md` §2.2).

### Summary of results
- `[PROVED]` **Lemma C1 (main result):** For every $A \in \mathcal{M}(k, S)$ with $g = \gcd(k, S)$, $k' = k/g$, $S' = S/g$, the reduced numerator and denominator satisfy $\gcd(\Sigma(A'), |D(k', S')|) = 1$. Consequently, every cycle of $T_d$ in $\mathcal{M}(k, S)$ requires $D(k', S') \mid d$, and primitive positive cycles of $T_d$ in $\mathcal{M}(k, S)$ are in exact bijection with coprime solutions to $2^S - 3^k = d$. Specializing to $d = 1$ and $n_0 > 0$ forces $2^{S'} - 3^{k'} = 1$, whose unique solution is $(k', S') = (1, 2)$ — **ruling out all nontrivial positive mechanical (balanced/Sturmian) cycles of $3n + 1$**.
- `[VERIFIED NUMERICALLY up to k = 300 exhaustive, k = 2000 critical, k = 79335 convergents]` All four pre-registered falsification tests (F1–F4) pass with zero failures:
  - 13 of the 115 primitive control cycles in `controls/cycles.json` (12 with $d \ne 1$) belong to $\mathcal{M}(k, S)$, in exact 1-to-1 bijection with all coprime solutions to $|2^S - 3^k| \le 100$ ($S \ge k \ge 1$).
  - $\gcd(\Sigma(A^{(0)}), |D(k, S)|) = |D(k, S) / D(k', S')|$ holds across all 104,985 exhaustive $(k, S)$ pairs for $k \le 300$ ($d \in \{1, -1, 5, 7\}$), all 19,977 critical-window pairs for $k \le 2000$, and all 62 adversarial pairs including convergents of $\log_2 3$ up to $(k, S) = (79335, 125743)$.
  - Exhaustive check of all 3,591,626 non-mechanical vectors for $k \le 12$ ($d = 1$) finds 76,846 instances with $\gcd(\Sigma, D) > 1$ at coprime $(k, S)$, and random sampling (`random_A`) for $k \in \{20, 50, 100, 500, 1000\}$ likewise produces frequent $\gcd(\Sigma, D) > 1$ (up to 14% at $k = 500$), confirming the coprimality property is specific to $\mathcal{M}(k, S)$ and not vacuous.

*Literature honesty note:* Only references verified in `LITERATURE.md` (Hercher 2023, Simons–de Weger 2005, Lagarias 1990, Belaga–Mignotte 1998) are cited here. Whether this exact coprimality proof for mechanical/balanced Collatz parity vectors has appeared in external literature outside `LITERATURE.md` has not been checked. Lean 4 is not installed in this environment, so per `README.md` rule 4 we give a complete written proof below.

---

## 2. Main Lemma and Proof (with Explicit `d = 1` and `n_0 > 0` Lines)

### Lemma C1 `[PROVED]` (Characterization of Mechanical Cycles of $T_d$ and Nonexistence for $3n + 1$)

Let $k \ge 1$ and $S \ge k$ be integers, $g = \gcd(k, S)$, $k' = k / g$, $S' = S / g$, and let $A = A^{(t)} \in \mathcal{M}(k, S)$ with reduced vector $A' = A^{(\lfloor t/g \rfloor)} \in \mathcal{M}(k', S')$.

1. **(Auxiliary — holds for all odd $d$ with $3 \nmid d$ and any sign of $n_0$):**
   $$\frac{\Sigma(A)}{D(k, S)} = \frac{\Sigma(A')}{D(k', S')}, \qquad \gcd\bigl(\Sigma(A'),\, |D(k', S')|\bigr) = 1,$$
   and hence $\gcd(\Sigma(A), |D(k, S)|) = |D(k, S) / D(k', S')|$.
   Consequently:
   - If $(A, S)$ generates any cycle of $T_d$ on odd integers (positive or negative, primitive or not), then $D(k', S') \mid d$.
   - $(A, S)$ generates a **primitive positive** cycle of $T_d$ (minimal period $k$, $n_0 > 0$, $\gcd(n_0, d) = 1$) **if and only if** $\gcd(k, S) = 1$ and $2^S - 3^k = d$ (in which case the cycle elements are $n^{(u)} = \Sigma(A^{(u)})$ for $0 \le u < k$, strictly increasing in $u$, with minimum $n_0 = \Sigma(A^{(0)})$).

2. **(Target case $d = 1$, $n_0 > 0$):**
   If $d = 1$ and $(A, S)$ with $A \in \mathcal{M}(k, S)$ generates a **positive** cycle of $T_1$, then $(k', S') = (1, 2)$, $S = 2k$, $A = (0, 2, 4, \dots, 2k - 2)$, and $n_0 = 1$ (the trivial cycle or its $k$-fold repetition). In particular, $3n + 1$ has **no nontrivial positive mechanical (balanced/Sturmian) cycles**.

#### Explicit 3n+d Filter Lines
- **The `d = 1` line:** Step 6(a) below — substituting $d = 1$ into $D(k', S') \mid d$ forces $2^{S'} - 3^{k'} \in \{+1, -1\}$.
  *(Without $d = 1$, every coprime solution to $2^{S'} - 3^{k'} = d$ yields a genuine primitive positive mechanical cycle of $T_d$: e.g., $d = 5$ allows $(1, 3)$ and $(3, 5)$ giving $n_0 = 1, 23$; $d = 13$ allows $(1, 4)$ and $(5, 8)$ giving $n_0 = 1, 319$; all 12 control cycles with $d \ne 1$ in $\mathcal{M}(k, S)$ arise this way.)*
- **The `n_0 > 0` line:** Step 6(b) below — since $\Sigma(A') > 0$ and $d = 1 > 0$, the requirement $n_0 = \Sigma(A') / (2^{S'} - 3^{k'}) > 0$ forces $2^{S'} - 3^{k'} > 0$, excluding $2^{S'} - 3^{k'} = -1$.
  *(Without $n_0 > 0$, $2^{S'} - 3^{k'} = -1$ is permitted — equivalently $d = -1, n_0 > 0$ — and its two solutions $(k', S') \in \{(1, 1), (2, 3)\}$ produce the two negative mechanical cycles of $3n + 1$: $n_0 = -1$ and $n_0 = -5$.)*

#### Proof

**Step 1 (Periodicity reduction — auxiliary).**
Write $i = q k' + r$ with $0 \le q < g$ and $0 \le r < k'$, and let $t' = \lfloor t / g \rfloor$. As shown in §1,
$$A_{q k' + r} = \left\lfloor \frac{(q k' + r) S' + t'}{k'} \right\rfloor = q S' + A'_r.$$
Splitting the cycle sum by $q$ and $r$,
$$\Sigma(A) = \sum_{q=0}^{g-1} \sum_{r=0}^{k'-1} 3^{k'(g - 1 - q) + (k' - 1 - r)} 2^{q S' + A'_r} = \Sigma(A') \sum_{q=0}^{g-1} (3^{k'})^{g-1-q} (2^{S'})^q = \Sigma(A') \cdot \frac{2^{g S'} - 3^{g k'}}{2^{S'} - 3^{k'}} = \Sigma(A') \cdot \frac{D(k, S)}{D(k', S')}.$$
Note $D(k', S') = 2^{S'} - 3^{k'} \ne 0$ since $S', k' \ge 1$ and $2^{S'}$ is even while $3^{k'}$ is odd. Thus $\Sigma(A) / D(k, S) = \Sigma(A') / D(k', S')$.

**Step 2 (Cyclic shift identity — auxiliary, holds for every parity vector).**
For any valid parity vector $B = (B_0, \dots, B_{k'-1})$ of length $k'$ and sum $S'$, with exponents $e_1, \dots, e_{k'}$ and 1-step cyclic shift $B^{[1]}$ (cumulative sums of $(e_2, \dots, e_{k'}, e_1)$):
$$2^{e_1} \cdot \Sigma(B^{[1]}) = 3 \cdot \Sigma(B) + D(k', S').$$
*Verification:* If $k' = 1$, $e_1 = S'$ and $\Sigma(B) = \Sigma(B^{[1]}) = 1$, giving $2^{S'} = 3 + (2^{S'} - 3)$. If $k' \ge 2$, then $e_1 = B_1$, $B^{[1]}_i = B_{i+1} - B_1$ for $0 \le i \le k' - 2$, and $B^{[1]}_{k'-1} = S' - B_1$, so
$$2^{B_1} \Sigma(B^{[1]}) = \sum_{i=0}^{k'-2} 3^{k'-1-i} 2^{B_{i+1}} + 2^{S'} = 3 \sum_{j=1}^{k'-1} 3^{k'-1-j} 2^{B_j} + 2^{S'} = 3\bigl(\Sigma(B) - 3^{k'-1}\bigr) + 2^{S'} = 3\Sigma(B) + D(k', S').$$

**Step 3 (Cyclic rotations of $\mathcal{M}(k', S')$ — auxiliary).**
Since $\gcd(k', S') = 1$, consider $A' = A^{(t')} \in \mathcal{M}(k', S')$. Its exponent sequence $e_j = \lfloor (j S' + t')/k' \rfloor - \lfloor ((j-1) S' + t')/k' \rfloor$ is periodic in $j$ with period $k'$. Therefore, for any $0 \le r < k'$, the $r$-th cyclic shift $A'^{[r]}$ has $i$-th cumulative sum
$$A'^{[r]}_i = \sum_{j=1}^{i} e_{r+j} = \left\lfloor \frac{(r + i) S' + t'}{k'} \right\rfloor - \left\lfloor \frac{r S' + t'}{k'} \right\rfloor = \left\lfloor \frac{i S' + u_r}{k'} \right\rfloor = A^{(u_r)}_i,$$
where $u_r = (r S' + t') \bmod k' \in \{0, \dots, k' - 1\}$. Because $\gcd(k', S') = 1$, the map $r \mapsto u_r$ is a bijection on $\{0, 1, \dots, k' - 1\}$.

**Step 4 (Coprimality $\gcd(\Sigma(A'), |D(k', S')|) = 1$ — auxiliary).**
If $k' = 1$, then $A' = (0)$ and $\Sigma(A') = 1$, so $\gcd(1, |D(1, S')|) = 1$.

Now assume $k' \ge 2$, and suppose for contradiction that a prime $p$ divides $\gcd(\Sigma(A'), |D(k', S')|)$.
1. Since $p \mid 2^{S'} - 3^{k'}$ with $S', k' \ge 1$, we have $p \ne 2$ (as $2^{S'} - 3^{k'}$ is odd) and $p \ne 3$ (as $2^{S'} - 3^{k'} \equiv 2^{S'} \not\equiv 0 \pmod 3$).
2. By Step 2, $2^{e_1} \Sigma(A'^{[1]}) = 3 \Sigma(A') + D(k', S') \equiv 0 \pmod p$. Since $p \ne 2$, $p \mid \Sigma(A'^{[1]})$. By induction on $r$, $p \mid \Sigma(A'^{[r]})$ for all $0 \le r < k'$.
3. By Step 3, $p \mid \Sigma(A^{(u)})$ for every $u \in \{0, \dots, k' - 1\}$; in particular, $p \mid \Sigma(A^{(0)})$ and $p \mid \Sigma(A^{(1)})$.
4. Compare $A^{(1)}_i = \lfloor (i S' + 1)/k' \rfloor$ and $A^{(0)}_i = \lfloor i S' / k' \rfloor$ for $0 \le i \le k' - 1$. They are equal unless $i S' \equiv -1 \pmod{k'}$, in which case $A^{(1)}_i = A^{(0)}_i + 1$. Because $\gcd(k', S') = 1$, there is a **unique** index $i_* \in \{0, \dots, k' - 1\}$ satisfying $i_* S' \equiv -1 \pmod{k'}$; moreover $i_* \ge 1$ because $k' \ge 2$ implies $0 \cdot S' = 0 \not\equiv -1 \pmod{k'}$. (The same argument for any $t' \to t' + 1$ shows $A^{(t'+1)} > A^{(t')}$ strictly at a unique index, proving distinctness of all $k'$ vectors and strict monotonicity $\Sigma(A^{(0)}) < \dots < \Sigma(A^{(k'-1)})$.)
5. Subtracting gives
   $$\Sigma(A^{(1)}) - \Sigma(A^{(0)}) = 3^{k' - 1 - i_*} \bigl(2^{A^{(0)}_{i_*} + 1} - 2^{A^{(0)}_{i_*}}\bigr) = 3^{k' - 1 - i_*} \cdot 2^{A^{(0)}_{i_*}}.$$
6. Since $p$ divides both $\Sigma(A^{(1)})$ and $\Sigma(A^{(0)})$, $p$ divides $3^{k' - 1 - i_*} \cdot 2^{A^{(0)}_{i_*}}$, forcing $p \in \{2, 3\}$, contradicting (1).

Hence $\gcd(\Sigma(A'), |D(k', S')|) = 1$. Together with Step 1, $\gcd(\Sigma(A), |D(k, S)|) = |D(k, S) / D(k', S')|$.

**Step 5 (Characterization for general $d$ — auxiliary).**
Suppose $(A, S)$ generates a cycle of $T_d$ on odd integers. By the cycle equation and Step 1, $n_0 = d \cdot \Sigma(A') / D(k', S') \in \mathbb{Z}$. Since $\gcd(\Sigma(A'), |D(k', S')|) = 1$ (Step 4), we must have $D(k', S') \mid d$.

For the primitive positive characterization:
- ($\Rightarrow$) If $(A, S)$ generates a primitive positive cycle of minimal period $k$, then $g = \gcd(k, S) = 1$ (otherwise $A$ is a $g$-fold repetition of $A'$ and $n_0$ repeats after $k' < k$ steps), so $k' = k, S' = S$. Write $d = c \cdot D(k, S)$ with $c \in \mathbb{Z}$; then $n_0 = c \cdot \Sigma(A)$. Since $n_0 > 0$ and $\Sigma(A) > 0$, we have $c > 0$. Since $c \mid n_0$ and $c \mid d$, primitivity $\gcd(n_0, d) = 1$ forces $c = 1$, i.e., $2^S - 3^k = D(k, S) = d$.
- ($\Leftarrow$) Conversely, suppose $\gcd(k, S) = 1$ and $2^S - 3^k = d$ (with $S \ge k \ge 1$). For every $u \in \{0, \dots, k - 1\}$, set $n^{(u)} = \Sigma(A^{(u)}) > 0$. Since $A^{(u)}_0 = 0$ and $A^{(u)}_i \ge 1$ for $i \ge 1$, every $n^{(u)} \equiv 3^{k-1} \equiv 1 \pmod 2$ is odd. By Step 2 with $D(k, S) = d$, each step satisfies $3 n_r + d = 2^{e_{r+1}} n_{r+1}$ with $n_{r+1}$ odd, so $v_2(3 n_r + d) = e_{r+1}$ and $T_d(n_r) = n_{r+1}$ exactly. By Step 4, $\gcd(n^{(u)}, |d|) = \gcd(\Sigma(A^{(u)}), |D(k, S)|) = 1$ (primitive). By strict monotonicity $n^{(0)} < n^{(1)} < \dots < n^{(k-1)}$ (Step 4), all $k$ elements are pairwise distinct (minimal period $k$), with minimum $n_0 = \Sigma(A^{(0)})$.

**Step 6 (Specialization to $d = 1$ and $n_0 > 0$).**
Suppose $d = 1$ and $(A, S)$ with $A \in \mathcal{M}(k, S)$ generates a positive cycle of $T_1$.
- **(a) [`d = 1` line]:** By Step 5 with $d = 1$, $D(k', S') \mid 1$, so $2^{S'} - 3^{k'} \in \{+1, -1\}$.
- **(b) [`n_0 > 0` line]:** Since $n_0 = \Sigma(A') / (2^{S'} - 3^{k'}) > 0$ and $\Sigma(A') > 0$, we must have $2^{S'} - 3^{k'} > 0$, eliminating $2^{S'} - 3^{k'} = -1$ and leaving $2^{S'} - 3^{k'} = 1$.
- **(c) Elementary closure:** If $S' \ge 3$, then $3^{k'} = 2^{S'} - 1 \equiv 7 \pmod 8$, impossible since $3^{k'} \bmod 8 \in \{1, 3\}$ for every $k' \ge 1$. Hence $S' \le 2$. With $S' \ge k' \ge 1$ and $2^{S'} - 3^{k'} = 1$, the unique solution is $(k', S') = (1, 2)$, which forces $S = 2k$, $A = (0, 2, 4, \dots, 2k - 2)$, and $n_0 = 1$. $\blacksquare$

*(Remark on $n_0 < 0$ for $3n + 1$, i.e., $d = -1, n_0 > 0$: solving $3^{k'} - 2^{S'} = 1$ gives $k' = 1 \Rightarrow S' = 1$ ($n_0 = -1$), while for $k' \ge 2$ we have $S' \ge 2 \Rightarrow 3^{k'} \equiv 1 \pmod 4 \Rightarrow k' = 2m$ even, so $2^{S'} = (3^m - 1)(3^m + 1)$; as $\gcd(3^m - 1, 3^m + 1) = 2$, $3^m - 1 = 2 \Rightarrow m = 1, (k', S') = (2, 3)$ ($n_0 = -5$). Thus even on negative integers, $3n + 1$ has no mechanical cycles beyond $-1$, $-5$, and their repetitions.)*

---

## 3. Falsification Tests

- **Pre-registered criteria (written before running):** `directions/C/falsification.md`
- **Verification script (exact `int` / `Fraction` arithmetic, standard library only):** `directions/C/experiment_mechanical.py`
- **Result files:**
  - `directions/C/results/summary.json`
  - `directions/C/results/controls_mechanical.csv`
  - `directions/C/results/multi_d_k300_summary.csv`
  - `directions/C/results/d1_k2000_critical.csv`
  - `directions/C/results/adversarial_convergents.csv`
  - `directions/C/results/exhaustive_k12.csv`

### Verdicts

| Test | Criterion (pre-registered) | Scope tested (exact arithmetic) | Verdict |
|---|---|---|---|
| **Core** | Binary splitting matches `cycle_sum`; step-difference identity $\Sigma(A^{(t+1)}) - \Sigma(A^{(t)}) = 3^{k-1-i_t} 2^{A^{(t)}_{i_t}}$ holds | 360 $(k, S)$ pairs ($k \le 40$) for binary splitting; 5,323 $(k, S, t)$ triples ($k \le 30$) for step identity | **PASS** (0 errors) |
| **F1** | $\mathcal{M}(k, S)$ contains $d \ne 1$ control cycles; exact bijection with coprime $|2^S - 3^k| \le 100$; 0 violations in `run_against_controls` | All 115 controls in `controls/cycles.json` + 6 `trivial_repeats`; all coprime $|2^S - 3^k| \le 100$ ($k \le 60$) | **PASS** (13/115 mechanical controls = 12 with $d \ne 1$ + trivial cycle; exact 13-for-13 bijection; 0 control violations) |
| **F2** | $\gcd(\Sigma(A^{(0)}), |D(k, S)|) = |D(k, S) / D(k', S')|$ everywhere ($= 1$ when $\gcd(k, S) = 1$) | 104,985 exhaustive pairs ($k \le 300$, $d \in \{1, -1, 5, 7\}$) + 19,977 critical-window pairs ($k \le 2000$) + 62 adversarial pairs up to $k = 79335$ | **PASS** (0 failures across 125,024 pairs) |
| **F3** | Zero distance to odd integers occurs ONLY at the predicted primitive roots for $d \in \{1, -1, 5, 7\}$ | Same 125,024 pairs across $d \in \{1, -1, 5, 7\}$ | **PASS** (0 unexpected zeros) |
| **F4** | Exact count $|\mathcal{M}(k, S)| = k/\gcd(k, S)$; coprimality is non-vacuous compared to `all_A_vectors` ($k \le 12$) and `random_A` ($k \le 1000$) | All 38 $(k, S)$ pairs ($k \le 12$, 3,591,626 non-mechanical vectors) + 1,000 random samples at $k \in \{20, 50, 100, 500, 1000\}$ | **PASS** (0 count mismatches; 76,846 non-mechanical vectors have $\gcd(\Sigma, D) > 1$ at coprime $(k, S)$) |

### Key Numerical Highlights

#### 1. Control cycles in $\mathcal{M}(k, S)$ (all 13 out of 115, exact bijection with $2^S - 3^k = d$)

| $d$ | $n_0$ | $k$ | $S$ | $m$ | $2^S - 3^k$ | Exponents |
|---:|---:|---:|---:|---:|---:|---|
| $1$ | $1$ | $1$ | $2$ | $1$ | $1 = d$ | `[2]` |
| $-1$ | $1$ | $1$ | $1$ | $0$ | $-1 = d$ | `[1]` |
| $-1$ | $5$ | $2$ | $3$ | $1$ | $-1 = d$ | `[1, 2]` |
| $5$ | $1$ | $1$ | $3$ | $1$ | $5 = d$ | `[3]` |
| $5$ | $23$ | $3$ | $5$ | $2$ | $5 = d$ | `[1, 2, 2]` |
| $-11$ | $19$ | $3$ | $4$ | $1$ | $-11 = d$ | `[1, 1, 2]` |
| $13$ | $1$ | $1$ | $4$ | $1$ | $13 = d$ | `[4]` |
| $13$ | $319$ | $5$ | $8$ | $3$ | $13 = d$ | `[1, 2, 1, 2, 2]` |
| $23$ | $7$ | $2$ | $5$ | $2$ | $23 = d$ | `[2, 3]` |
| $29$ | $1$ | $1$ | $5$ | $1$ | $29 = d$ | `[5]` |
| $47$ | $101$ | $4$ | $7$ | $3$ | $47 = d$ | `[1, 2, 2, 2]` |
| $-49$ | $65$ | $4$ | $5$ | $1$ | $-49 = d$ | `[1, 1, 1, 2]` |
| $61$ | $1$ | $1$ | $6$ | $1$ | $61 = d$ | `[6]` |

*Note on $d = 7$:* No primitive control cycle for $d = 7$ lies in $\mathcal{M}(k, S)$ (the $d = 7$ control cycle $n_0 = 5$ has exponents `[1, 3]`, non-mechanical). Our lemma explains why: $2^S - 3^k = 7$ has no coprime solution $(k, S)$ (its only small solution is $2^4 - 3^2 = 7$ with $\gcd(2, 4) = 2$, reducing to $(k', S') = (1, 2)$ and the non-primitive scaled cycle $n_0 = 7$).

#### 2. Distance of $d \cdot \Sigma(A^{(0)}) / D(k, S)$ to the nearest odd integer (`multi_d_k300_summary.csv` & `summary.json`)

| $d$ | Exhaustive $k \le 300$ pairs | Zero-distance primitive roots $(k', S')$ | Min nonzero dist ($k \le 300$, all $S$) | Min nonzero dist ($k \le 2000$, critical window near $S_{\min}(k)$) |
|---:|---:|---|---|---|
| $1$ | 18,889 | `[(1, 2)]` ($n_0 = 1$) | $4.40 \times 10^{-38}$ at $(300, 599)$ | $8.32 \times 10^{-5}$ at $(527, 839)$ |
| $-1$ | 26,561 | `[(1, 1), (2, 3)]` ($n_0 = 1, 5$) | $1.49 \times 10^{-53}$ at $(300, 301)$ | $5.39 \times 10^{-4}$ at $(103, 162)$ |
| $5$ | 64,039 | `[(1, 2), (1, 3), (3, 5)]` ($n_0 = 5^*, 1, 23$) | $4.32 \times 10^{-128}$ at $(300, 899)$ | $2.57 \times 10^{-4}$ at $(765, 1214)$ |
| $7$ | 78,424 | `[(1, 2)]` ($n_0 = 7^*$) | $3.08 \times 10^{-37}$ at $(300, 599)$ | $5.83 \times 10^{-4}$ at $(527, 839)$ |

*($^*$non-primitive scaled trivial cycle from $D(1, 2) = 1 \mid d$.)*
Notice why the exhaustive $k \le 300$ minimum nonzero distances are exponentially small at $S = 2k - 1$ ($d = 1, 7$), $S = k + 1$ ($d = -1$), and $S = 3k - 1$ ($d = 5$): those vectors perturb the constant cycles `[2,...,2]`, `[1,...,1]`, `[3,...,3]` in a single position, so $d \cdot \Sigma / D$ approaches $1$ (or $7$) exponentially fast as $k \to \infty$ while remaining strictly non-integer because $\gcd(\Sigma, D) = 1$ and $|D| > 1$.

#### 3. Adversarial $\log_2 3$ convergents (`adversarial_convergents.csv`)

| $k$ | $S$ | $\operatorname{sgn}(D)$ | $\gcd(\Sigma, |D|)$ | Odd integer? | $\operatorname{dist}_{\text{odd}}(\pm \Sigma/D)$ | $\lfloor |\Sigma/D| \rfloor$ |
|---:|---:|---:|---:|---|---:|---:|
| $1$ | $1$ | $-1$ | $1$ | Yes ($n_0 = 1$, $d = -1$) | $0$ | $1$ |
| $1$ | $2$ | $+1$ | $1$ | Yes ($n_0 = 1$, $d = 1$) | $0$ | $1$ |
| $2$ | $3$ | $-1$ | $1$ | Yes ($n_0 = 5$, $d = -1$) | $0$ | $5$ |
| $5$ | $8$ | $+1$ | $1$ | No ($d = 13$ control) | $4.615 \times 10^{-1}$ | $24$ |
| $12$ | $19$ | $-1$ | $1$ | No | $3.056 \times 10^{-1}$ | $219$ |
| $41$ | $65$ | $+1$ | $1$ | No | $1.395 \times 10^{-1}$ | $867$ |
| $53$ | $84$ | $-1$ | $1$ | No | $1.555 \times 10^{-1}$ | $6,143$ |
| $306$ | $485$ | $+1$ | $1$ | No | $9.349 \times 10^{-1}$ | $72,058$ |
| $665$ | $1,054$ | $-1$ | $1$ | No | $4.509 \times 10^{-2}$ | $3,664,765$ |
| $15,601$ | $24,727$ | $+1$ | $1$ | No | $1.337 \times 10^{-1}$ | $206,178,386$ |
| $31,867$ | $50,508$ | $-1$ | $1$ | No | $4.563 \times 10^{-1}$ | $1,054,720,842$ |
| $79,335$ | $125,743$ | $+1$ | $1$ | No | $3.418 \times 10^{-1}$ | $5,205,340,379$ |

---

## 4. Proposed `RESULTS.md` Entries

### Survived
- `[PROVED]` (Direction C, Stage 1) For every mechanical (balanced/Sturmian) parity vector $A \in \mathcal{M}(k, S)$ ($A_i = \lfloor (iS+t)/k \rfloor$) with $g = \gcd(k, S)$, $k' = k/g$, $S' = S/g$: $\gcd(\Sigma(A'), |D(k', S')|) = 1$, so primitive positive cycles of $T_d$ in $\mathcal{M}(k, S)$ exist iff $\gcd(k, S) = 1$ and $2^S - 3^k = d$ (exact 13-for-13 match with `controls/cycles.json`); for $d = 1, n_0 > 0$, this forces $2^{S'} - 3^{k'} = 1 \Rightarrow (k', S') = (1, 2)$, ruling out all nontrivial positive mechanical cycles of $3n + 1$ (an infinite family with $m = S - k \approx 0.585\,k$, outside $m$-cycle bounds). → `directions/C/report.md`

### Killed
- _none in Stage 1_

### Inconclusive
- _none in Stage 1_

---

## 5. Questions for the Owner Before Stage 2

1. **Generalizing the Hamming-distance-1 rotation trick to wider families:** Lemma C1's proof rested on the fact that $\mathcal{M}(k', S')$ has two cyclic rotations $A^{(0)}$ and $A^{(1)}$ whose cumulative-sum vectors differ by $+1$ in a **single** coordinate, forcing $\Sigma(A^{(1)}) - \Sigma(A^{(0)}) = 3^a 2^b$ (a 3-smooth number coprime to $D$). For Stage 2, should we attempt to generalize this to **almost-balanced / bounded-imbalance words** (where two rotations differ in $r \ge 2$ positions, yielding a short linear combination of $3^{a_j} 2^{b_j}$ terms) or **periodic words with a single defect** (the second family in `DIRECTIONS.md` §C)?
2. **Formalization in Lean 4:** Once Direction L's Lean 4 infrastructure is merged, should Lemma C1 be prioritized as a benchmark theorem for Lean 4 formalization? Its proof is completely elementary (about 25 lines of integer arithmetic + mod 8) and does not require linear forms in logarithms.
3. **Literature check before citing as new:** Before treating Lemma C1 as a novel result outside this repo, should we check whether the coprimality identity $\gcd(\Sigma(A), 2^S - 3^k) = 1$ for balanced/Sturmian parity vectors is already known in the Collatz literature (e.g., papers on "balanced" or "quasi-uniform" or "Christoffel" cycles)?
