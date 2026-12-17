# Direction B (Stage 1) — Modular and $p$-adic Obstructions to $D \mid \Sigma$

**Verdict:** **Structural single-prime obstructions to $D \mid \Sigma$ are dead for $d = 1, n_0 > 0$.** `[VERIFIED NUMERICALLY up to k = 14 (exhaustive) and k <= 100 (large/adversarial)]`
Once cyclic-rotation symmetry is accounted for (reducing the effective trial count for hitting $0 \pmod p$ from $N(k,S) = \binom{S-1}{k-1}$ to the cyclic necklace count $N_{\text{orb}}(k,S)$), **0 of 76** triples $(k, S, p)$ with $p \le N_{\text{orb}}(k,S)$ in the exhaustive $d = 1$ scan ($k \le 14$) miss $0 \pmod p$. Every unhit $d = 1$ triple has $p > N_{\text{orb}}(k,S)$ and matches a random-orbit Poisson model. By contrast, the $d = -1$ / $d = 5$ comparison uncovered **one genuine infinite small-prime structural obstruction**: for every odd $k \ge 1$ and $S = k + 2$, $5 \mid D(k, k+2)$ while $\Sigma(A) \not\equiv 0 \pmod 5$ for all valid $A$, ruling out odd-$k$, $S = k+2$ cycles whenever $5 \nmid d$ (`[PROVED]`, Lemma B.1).

---

## 1. What Was Attempted

All computations used exact integer arithmetic (`int`, `Fraction`, standard library only; deterministic Miller–Rabin + Brent Pollard-$\rho$ factorization verified by exact product recomposition).

