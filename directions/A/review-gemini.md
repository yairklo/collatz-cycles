# Refuter Review (R) — Direction A, Stage 2 (PR #5)

- **Reviewer:** R (Gemini 4 Neon)
- **Branch:** `review/a-stage2-gemini`
- **Target reviewed:** `directions/A/report_stage2.md`, `directions/A/single_candidate.py`, `directions/A/stage2_run.py`, `directions/A/independent_bounds.py`, `directions/A/falsification_stage2.md`, `directions/A/results/stage2.{md,json}` (merged in PR #5, commits `3fdf862` and `45dba96`).
- **Pre-check:** `python tests/test_core.py` passed (`8/8` tests, `115` control cycles).
- **Independent implementation:** Zero-dependency Python standard library only (`decimal.Decimal` at 110 digits with certified outward rounding on `+`, `-`, `*`, `/`, squaring-certified `sqrt`, and rigorously tail-bounded series for `ln`, `ln(1+u)`, `exp`, `expm1`, plus exact `int`/`Fraction`). No `mpmath`, no shared code from `directions/A/`.

---

## Executive Summary & Verdicts

| Claim | Verdict | Basis / Caveat |
|---|---|---|
| **Lemma S1** (block product identity) | **holds** (auxiliary for general $d$; $d=1$ and $n_0 > 0$ lines present) | Algebra verified; exact on all 114 controls with $m \ge 1$ (already manager-verified; re-confirmed via independent block decomposition). |
| **Lemma S2** (budget and growth) | **holds** | Algebra verified line by line; $d=1$ and $n_0 > 0$ lines present; 0/75 failures on positive controls with $m \ge 2$. |
| **Lemma S3** (envelope $e_j$) | **holds** | Derived from scratch from S2; $c$, $G_r$, $A_j$, every inequality direction, and LP tightness verified; unconditional lower bound on $x_j$ once cyclically indexed from the global minimum $n_1$; 0/75 failures on positive controls with $m \ge 2$. |
| **Lemma S4** (pinning for $(q_{43}, p_{43}-q_{43}, 92)$) | **holds** (with one non-fatal code defect noted) | Independently recomputed in certified stdlib interval arithmetic: exact match on $n_{1,\text{lo}}$, $n_{1,\text{hi}}$, $e_2$, $e_3$, $e_{92}$, $R_2$. **Defect found:** `single_candidate.py:143` calls `math.floor()` on an `mpf` $> 2^{53}$, coercing to IEEE-754 `float` (round-to-nearest-even, not floor). For this target it happened to round *down* by `1003.54`, so `lm_lo` remained valid, but it must be fixed before reuse. |
| **Theorem S5** (exclusion of $m=92$, $(q_{43}, p_{43}-q_{43})$) | **holds** | Independently reproduced without `mpmath`: exact match on **1 290** shapes, **55** windows, **75 943** candidates, **74 842 / 1 101** discard split, **0** survivors; Route B independently reproduced (**696 646** combos, **0** candidates); `residue()` modulus $2^{k_1+l_1+1}$ and affine $n_2(n_1)$ proved and checked on all 528 control blocks; search passes the $3n+d$ filter (**75/75** $d \ne 1, m \ge 2$ controls returned). |
| **Corollary S6** (no nontrivial 92-cycle at $X_0 = 2^{71}$; $m \ge 93$) | **holds**, conditional on stated inputs (A4 + Barina 2025 + H23 Thm 21/23 + SdW10 Lemma 16) | Follows directly from S5 + A4 + H23 ($m \le 91$). Citations match `LITERATURE.md` / `RESULTS.md` (minor note on `H23 Lemma 8` below). |

**Repository audit question (yes/no):**
> *Does anything in the repository let you confirm that `single_candidate.py` was unchanged between the main run and the passing C3 run?*

**No.** See Section 5 for the commit and code evidence. However, because our independent zero-dependency reimplementation reproduces the `m = 92` exclusion identically, S5's validity does not depend on that historical claim.

---

## 1. Focus 1: The Envelope (Lemma S3) and Pinning (Lemma S4)

### 1.1 Independent derivation from Lemma S2

Let a positive cycle of $C_d$ ($d > 0$ odd, $\gcd(d, 3) = 1$) have $m \ge 1$ local minima $n_1, \dots, n_m > 0$ in cyclic order, with block $i$ consisting of $k_i \ge 1$ o-steps and $l_i \ge 1$ e-steps:
$$n_i + d = a_i 2^{k_i} \quad (a_i \ge 1 \text{ odd}), \qquad a_i 3^{k_i} - d = 2^{l_i} n_{i+1}.$$
Note that $l_i \ge 1$ always holds because $a_i, 3^{k_i}, d$ are odd (so $a_i 3^{k_i} - d$ is even) and $a_i 3^{k_i} - d \ge \frac{3}{2}(n_i + d) - d = \frac{3}{2} n_i + \frac{1}{2} d > 0$.

Set $\delta = \log_2 3 > 1$ and $x_i = \log_2(n_i + d)$.

1. **Budget ($k_i \le x_i$):** Since $a_i \ge 1$, $2^{k_i} \le a_i 2^{k_i} = n_i + d$, hence $k_i \le x_i$.
2. **One-step growth:** Rewriting $n_{i+1} + d$:
   $$n_{i+1} + d = \frac{(n_i + d)(3/2)^{k_i}}{2^{l_i}} + d(1 - 2^{-l_i}) < \frac{1}{2}(n_i + d)^\delta + d = \frac{(n_i + d)^\delta}{2}\bigl(1 + 2d(n_i + d)^{-\delta}\bigr),$$
   using $l_i \ge 1$ (so $2^{-l_i} \le \frac{1}{2}$ and $1 - 2^{-l_i} < 1$), $d > 0$, and $(3/2)^{k_i} = 2^{(\delta - 1)k_i} \le (n_i + d)^{\delta - 1}$ (since $\delta - 1 > 0$ and $k_i \le x_i$). Taking $\log_2$ gives
   $$x_{i+1} < \delta x_i - 1 + \eta_i, \qquad \eta_i := \log_2\bigl(1 + 2d(n_i + d)^{-\delta}\bigr).$$
   Since $\eta(x) = \log_2(1 + 2d \cdot 2^{-\delta x})$ is strictly decreasing in $x$ for $d > 0$, if $x_i \ge x_{\text{lo}}$ for all $i$ then $\eta_i \le \eta_{\max} := \log_2(1 + 2d \cdot 2^{-\delta x_{\text{lo}}})$.
3. **Constant $c$:** Define $c := \frac{1 - \eta_{\max}}{\delta - 1}$. Then $\delta c - c = 1 - \eta_{\max}$, so for all $i$:
   $$x_{i+1} - c < \delta x_i - (1 - \eta_{\max}) - c = \delta(x_i - c).$$
   Because $\delta > 0$, multiplying by $\delta$ preserves the inequality regardless of the sign of $x_i - c$. (In fact, for $n_i \ge 1, d \ge 1$ we have $2d(d+1)^{-\delta} \le 2/3$, so $\eta_{\max} < \log_2(5/3) < 1$ and $c > 0$ always.) By induction, for any index $s$ and $t \ge 0$:
   $$x_{s+t} \le c + (x_s - c)\delta^t.$$
4. **Split at $j \in \{2, \dots, m\}$ and geometric sum $G_r$:**
   - **Prefix ($1 \le i \le j - 1$):** From $s = 1$ with $x_1 \le X_1$ and $\delta^{i-1} > 0$,
     $$\sum_{i=1}^{j-1} x_i \le \sum_{i=1}^{j-1}\bigl[c + (X_1 - c)\delta^{i-1}\bigr] =: A_j.$$
     In `single_candidate.py:99`, at loop index `j` (`2..m`), `A` adds `c + max(0, hi(X1 - c)) * delta**(j - 2)`, which is the $i = j - 1$ term (no off-by-one); replacing $X_1 - c$ with $\max(0, \text{hi}(X_1 - c))$ only enlarges $A$, which is conservative.
   - **Suffix ($j \le i \le m$, count $r := m - j + 1 \ge 1$):** From $s = j$ with $t = i - j \in \{0, \dots, r-1\}$,
     $$\sum_{i=j}^{m} x_i \le r c + (x_j - c) \sum_{t=0}^{r-1} \delta^t = r c + (x_j - c) G_r, \qquad G_r := \frac{\delta^r - 1}{\delta - 1} > 0.$$
     Boundary checks: at $j = m$, $r = 1$, $G_1 = 1$, giving $e_m = K - A_m$; at $j = 2$, $r = m - 1$, $A_2 = X_1$, giving $e_2 = c + (K - X_1 - (m-1)c)/G_{m-1}$. No off-by-one anywhere.
   - **Solving for $x_j$:** Combining $K = \sum_{i=1}^m k_i \le \sum_{i=1}^m x_i \le A_j + r c + (x_j - c) G_r$ and dividing by $G_r > 0$:
     $$x_j \ge c + \frac{K - A_j - r c}{G_r} =: e_j.$$
   - **LP tightness:** $e_j$ is the exact optimum of the linear program minimizing $x_j$ over $x_1 \le X_1$, $x_{i+1} - c \le \delta(x_i - c)$ ($i \ne j - 1$), $\sum_{i=1}^m x_i \ge K$ (achieved by $x_1 = X_1$, maximal growth $1 \to \dots \to j-1$, a drop at $j - 1 \to j$, and maximal growth $j \to \dots \to m$).

### 1.2 Interval rounding direction & code audit of Lemma S3 / S4

- **Lemma S3 (`envelope`, `single_candidate.py:88-103`):** Sound. The exact real $\eta^* = \log_2(1 + 2d \cdot 2^{-\delta x_{\text{lo}}}) \ge \eta_i$ lies in `eta`, so $c^* = (1 - \eta^*)/(\delta^* - 1) \in c$, and `A` encloses an upper bound $A_{\text{upper}} \ge A_j^*$. By inclusion monotonicity of interval arithmetic, `lo(val)` $\le c^* + (K - A_{\text{upper}} - r c^*)/G_r^* \le e_j^* \le x_j$.
- **Iteration in Lemma S4 (`x1_bounds`, `single_candidate.py:122-170`):** Non-circular by induction. Iteration 0 starts from valid envelope-free bounds $n_{1,\text{hi}}^{(0)}$ (from $\lambda < m \log(1 + d/n_1)$), $n_{1,\text{lo}}^{(0)}$ (from $\tau_1 \le \lambda$ with $l_m \ge 1$), and $l_{m,\text{lo}}^{(0)} = 1$. Each step derives sound updated bounds from the previous valid bounds. The lower bound $2^{l_m} n_1 = a_m 3^{k_m} - d \ge \frac{3}{2}(n_m + d) - d = n_m + \frac{1}{2} n_m + \frac{1}{2} d > 2^{e_m} - \frac{d}{2}$ holds for all $d > 0, n_m > 0$.
- **Code defect found in `single_candidate.py:143`:**
  ```python
  lm_lo = max(lm_lo, int(math.floor(lo(ivlog2(num / n1_hi)))))
  ```
  `mpmath.ivmpf` does not implement `__floor__`, so `math.floor()` silently coerces `lo(...)` to a 53-bit IEEE-754 `float` (round-to-nearest-even, **not** directed floor). At $l_m \approx 1.078 \times 10^{19} \approx 2^{63.2}$, 1 ULP of `float` is `2048`:
  - True `lo(ivlog2(num / n1_hi))` = `10783203583383456747.54...`
  - `int(lo(...))` = `10783203583383456747`
  - `math.floor(lo(...))` = `10783203583383455744` (rounded **down** by `1003.54` by 50/50 luck; had the exact value been 21 larger, `math.floor` would have rounded **up** by `+1024`, yielding an unsound lower bound on $l_m$).
  - For this $(K, L, m=92)$, the defect did **not** invalidate S4 or S5 (A's `lm_lo` was smaller, hence conservative, and $2^{-10^{19}}$ is negligible to $10^{18}$ digits anyway). Still, line 143 must be changed to `int(lo(...))` (and line 306 `kmax = int(hi(X1))` for consistency) before reusing the code in Stage 3.

### 1.3 Does $e_j$ rely on an implicit assumption about where the global minimum sits?

**No — $e_j$ is a rigorous, unconditional lower bound on $x_j$ once the cycle is cyclically indexed with a global minimum at position 1.**

1. Every nonempty finite cycle of $C_d$ ($d > 0, n_i > 0$) has a global minimum $n_1$ among its odd elements, and that global minimum is automatically a local minimum (if $n_1$ were preceded by an accelerated step with $e = 1$, then $n_1 = (3 n_{\text{prev}} + d)/2 > n_{\text{prev}}$, contradicting minimality).
2. Cyclically rotating the cycle so $n_1$ sits at index 1 is without loss of generality and leaves $(K, L, m)$ invariant.
3. Once index 1 is a global minimum, $n_i \ge n_1$ holds for every $i = 1, \dots, m$, so both $x_1 \le X_1$ (from S1/S4) and $x_i \ge x_{\text{lo}}$ (for $\eta_{\max}$) hold unconditionally. **No assumption is made about unimodality, where the global maximum sits, or how the remaining $m - 1$ minima are arranged.** Even if the cycle is non-primitive (ties $n_j = n_1$), Lemma S3 still holds at every occurrence of the global minimum and `verify()` discards only on strict `n < n1`.
4. Tested directly on all **75** positive control cycles in `controls/cycles.json` with $m \ge 2$ (using our certified stdlib interval library): **0/75** failures of Lemma S2, **0/75** failures of Lemma S3 (under both exact $X_1 = x_1$ and the solver's iterated $X_1$).

---

## 2. Focus 2: Independent Zero-Dependency Reproduction (stdlib only)

Using an independent implementation built solely on Python's standard library (`decimal.Decimal` at 110-digit precision with certified directed rounding + `int`/`Fraction`, zero `mpmath`, zero code imported from `directions/A/`), we recomputed the entire $m = 92$ exclusion, Route B, and calibration C1 ($m = 91$).

### 2.1 Method M ($m = 92$, $(K, L) = (205632218873398596256, 120287136981023372109)$)

| Quantity | A (`results/stage2.md`) | R (independent stdlib, 110-digit certified IV) | Difference |
|---|---|---|---|
| `n1_lo` | `11235001691093021257301` | `11235001691093021257301` | **0 (exact)** |
| `n1_hi` | `11954868071480911159299` | `11954868071480911159299` | **0 (exact)** |
| `lm_lo` | `10783203583383455744` | `10783203583383456747` | **+1 003** (A's `math.floor` float53 bug, §1.2) |
| `e_2` | `77.30414368584577` (exact `...78653918...`) | `77.304143685845786539...` | Exact match; A's JSON truncated via `float()` |
| `e_3` | `121.5241688924257` (exact `...7134965...`) | `121.52416889242571350...` | Exact match; A's JSON truncated via `float()` |
| `e_92` | `1.078e19` (exact `10783203583383456820.88...`) | `10783203583383456820.88...` | **0 (exact to 20 digits)** |
| `R_max_after_2` | `2.615652015382975e-37` | `2.6156520153829751204e-37` | **0 (exact to float64)** |
| **Shapes** | **1 290** | **1 290** | **0 (exact)** |
| **Windows** | **55** | **55** | **0 (exact)** |
| **Candidates** | **75 943** | **75 943** | **0 (exact)** |
| Discards: `x_j < e_j` | **74 842** | **74 842** | **0 (exact)** |
| Discards: `n_j < n_1` | **1 101** | **1 101** | **0 (exact)** |
| Survivors / Cycles | **0 / 0** | **0 / 0** | **0 (exact)** |

### 2.2 Per-block discard breakdown and boundary margins

Every single one of the 75 943 candidates is discarded at block 2 or block 3, with large margins far from any rounding boundary:
- **Block 2 (`x_2 < e_2`):** `37 743` candidates; largest $x_2 = 77.284201$ vs $e_2 = 77.304144$ (margin **0.019943 bits**).
- **Block 3 (`n_3 < n_1`):** `1 101` candidates; largest $n_3 / n_1 = 0.962169 < 1$ (margin **> 3.7%**).
- **Block 3 (`x_3 < e_3`):** `37 099` candidates; largest $x_3 = 88.214356$ vs $e_3 = 121.524169$ (margin **33.31 bits**).
- **Block $\ge 4$:** `0` candidates reach block 4.

### 2.3 Route B and C1 ($m = 91$) independently reproduced (stdlib only)

- **Route B (2-adic congruences on blocks 1–2):**
  - Matching A's continuous `up2`/`up3` bounds in certified Decimal intervals: **696 646** shape combinations (exact match to A's `696646`), **0** admissible $n_1$ (exact match to A's `0`).
  - With looser integer bounds: **723 478** combinations, **0** admissible $n_1$.
  - Minor prose note: `report_stage2.md:150` states Route B fixes "> 85 low bits of $n_1$" while S4's range holds "~$2^{69.4}$ integers"; the exact numbers are $\min(k_1 + l_1 + k_2 + l_2 + 1) = 89$ bits and $\log_2(n_{1,\text{hi}} - n_{1,\text{lo}}) = 69.2863$ (even stronger than stated).
- **C1 ($m = 91$):** `e_2 = 121.52417`, `0` shapes, `0` candidates, `0` survivors, `0` cycles (matches A).

---

## 3. Focus 3: Exactness of `residue()` and `verify()`

### 3.1 Proof that the exact modulus is $2^{k_1 + l_1 + 1}$ (neither $2^{k_1+l_1}$ nor $2^{k_1+l_1+2}$)

Fix odd $d$ ($\gcd(d, 3) = 1$) and integers $k_1, l_1 \ge 1$. Under $C_d$:
1. Starting at odd $n_1$, the orbit performs *exactly* $k_1$ o-steps iff $v_2(n_1 + d) = k_1$, i.e. $n_1 + d = a \cdot 2^{k_1}$ with $a$ odd (for $0 \le t < k_1$, $u_t = a 3^t 2^{k_1 - t} - d$ is odd; at $t = k_1$, $u_{k_1} = a 3^{k_1} - d$ is even).
2. From $u_{k_1} = a 3^{k_1} - d$, the orbit performs *exactly* $l_1$ e-steps iff $v_2(a 3^{k_1} - d) = l_1$, i.e.
   $$a 3^{k_1} - d \equiv 2^{l_1} \pmod{2^{l_1 + 1}} \iff a \equiv d \cdot 3^{-k_1} + 2^{l_1} \pmod{2^{l_1 + 1}}.$$
   Because $l_1 \ge 1$ and $d, 3^{-k_1}$ are odd, this unique residue $a_0 \pmod{2^{l_1 + 1}}$ is automatically odd.
3. Substituting $n_1 = a \cdot 2^{k_1} - d$:
   $$a \equiv a_0 \pmod{2^{l_1 + 1}} \iff n_1 \equiv a_0 \cdot 2^{k_1} - d \pmod{2^{k_1 + l_1 + 1}}.$$
- **Why not $2^{k_1 + l_1}$:** Fixing $n_1 \bmod 2^{k_1 + l_1}$ fixes $a \bmod 2^{l_1}$, which only enforces $v_2(a 3^{k_1} - d) \ge l_1$; adding $2^{k_1 + l_1}$ flips $v_2$ between $= l_1$ and $\ge l_1 + 1$ (50% false positives).
- **Why not $2^{k_1 + l_1 + 2}$:** Adding $2^{k_1 + l_1 + 1}$ to $n_1$ adds $2^{l_1 + 1}$ to $a$, preserving both $a \equiv 1 \pmod 2$ and $a 3^{k_1} - d \equiv 2^{l_1} \pmod{2^{l_1 + 1}}$; fixing $n_1 \bmod 2^{k_1 + l_1 + 2}$ would discard half of all valid $n_1$ (50% false negatives).

### 3.2 Exactness of the affine map $n_2(n_1)$

For any $n_1$ in the residue class above, $a = (n_1 + d) / 2^{k_1}$ and
$$n_2 = \frac{a 3^{k_1} - d}{2^{l_1}} = \frac{(n_1 + d) \cdot 3^{k_1} / 2^{k_1} - d}{2^{l_1}},$$
which matches `single_candidate.py:190` identically. Since $n_2(n_1)$ is strictly increasing in $n_1$ and $\tau_1, \tau_2$ are strictly decreasing in $n_1, n_2$ (for $d > 0$), $\tau_1 + \tau_2$ is strictly decreasing in $n_1$, justifying the bisection in `window()`.

### 3.3 Computational verification (exhaustive + `controls/cycles.json`)

- **Exhaustive modulus test:** Tested all **175** triples $(d, k_1, l_1)$ with $d \in \{1, 5, 7, 11, 13, -1, -5\}$ and $1 \le k_1, l_1 \le 5$ over 4 full periods:
  - mod $2^{k_1 + l_1 + 1}$: **0** false positives, **0** false negatives across all 175 triples.
  - mod $2^{k_1 + l_1}$: exactly 50% false positives (every extra hit has $l \ge l_1 + 1$).
  - mod $2^{k_1 + l_1 + 2}$: exactly 50% false negatives (drops half of valid $n_1$).
- **Control set test (all 114 controls with $m \ge 1$, including $d \ne 1$ and $d < 0$):** Across all **528** blocks:
  - `residue()` mod $2^{k+l+1}$ mismatches: **0 / 528**.
  - Exact `Fraction` affine $n_2(n_1)$ mismatches: **0 / 528**.
  - Real control blocks that would be missed if modulus were $2^{k+l+2}$: **209 / 528** (demonstrating that an off-by-one upward in the modulus immediately breaks real cycles).
- **`verify()` audit (`single_candidate.py:261-294`):** Every discard branch is sound for testing whether $n_1$ is the global minimum of a $(d, K, L, m)$-cycle, including repeated cycles ($m_b \mid m$). Minor observations:
  1. For $m = 1$, if `len(bl) == m` and `nxt != n1`, `verify()` returns `("survive", 1)` rather than discarding (conservative; never falsely excludes a cycle, irrelevant for $m = 92$).
  2. `__post_init__` checks `d > 0 and d % 2 == 1` but does not assert `d % 3 != 0`; passing $3 \mid d$ would violate the project convention and could hit `a0 * 3**k1 - d == 0` in `residue()`.

---

## 4. Focus 4: The $3n+d$ Filter at the Level of the Search

To confirm that the *search* (not merely the individual lemmas) respects the $3n+d$ filter and does not exclude existing cycles:

1. **d-generic search on all $d \ne 1, d > 0, m \ge 2$ control cycles (75 cycles):**
   - A's `single_candidate.Problem(d, K, L, m).run()`: returned the cycle's true global minimum `n0` on **75 / 75** controls (**0** excluded).
   - Our independent stdlib `IndependentSolver(d, K, L, m).run()`: returned `n0` on **75 / 75** ($d \ne 1, m \ge 2$) and **89 / 89** ($d > 0, m \ge 1$) controls (**0** excluded).
   - Representative traces (`d = 5, m >= 2`):
     - `d = 5, n0 = 23, (K, L, m) = (3, 2, 2)`: $n_1 \in [10, 57]$, 19 shapes, 4 windows, 7 candidates $\to$ `cycles = [23]`.
     - `d = 5, n0 = 187, (K, L, m) = (17, 10, 6)`: $n_1 \in [61, 776]$, 55 shapes, 26 windows, 250 candidates $\to$ `cycles = [187]`.
     - `d = 5, n0 = 347, (K, L, m) = (17, 10, 7)`: $n_1 \in [61, 906]$, 57 shapes, 27 windows, 306 candidates $\to$ `cycles = [347]`.
     - Also passed large controls such as `d = 29, n0 = 7055, (K, L, m) = (41, 24, 16)` (16 581 candidates $\to$ `7055` returned).
2. **Contrast test (feeding the same $(K, L, m)$ to the $d = 1$ search):**
   - Across the **61** distinct $(K, L, m)$ triples from those 75 $d \ne 1, m \ge 2$ controls, running with `d = 1` instead of the control's $d$ returned **0** cycles (59/61 excluded outright with 0 survivors; 2 triples `(17, 10, 5)` and `(17, 10, 6)` left 1–2 non-closing trajectories hitting `max_depth = m`).
3. **Adversarial $d = 1$ sanity checks:**
   - Trivial cycle and repeats $r = 1 \dots 6$: all returned `cycles = [1]`.
   - Even convergents of $\log_2 3$ up to $(S, k) = (24727, 15601)$ and top 10 `tight_pairs(60)` for $m = 2, 3$: all returned `cycles = []`, `survive = []`.

**Verdict on search-level filter:** Passes. The search genuinely distinguishes $d = 1$ from $d \ne 1$ through the $d$-dependent product identity, envelope, 2-adic residue, and exact $C_d$ trajectory.

---

## 5. Repository Audit: Was `single_candidate.py` Unchanged Between the Main Run and C3?

**Answer: No — nothing in the repository confirms this.**

**Evidence:**
1. Commit `3fdf862` (`2026-12-17 22:41:27 UTC`) committed only `falsification_stage2.md` and `f1_precorrigendum.*` (good: pre-registration genuinely preceded search code).
2. Commit `45dba96` (`2026-12-17 23:08:45 UTC`) added all search code, tests, report, and result files (`single_candidate.py`, `stage2_run.py`, `independent_bounds.py`, `test_single_candidate.py`, `report_stage2.md`, `results/stage2.{json,md}`) in a single commit. There are no intermediate commits, git hashes, or file digests recorded between the initial main run, the two failed C3 runs mentioned in `report_stage2.md:194-198`, and the passing C3 run.
3. Moreover, `single_candidate.py:66-67` defines `e_override` and `budget` annotated `# C3 only:`, showing that `single_candidate.py` *was* edited at some point to support the C3 harness (though git history cannot distinguish whether that edit occurred before or after the initial main run).

**Mitigating observation:** In the final committed code, `stage2_run.py` runs `main_m92` (line 252) and `C3_planted` (line 259) sequentially in a single invocation against the same committed `single_candidate.py` (`runtime_s = 313.1`), and our independent stdlib reimplementation reproduces the `main_m92` exclusion byte-for-byte on every count. Thus, while the historical process claim cannot be verified from git, the mathematical and computational exclusion itself is independently confirmed.

---

## 6. Citations Check (against `LITERATURE.md` and `RESULTS.md`)

- **Barina 2025 ($X_0 = 2^{71}$):** Matches `LITERATURE.md` §2.1 (`[VERIFIED: Springer abstract]`).
- **Hercher 2023 ($m \le 91$, Thm 21 & corrigendum, v1–v2 $m \le 90$):** Matches `LITERATURE.md` §2.2 (`[VERIFIED]`). Minor note: `report_stage2.md:89` cites `H23 Lemma 8` for $2^{k_i} \mid n_i + 1$, a lemma number not itemized in `LITERATURE.md`; this is harmless because the divisibility is proved inline from the block chain equation on line 71.
- **Simons–de Weger 2010 (`SdW10`):** Matches `LITERATURE.md` §2.2 and `RESULTS.md` A2/A4. S4/S5 do not depend on `SdW10 Cor 5` as a black box (the starting upper bound is proved directly from Lemma S1).
- **Direction A Stage 1 (`A4`) & Direction C (`Lemma C1`):** Accurately referenced against `RESULTS.md`.
- **Section 0 (F1 pre-corrigendum follow-up):** Primary arXiv PDFs are not in the repository, so textual assertions about v1/v2/v3 displays were not re-checked against external PDFs; as `report_stage2.md` notes, S5/S6 do not depend on those F1 deviations.

---

## 7. Recommendations for the Manager

1. **S5 and S6 may be upgraded from `PENDING REVIEW` to `Survived`** (keeping S6's existing conditional tags on A4 / Barina 2025 / H23 / SdW10).
2. **Fix two small items in `directions/A/single_candidate.py` before any Stage 3 reuse** (e.g., $m = 93 \dots 101$):
   - Replace `int(math.floor(lo(ivlog2(num / n1_hi))))` (line 143) with `int(lo(ivlog2(num / n1_hi)))` and `int(math.floor(hi(X1)))` (line 306) with `int(hi(X1))` to eliminate silent 53-bit `float` coercion.
   - Add `assert self.d % 3 != 0` in `__post_init__`.
3. **Optional (portability):** As this review demonstrates, the full $m = 92$ exclusion runs in ~2.5 minutes using Python's standard library alone (`decimal` + `int`), so an eventual external verification script does not need `mpmath`.