1. **Exhaustive single-prime scan for $d = 1$, $1 \le k \le 14$, all $S \in \text{S\_range}(k, 1)$** `[VERIFIED NUMERICALLY up to k = 14]` (`directions/B/stage1_scan.py` $\to$ `results_d1_all.csv`, `unhit_d1.csv`):
   - Scanned all **106** triples $(k, S, p)$ with $p \mid D(k, S) = 2^S - 3^k$.
   - Exact zero-hit determination via brute force ($N \le 5000$), verified random witnesses, exact Python-`int` bitmask DP ($p \le 500{,}000$), and exact value-split Meet-in-the-Middle ($p > 500{,}000$). Solvers passed a 129-triple exact agreement self-test against `all_A_vectors` before scanning.
   - Result: **86 HIT**, **20 UNHIT** (for $k \ge 6$: 41 $(k, S)$ pairs, of which 25 have all primes hit and 16 have one unhit prime).
   - **Critical structural finding (cyclic-orbit reduction):** Because shifting $(e_1, \dots, e_k) \mapsto (e_2, \dots, e_k, e_1)$ satisfies the exact identity
     $$2^{e_1} \Sigma(A') = 3 \Sigma(A) + D(k, S) \equiv 3 \Sigma(A) \pmod p \qquad (p \mid D(k,S)),$$
     `[PROVED]` the residue $0 \pmod p$ is a fixed point of cyclic rotation while nonzero residues are scaled by $3 \cdot 2^{-e_1} \bmod p$. Hence the zero-set $\{A : \Sigma(A) \equiv 0 \pmod p\}$ is a union of full cyclic orbits, and the effective number of independent trials for hitting $0 \pmod p$ is the necklace count
     $$N_{\text{orb}}(k, S) = \frac{1}{k} \sum_{g \mid \gcd(k, S)} \varphi(g) \binom{S/g - 1}{k/g - 1}.$$
   - Measured against $N_{\text{orb}}(k, S)$ for $d = 1$ ($k \le 14$):
     - **$p \le N_{\text{orb}}(k, S)$:** **76 / 76 HIT**, **0 UNHIT**.
     - **$p > N_{\text{orb}}(k, S)$:** **10 HIT**, **20 UNHIT** (maximum $N_{\text{orb}}/p$ among unhit for $k \ge 6$ is $66/83 \approx 0.795$ at $(7, 12, 83)$).
     - Independent-orbit Poisson expectation $\sum \exp(-N_{\text{orb}}/p)$ predicts **26.03** unhit triples for $k \le 14$ (**20.12** for $k \ge 6$), versus **20** observed (**16** for $k \ge 6$) `[HEURISTIC]`. Thus $0 \pmod p$ is hit slightly *more* often than random orbits predict.

2. **Comparison scans for $d = -1$ and $d = 5$, $1 \le k \le 14$, and control-set check** `[VERIFIED NUMERICALLY up to k = 14]` (`results_dm1_all.csv`, `unhit_dm1.csv`, `results_d5_all.csv`, `unhit_d5.csv`, `control_comparison.csv`):
   - **$d = -1$** ($k \le S < S_{\min}(k)$): **141** triples; **89 HIT**, **52 UNHIT** (Poisson expected: 91.18). Exactly **3** unhit triples have $p \le N_{\text{orb}}(k, S)$: $(9, 11, 5)$, $(11, 13, 5)$, and $(13, 15, 5)$ — all belonging to the infinite family $S = k + 2$, $k$ odd, $p = 5$ (continuing $(3, 5, 5)$ in $d = 1, 5$ and $(5, 7, 5), (7, 9, 5)$ in $d = -1$).
   - **$d = 5$** ($S_{\min}(k) \le S \le 3k$): **385** triples; **333 HIT**, **52 UNHIT** (Poisson expected: 65.12). Only **1** unhit triple has $p \le N_{\text{orb}}(k, S)$: $(6, 14, 101)$ with $N_{\text{orb}} = 217$, $N_{\text{orb}}/p \approx 2.15$ (random miss probability $e^{-2.15} \approx 11.7\%$, consistent with a Poisson tail across 385 triples).
   - **Control set (`controls/cycles.json`, 115 cycles, 296 $(cycle, p)$ pairs):** 100% consistent. Every prime $p \mid |D|$ with $p \nmid d$ satisfies $\Sigma(A) \equiv 0 \pmod p$ on the cycle's own $A$ vector. The three $d = 5$ control cycles with $p = 5 \mid d$ and $k \le 14$ — namely $(n_0, k, S) = (1, 1, 3)$, $(19, 3, 5)$, $(23, 3, 5)$ — all sit in the $S = k + 2$, odd-$k$ family where $\Sigma(A) \not\equiv 0 \pmod 5$ for every $A$, succeeding solely because $5 \mid d$.

3. **Large-$k$ random family and adversarial convergent/tight-pair family** `[VERIFIED NUMERICALLY up to k = 100]` (`results_large_and_adversarial.csv`):
   - Tested **36** $(k, S)$ pairs from `log2_3_convergents(10)`, `tight_pairs(60, top=25)`, and large $k \in \{20, 30, 50, 100\}$ ($S_{\min}$ and mid-range $S$), resolving all **93** prime factors $p \le 10^6$ (exact witness or exact bitmask DP; 0 inconclusive).
   - Result: **89 HIT**, **4 UNHIT**, with all 4 unhit entries at small $k \le 13$ and $p > N_{\text{orb}}(k, S)$: $(3, 5, 5)$, $(5, 8, 13)$, $(8, 13, 233)$, $(13, 21, 502829)$. Every single tested prime for $k \ge 14$ — including adversarial convergents $(17, 27)$, $(29, 46)$, $(41, 65)$, $(53, 84)$, $(58, 92)$ and $k = 50, 100$ — is **HIT**.

4. **Candidate handles from `DIRECTIONS.md` checked** (`directions/B/check_deep.py`):
   - **Multiplicative orders $\operatorname{ord}_p(2), \operatorname{ord}_p(3)$:** Among all 44 triples in $d = 1$ ($k \le 14$) with $\min(\operatorname{ord}_p(2), \operatorname{ord}_p(3)) \le 15$, **42 / 42** with $k \ge 6$ are HIT (only $(3, 5, 5)$ and $(5, 8, 13)$ are unhit) `[VERIFIED NUMERICALLY up to k = 14]`.
   - **Prime powers $p^e \parallel D$ ($e \ge 2$):** All 4 prime-power cases in $d = 1$ ($k \le 14$) — $(4, 8, 5^2)$, $(8, 16, 5^2)$, $(12, 24, 5^2)$, $(14, 28, 7^2)$ — are **HIT** mod $p^e$ `[VERIFIED NUMERICALLY up to k = 14]`.
   - **2-adic and 3-adic handles:** Since $D = 2^S - 3^k$ and $\Sigma(A) = 3^{k-1} + 2(\dots) = 2^{A_{k-1}} + 3(\dots)$ satisfy $\gcd(D, 6) = \gcd(\Sigma(A), 6) = 1$, $n_0 = d\Sigma(A)/D$ always lies in $\mathbb{Z}_2^\times \cap \mathbb{Z}_3^\times$ `[PROVED]`; there is no local 2-adic or 3-adic obstruction to $D \mid \Sigma$.

---

## 2. Lemma (At Most One, per `DIRECTIONS.md`)

*(Lean 4 / Lake is not installed in this environment; per `README.md` Rule 4, a complete written proof is provided below, backed by exact computational verification in `directions/B/verify_lemma.py`.)*

### Lemma B.1 — Mod-5 Obstruction for Odd $k$ and $S = k + 2$ `[PROVED]`

**Classification under Rule 2 (`3n+d` filter):** **Restricted-family $d$-filtered obstruction (auxiliary only for $d = 1, n_0 > 0$).** It has an explicit **`d = 1` line** ($5 \nmid d$) separating $d = 1$ from $d = 5$, and **no `n_0 > 0` line** (so it applies equally to $d = -1$, i.e. negative $3n+1$ cycles, where it excludes an infinite family; for $d = 1, n_0 > 0$, the product-identity bound $S \in [S_{\min}(k), 2k]$ intersects $S = k + 2$ only at $(k, S) = (3, 5)$).

**Statement.** Let $k \ge 1$ be odd, $S = k + 2$, and $d$ be an odd integer with $\gcd(d, 3) = 1$.
1. $5 \mid D(k, k+2) = 2^{k+2} - 3^k$.
2. For every valid cumulative-sum vector $A = (0 = A_0 < A_1 < \dots < A_{k-1} \le k + 1)$,
   $$\Sigma(A) \not\equiv 0 \pmod 5.$$
   Specifically, writing $\delta_i = A_i - i \in \{0, 1, 2\}$, $a = \min(\{i : \delta_i \ge 1\} \cup \{k\})$, and $b = \min(\{i : \delta_i = 2\} \cup \{k\})$,
   $$3^{-(k-1)} \Sigma(A) \equiv \frac{(-1)^a - 3(-1)^b}{2} \in \{1, 2, 3, 4\} \pmod 5.$$
3. If $5 \nmid d$ (in particular, for **$d = 1$** and **$d = -1$**), then $T_d$ has no cycle (positive or negative) with odd $k$ and $S = k + 2$.

**Proof.**
1. Modulo $5$, we have $2^2 \equiv -1 \pmod 5$ and $3 \equiv -2 \pmod 5$. Since $k$ is odd, $(-1)^k = -1$, so
   $$D(k, k+2) = 4 \cdot 2^k - 3^k \equiv (-1) \cdot 2^k - (-2)^k = -2^k + 2^k = 0 \pmod 5.$$
2. Modulo $5$, $3^{-1} \equiv 2 \pmod 5$ and $3^{-(k-1)} \not\equiv 0 \pmod 5$. Hence
   $$3^{-(k-1)} \Sigma(A) = \sum_{i=0}^{k-1} 3^{-i} 2^{A_i} \equiv \sum_{i=0}^{k-1} 2^{i + A_i} \pmod 5.$$
   Set $\delta_i = A_i - i$ for $0 \le i \le k - 1$. Because $A_0 = 0$, $A_{i+1} \ge A_i + 1$, and $A_{k-1} \le S - 1 = k + 1$, we have $0 = \delta_0 \le \delta_1 \le \dots \le \delta_{k-1} \le 2$. Moreover $i + A_i = 2i + \delta_i$, so $2^{i + A_i} = (2^2)^i 2^{\delta_i} \equiv (-1)^i 2^{\delta_i} \pmod 5$.
   By definition of $a, b$ ($1 \le a \le b \le k$), $\delta_i = 0$ for $0 \le i < a$, $\delta_i = 1$ for $a \le i < b$, and $\delta_i = 2$ for $b \le i < k$. Using the telescoping identity $\sum_{i=u}^{v-1} (-1)^i = \frac{(-1)^u - (-1)^v}{2}$ (valid for all integers $u \le v$) and $2^2 \equiv -1 \pmod 5$:
   $$3^{-(k-1)} \Sigma(A) \equiv \frac{1 - (-1)^a}{2} + 2 \cdot \frac{(-1)^a - (-1)^b}{2} - \frac{(-1)^b - (-1)^k}{2} \pmod 5.$$
   Since $k$ is odd, $(-1)^k = -1$; substituting this cancels the constant terms:
   $$3^{-(k-1)} \Sigma(A) \equiv \frac{1 - (-1)^a + 2(-1)^a - 2(-1)^b - (-1)^b - 1}{2} = \frac{(-1)^a - 3(-1)^b}{2} \pmod 5.$$
   Evaluating over all four sign pairs $((-1)^a, (-1)^b) \in \{+1, -1\}^2$ gives
   $$(+1, +1) \mapsto -1 \equiv 4, \quad (+1, -1) \mapsto 2, \quad (-1, +1) \mapsto -2 \equiv 3, \quad (-1, -1) \mapsto 1 \pmod 5.$$
   In every case $3^{-(k-1)} \Sigma(A) \not\equiv 0 \pmod 5$, hence $\Sigma(A) \not\equiv 0 \pmod 5$.
3. Suppose $T_d$ has a cycle with odd $k$ and $S = k + 2$, starting at $n_0$ with vector $A$. By the cycle equation, $n_0 \cdot D(k, k+2) = d \cdot \Sigma(A)$.
   - **`d = 1` line:** Since $d = 1$ satisfies $5 \nmid d$, part (1) ($5 \mid D(k, k+2)$) forces $5 \mid \Sigma(A)$, contradicting part (2).
   - **`n_0 > 0` line:** **None.** The proof never uses $n_0 > 0$; part (3) holds for all $n_0 \in \mathbb{Z}$ and all odd $d$ with $5 \nmid d$ (including $d = -1$, i.e. $3n+1$ on negative integers). $\blacksquare$

**Control-set verification (`directions/B/verify_lemma.py`):**
- `lib.collatz.run_against_controls` excludes **0 / 115** control cycles and **0 / 6** trivial repeats `[VERIFIED NUMERICALLY]`.
- Across all 115 controls ($|d| \le 100$), exactly **3** cycles have odd $k$ and $S = k + 2$: $(d, n_0, k, S) = (5, 1, 1, 3)$, $(5, 19, 3, 5)$, and $(5, 23, 3, 5)$. All three have $5 \mid d$ (confirming sharpness of the `d = 1` line; this directly generalizes the worked example in `README.md`).
- Exhaustive formula match verified for all odd $k \le 21$ (946 vectors), exact bitmask DP verified for all odd $k \le 99$, and random sampling verified at $k \in \{51, 101, 501, 1001\}$.

---

## 3. Falsification Tests

| Test | Pre-registered criterion (`directions/B/falsification_criteria.md`) | Script | Result file(s) | Verdict |
|---|---|---|---|---|
| **F1 (Primary — $d = 1$, $k \le 14$)** | If every $(k, S)$ with $6 \le k \le 14$ has all $p \mid D$ hit, single-prime obstructions are dead; if unhit triples exist, apply cardinality filter (F1a) and control-set filter (F1b). | `directions/B/stage1_scan.py`, `directions/B/analyze_results.py` | `directions/B/results_d1_all.csv`, `directions/B/unhit_d1.csv` | **STRUCTURAL SINGLE-PRIME OBSTRUCTIONS DEAD FOR $d=1$:** 16 unhit triples exist for $6 \le k \le 14$ (20 for $k \le 14$), but **0 / 76** with $p \le N_{\text{orb}}(k,S)$ are unhit. All 20 unhit triples have $p > N_{\text{orb}}$ (max $N_{\text{orb}}/p = 0.795$) and fall below independent-orbit Poisson expectation (20 obs vs 26.03 exp). |
| **F2 (Comparison & Controls — $d \in \{1, -1, 5\}$, $k \le 14$)** | Every control cycle $(d, k, S)$ with $p \mid |D|$ and $p \nmid d$ must be `HIT`; compare unhit sets across $d = 1, -1, 5$. | `directions/B/stage1_scan.py`, `directions/B/check_deep.py` | `directions/B/results_dm1_all.csv`, `directions/B/unhit_dm1.csv`, `directions/B/results_d5_all.csv`, `directions/B/unhit_d5.csv`, `directions/B/control_comparison.csv` | **PASSED (0 contradictions across 296 control $(cycle, p)$ pairs).** Found 3 structural small-prime unhit triples in $d = -1$ (`(9,11,5)`, `(11,13,5)`, `(13,15,5)`), proving Lemma B.1; 1 mild Poisson tail in $d = 5$ (`(6,14,101)`, $N_{\text{orb}}/p = 2.15$, 100/101 residues hit). |
| **F3 & F4 (Large $k$ & Adversarial Convergents)** | Test `log2_3_convergents(10)`, `tight_pairs(60, 25)`, and large $k \in \{20, 30, 50, 100\}$; check whether all $p \le 10^6$ are hit for $k \ge 6$. | `directions/B/stage1_scan.py` | `directions/B/results_large_and_adversarial.csv` | **CONFIRMS DEAD END FOR $d=1$:** 93 primes tested across 36 pairs: **89 HIT, 4 UNHIT, 0 inconclusive**. All 4 unhit have $k \le 13$ and $p > N_{\text{orb}}$. **100% HIT** for all tested primes at $k \ge 14$ (including $(17,27), (29,46), (41,65), (53,84), (58,92), k=50, 100$). |
| **Lemma B.1 Verification** | Must exclude 0 control cycles and 0 trivial repeats; must match exact arithmetic on exhaustive/DP/random checks. | `directions/B/verify_lemma.py` | (stdout + deterministic assertions, exit 0) | **PASSED:** 0/115 controls excluded, 0/6 trivial repeats excluded; 100% exact match up to $k = 99$ (DP) and $k = 1001$ (random). |

---

## 4. Proposed `RESULTS.md` Entries

- **Killed:** `[VERIFIED NUMERICALLY up to k = 14 (exhaustive) and k <= 100 (adversarial)]` Single-prime modular obstructions to $D \mid \Sigma$ for $d = 1$: 0 of 76 triples with $p \le N_{\text{orb}}(k,S)$ are unhit for $k \le 14$; all 20 unhit triples have $p > N_{\text{orb}}(k,S)$ (consistent with Poisson orbit counting, 20 observed vs 26.03 expected), and 100% of tested primes $p \le 10^6$ at adversarial/large $k \ge 14$ are hit. $\to$ `directions/B/report.md`
- **Survived (auxiliary / restricted-family):** `[PROVED]` Lemma B.1: for every odd $k \ge 1$ and $S = k + 2$, $5 \mid D(k, k+2)$ while $\Sigma(A) \not\equiv 0 \pmod 5$ for all valid $A$, ruling out odd-$k$, $S = k+2$ cycles for every $d$ with $5 \nmid d$ (including $d = 1$ at $(3,5)$ and infinitely many $d = -1$ negative $3n+1$ pairs, while sharp against three $d = 5$ control cycles). $\to$ `directions/B/report.md`
- **Survived (auxiliary tool):** `[PROVED]` Cyclic-rotation invariance: $2^{e_1}\Sigma(A') = 3\Sigma(A) + D(k,S)$, so $p \mid \Sigma(A)$ is invariant under cyclic shifts for every $p \mid D(k,S)$, reducing independent zero-hit trials to the necklace count $N_{\text{orb}}(k,S)$. $\to$ `directions/B/report.md`

---

## 5. Questions for the Owner Before Stage 2

1. **Close Direction B or pivot to multi-prime / structured-vector modular obstructions?** Single-prime obstructions over *all* valid $A$ vectors are dead for $d = 1$ because $N_{\text{orb}}(k, S)$ grows exponentially ($\approx 2^{1.506 k}$ even at $S = S_{\min}(k)$) and residues equidistribute rapidly mod any $p \le N_{\text{orb}}$. Should we **archive Direction B as a documented dead end** and reallocate effort (e.g. to Direction A or C), or pivot Stage 2 to **joint CRT / full-$D$ obstructions** (or modular obstructions restricted to *low-block $m$-cycles*, where $N_{\text{orb}}$ is only polynomial in $k$, as in Lemma B.1 where $S - k = 2 \implies m \le 2$)?
2. **Low-$m$ / small-$(S - k)$ modular obstructions:** Lemma B.1 worked precisely because $S - k = 2$ restricts $A$ to $m \le 2$ blocks ($\delta_i \in \{0, 1, 2\}$), keeping the residue image mod $5$ bounded independently of $k$. For $d = 1, n_0 > 0$, we must have $S > k \log_2 3$, so $S - k$ grows linearly with $k$, whereas $m$ (number of blocks with $e_i \ge 2$) can remain small. Would you like Stage 2 (or Direction C) to test whether **fixed-$m$ cycles** (e.g. $m$-cycles with bounded $m$) exhibit single-prime or prime-power modular obstructions?
3. **2-adic positivity obstruction ($n_0 \in \mathbb{Z}_2^\times$ vs $n_0 \in \mathbb{Z}_{>0}$):** While there is no local 2-adic obstruction to $n_0 = \Sigma/D \in \mathbb{Z}_2^\times$, a positive integer $n_0$ has a *terminating* 2-adic expansion (all high bits zero), whereas a generic rational $\Sigma/D$ has a periodic 2-adic expansion of period dividing $\operatorname{ord}_D(2)$. Is exploring 2-adic digit/carry constraints on $n_0 \cdot D = \Sigma$ (combining $n_0 > 0$ and $d = 1$ via bit-length / carry-chain bounds) within scope for a Stage 2 pivot, or already too close to the known dead-end territory?
