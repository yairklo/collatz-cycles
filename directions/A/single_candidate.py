"""Stage 2: exclusion of a single (K, L) for m-cycles of the Terras map
C_d(n) = n/2 (n even), (3n+d)/2 (n odd), d > 0 odd, on positive integers.  Method M of
falsification_stage2.md.  d-generic so the same code can be run on the control cycles.

Block structure (H23 Def. 6 / SdW10 section 2.1, general d): local minima n_1..n_m (odd), run of
k_i o-steps then l_i e-steps:
    n_i + d = a_i 2^{k_i}  (a_i odd),   a_i 3^{k_i} - d = 2^{l_i} n_{i+1}.          (chain eq.)
Exact block identity (proved in report.md, Lemma S1):
    2^{K+L} / 3^K = prod_i (n_{i+1} + d) / (n_{i+1} + d 2^{-l_i}),
    i.e.  lambda := (K+L) log 2 - K log 3 = sum_i tau_i,
          tau_i := log((n_i + d)/(n_i + d 2^{-l_{i-1}})) in (0, log(1 + d/n_i)).      (Id)
Budget (Lemma S2): k_i <= x_i := log2(n_i + d)  and  x_{i+1} <= delta x_i - 1 + eta,
    eta = log2(1 + 2d (n_i+d)^{-delta}).                                             (B)
Envelope (Lemma S3): with n_1 the GLOBAL minimum and x_1 <= X1, for 2 <= j <= m
    x_j >= e_j := c + (K - A_j - (m-j+1) c) / G_{m-j+1},   G_r = (delta^r - 1)/(delta - 1),
    c = (1 - eta_max)/(delta - 1),  A_j = sum_{i<j} [c + max(0, X1 - c) delta^{i-1}].
Window (Lemma S4): for a first-block shape (k_1, l_1) the residue of n_1 mod 2^{k_1+l_1+1} is
fixed and n_2 is affine in n_1; tau_1 + tau_2 is decreasing in n_1, and
    lambda - R_max <= tau_1 + tau_2 <= lambda,  R_max = sum_{j>=3} d/(2^{e_j} - d),
so n_1 lies in an explicit interval.  Every integer there is followed exactly (verify()).

All decisions use mpmath interval arithmetic (iv) on exact integers / rationals, with the
conservative endpoint; integers are exact Python ints.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

from mpmath import iv, mpf

DPS = 90


def _ldexp1(e: int):
    from mpmath import ldexp
    return ldexp(mpf(1), e)  # exact: mantissa 1, exponent e (mpmath exponents are unbounded ints)


def v2(x: int) -> int:
    return (x & -x).bit_length() - 1


def ivlog2(x):
    return iv.log(x) / iv.log(iv.mpf(2))


def lo(x):
    return iv.mpf(x).a


def hi(x):
    return iv.mpf(x).b


@dataclass
class Problem:
    d: int
    K: int
    L: int
    m: int
    lam: object = None          # iv interval; default (K+L) log 2 - K log 3
    max_depth: int | None = None  # blocks to follow in verify(); default m (full cycle)
    max_bits: int = 1 << 22     # stop following when numbers exceed this many bits
    log: list = field(default_factory=list)
    e_override: dict | None = None  # C3 only: {position j: lower bound for x_j} (virtual minima)
    budget: bool = True             # C3 only: False switches the budget envelope off (e_j = 0)

    def __post_init__(self):
        iv.dps = DPS
        assert self.d > 0 and self.d % 2 == 1
        self.delta = iv.log(iv.mpf(3)) / iv.log(iv.mpf(2))
        if self.lam is None:
            self.lam = (self.K + self.L) * iv.log(iv.mpf(2)) - self.K * iv.log(iv.mpf(3))
        assert lo(self.lam) > 0, "need 2^{K+L} > 3^K (n_0 > 0, d > 0)"
        if self.max_depth is None:
            self.max_depth = self.m

    @staticmethod
    def pow2neg(e: int):
        """Exact 2^{-e} as an mpmath number (arbitrary exponent range; no rounding to 0)."""
        return iv.mpf(_ldexp1(-e))

    # ------------------------------------------------------------ bounds on x_1 and envelope
    def G(self, r):
        return (self.delta ** r - 1) / (self.delta - 1) if r > 0 else iv.mpf(0)

    def envelope(self, X1, xlo_all):
        """Lower bounds e[j] (1-based, j = 2..m) for x_j; e[1] unused. X1: upper bound for x_1;
        xlo_all: lower bound for every x_i (used only to bound eta)."""
        d, m, K = self.d, self.m, self.K
        eta = ivlog2(1 + 2 * d * iv.mpf(2) ** (-self.delta * xlo_all))
        c = (1 - eta) / (self.delta - 1)
        e = [None, None]
        if not self.budget:
            return e + [0] * (m - 1), (1 - eta) / (self.delta - 1)
        A = iv.mpf(0)
        for j in range(2, m + 1):
            A = A + c + iv.mpf(max(0, hi(X1 - c))) * self.delta ** (j - 2)  # adds U1(j-1)
            r = m - j + 1
            val = c + (K - A - r * c) / self.G(r)
            e.append(max(lo(val), 0))  # conservative: lower endpoint; x_j >= 0 anyway
        return e, c

    def nj_lower(self, e, j, n1_lo):
        """Lower bound for the minimum at position j >= 2: n_j >= n_1 (global min) and
        n_j + d >= 2^{e_j} (envelope)."""
        b = iv.mpf(n1_lo)
        if e[j]:
            b2 = iv.mpf(2) ** iv.mpf(e[j]) - self.d
            if lo(b2) > hi(b):
                b = iv.mpf(lo(b2))
        return b

    def tail_bound(self, e, n1_lo, start):
        """Upper bound for sum_{j=start}^{m} tau_j  (tau_j <= log(1 + d/n_j))."""
        t = iv.mpf(0)
        for j in range(start, self.m + 1):
            t = t + iv.log(1 + self.d / self.nj_lower(e, j, n1_lo))
        return t

    def x1_bounds(self, iters=60):
        """Iterate (Id) + envelope to a fixed point. Returns (n1_lo, n1_hi, X1, e, l_m_lo).
        Upper bound: if x_1 >= y then every minimum is >= 2^y - d, so
        lambda = sum tau_j <= sum_j log(1 + d / max(2^y - d, 2^{e_j} - d)); the smallest y for
        which this is < lambda is an upper bound for x_1 (feasibility is monotone in y)."""
        d, m = self.d, self.m
        lam = self.lam
        n1_hi = int(hi(d / (iv.exp(lam / m) - 1))) + 1  # SdW10 Cor 5 type start
        n1_lo = max(1, int(lo(d * (1 - iv.exp(lam) / 2) / (iv.exp(lam) - 1))))
        lm_lo = 1
        e = None
        for _ in range(iters):
            X1 = ivlog2(iv.mpf(n1_hi) + d)
            xlo_all = lo(ivlog2(iv.mpf(n1_lo) + d))
            e, c = self.envelope(X1, xlo_all)
            if self.e_override:
                for j, v in self.e_override.items():
                    e[j] = max(e[j] or 0, v)
            if m >= 2 and e[m]:
                num = iv.mpf(2) ** iv.mpf(e[m]) - iv.mpf(d) / 2
                if lo(num / n1_hi) >= 1:
                    lm_lo = max(lm_lo, int(math.floor(lo(ivlog2(num / n1_hi)))))
            q = self.pow2neg(lm_lo)
            new_lo = max(n1_lo, int(lo(d * (1 - iv.exp(lam) * q) / (iv.exp(lam) - 1))))

            def infeasible(y):  # assume x_1 >= y (so n_1 >= 2^y - d >= new_lo)
                nl = max(new_lo, int(lo(iv.mpf(2) ** iv.mpf(y))) - d)
                s = iv.log(1 + d / iv.mpf(nl)) + self.tail_bound(e, nl, 2)
                return hi(s) < lo(lam)
            ylo, yhi = lo(ivlog2(iv.mpf(new_lo) + d)), hi(X1)
            new_hi = n1_hi
            if infeasible(ylo):
                new_hi = new_lo  # nothing feasible at all
            elif infeasible(yhi):
                for _ in range(200):
                    mid = (ylo + yhi) / 2
                    if infeasible(mid):
                        yhi = mid
                    else:
                        ylo = mid
                new_hi = min(n1_hi, int(hi(iv.mpf(2) ** iv.mpf(yhi))) - d + 1)
            if new_hi == n1_hi and new_lo == n1_lo:
                break
            n1_hi, n1_lo = new_hi, new_lo
        X1 = ivlog2(iv.mpf(n1_hi) + d)
        if self.e_override:
            for j, v in self.e_override.items():
                e[j] = max(e[j] or 0, v)
        return n1_lo, n1_hi, X1, e, lm_lo

    # ------------------------------------------------------------ shapes and windows
    def residue(self, k1, l1):
        """n_1 mod 2^{k1+l1+1} for an exact first block (k1 o-steps, then exactly l1 e-steps)."""
        d = self.d
        M = 1 << (l1 + 1)
        # need a odd with v2(a 3^k1 - d) = l1 exactly: a = d 3^{-k1} + 2^{l1} (mod 2^{l1+1})
        inv3 = pow(3, -k1, M)
        a0 = (d * inv3 + (1 << l1)) % M
        assert a0 % 2 == 1 and v2(a0 * 3**k1 - d) == l1
        return (a0 * (1 << k1) - d) % (1 << (k1 + l1 + 1)), 1 << (k1 + l1 + 1)

    def taus(self, n1, k1, l1, lm_lo):
        """Interval enclosures of tau_1 (l_m unknown >= lm_lo) and tau_2 for real/int n1."""
        d = self.d
        n = iv.mpf(n1)
        t1_hi = iv.log(1 + d / n)
        q = self.pow2neg(lm_lo)
        t1_lo = iv.log((n + d) / (n + d * q))
        n2 = ((n + d) * iv.mpf(3) ** k1 / iv.mpf(2) ** k1 - d) / iv.mpf(2) ** l1
        t2 = iv.log((n2 + d) / (n2 + d * iv.mpf(2) ** (-l1)))
        return iv.mpf([lo(t1_lo), hi(t1_hi)]), t2, n2

    def window(self, k1, l1, n1_lo, n1_hi, lm_lo, R_max):
        """Integer interval [a, b] containing every n_1 in [n1_lo, n1_hi] with this first-block
        shape that can satisfy lambda - R_max <= tau_1 + tau_2 <= lambda."""
        lam = self.lam

        def f_lo(n):  # lower enclosure of tau1+tau2 at n
            t1, t2, _ = self.taus(n, k1, l1, lm_lo)
            return lo(t1 + t2)

        def f_hi(n):
            t1, t2, _ = self.taus(n, k1, l1, lm_lo)
            return hi(t1 + t2)
        # tau1 + tau2 decreasing in n.  Need f(n) <= lam_hi  -> n >= a ;  f(n) >= lam_lo - R_max -> n <= b
        lam_hi = hi(lam)
        lam_lo_R = lo(lam - R_max)
        # a: smallest n with f_lo(n) <= lam_hi
        if f_lo(n1_hi) > lam_hi:
            return None
        a, b_ = n1_lo, n1_hi
        if f_lo(a) > lam_hi:
            lo_, hi_ = a, n1_hi  # f_lo(lo_) > lam_hi >= f_lo(hi_)
            while hi_ - lo_ > 1:
                mid = (lo_ + hi_) // 2
                if f_lo(mid) > lam_hi:
                    lo_ = mid
                else:
                    hi_ = mid
            a = hi_
        # b: largest n with f_hi(n) >= lam_lo_R
        if f_hi(a) < lam_lo_R:
            return None
        if f_hi(b_) < lam_lo_R:
            lo_, hi_ = a, b_  # f_hi(lo_) >= target > f_hi(hi_)
            while hi_ - lo_ > 1:
                mid = (lo_ + hi_) // 2
                if f_hi(mid) >= lam_lo_R:
                    lo_ = mid
                else:
                    hi_ = mid
            b_ = lo_
        return max(n1_lo, a - 2), min(n1_hi, b_ + 2)  # integer safety margin

    # ------------------------------------------------------------ exact verification
    def blocks_from(self, n1, nblocks):
        """Exact blocks (n_i, k_i, l_i) from n1, until nblocks done, the start is re-reached, or
        numbers exceed max_bits."""
        d = self.d
        out = []
        n = n1
        for _ in range(nblocks):
            k = v2(n + d)
            a = (n + d) >> k
            y = a * 3**k - d
            l = v2(y)
            out.append((n, k, l))
            n = y >> l
            if n == n1 or n.bit_length() > self.max_bits:
                break
        return out, n

    def suffix_tails(self, e, n1_lo):
        """suf[j] = upper bound for sum_{i=j}^{m} tau_i, valid for every n_1 >= n1_lo."""
        suf = [iv.mpf(0)] * (self.m + 4)
        for j in range(self.m, 1, -1):
            suf[j] = suf[j + 1] + iv.log(1 + self.d / self.nj_lower(e, j, n1_lo))
        return suf

    def verify(self, n1, e, lm_lo, suf=None):
        """Follow n1 exactly. Returns ('cycle', info) if n1 is the global minimum of a cycle with
        exactly this (K, L, m); ('discard', reason) if a rigorous test fails; ('survive', depth)
        if all checks pass up to max_depth / max_bits."""
        d, m, lam = self.d, self.m, self.lam
        bl, nxt = self.blocks_from(n1, self.max_depth)
        Ks = Ls = 0
        P = iv.mpf(0)  # sum of tau_2..tau_J (exact l known); tau_1 handled via interval
        for j, (n, k, l) in enumerate(bl, start=1):
            if n < n1:
                return "discard", f"block {j}: element below n_1 (n_1 not the global minimum)"
            if j >= 2 and e[j] is not None and hi(ivlog2(iv.mpf(n) + d)) < e[j]:
                return "discard", f"block {j}: x_j below envelope e_j"
            Ks += k
            Ls += l
            if j > m or Ks > self.K or Ls > self.L:
                return "discard", f"block {j}: exceeds m, K or L"
            if j >= 2:
                lprev = bl[j - 2][2]
                P = P + iv.log((iv.mpf(n) + d) / (iv.mpf(n) + d * iv.mpf(2) ** (-lprev)))
            # (Id) check with remaining minima bounded by the envelope
            R = suf[j + 1] if suf is not None else self.tail_bound(e, n1, j + 1)
            t1_lo = iv.log((iv.mpf(n1) + d) / (iv.mpf(n1) + d * self.pow2neg(lm_lo)))
            t1_hi = iv.log(1 + iv.mpf(d) / n1)
            if lo(t1_lo + P) > hi(lam):
                return "discard", f"block {j}: partial sum of (Id) exceeds lambda"
            if hi(t1_hi + P + R) < lo(lam):
                return "discard", f"block {j}: (Id) cannot reach lambda with remaining minima"
        if nxt == n1:
            mb = len(bl)
            if m % mb == 0 and Ks * (m // mb) == self.K and Ls * (m // mb) == self.L:
                return "cycle", dict(n1=n1, m=mb, K=Ks, L=Ls, repetitions=m // mb)
            return "discard", f"closed cycle with (m, K, L) = ({len(bl)}, {Ks}, {Ls}) != target"
        return "survive", len(bl)

    # ------------------------------------------------------------ driver
    def run(self, max_candidates=10**9, shape_filter=None, report_every=0):
        n1_lo, n1_hi, X1, e, lm_lo = self.x1_bounds()
        m, d = self.m, self.d
        info = dict(n1_lo=n1_lo, n1_hi=n1_hi, log2_n1_lo=math.log2(n1_lo), log2_n1_hi=math.log2(n1_hi),
                    lm_lo=lm_lo, e2=e[2] if m >= 2 else None, e3=e[3] if m >= 3 else None)
        # remainder bound after tau_1 + tau_2
        suf = self.suffix_tails(e, n1_lo)
        R2 = suf[3]
        info["R_max_after_2"] = float(hi(R2))
        kmax = int(math.floor(hi(X1)))
        n_shapes = n_windows = n_cand = 0
        outcomes = {"cycle": [], "survive": [], "discard": {}}
        for k1 in range(1, kmax + 1):
            l1 = 0
            while True:
                l1 += 1
                if m == 1:
                    break
                # n_2 >= n_1 (global minimum) and x_2 >= e_2: n_2 ~ (n_1+d)(3/2)^k1 / 2^l1
                n2_max = ((n1_hi + d) * 3**k1 >> k1) >> l1
                if n2_max < n1_lo or (e[2] and n2_max + d < 2 ** max(0, int(e[2]))):
                    break
                if shape_filter and not shape_filter(k1, l1):
                    continue
                n_shapes += 1
                w = self.window(k1, l1, n1_lo, n1_hi, lm_lo, R2)
                if w is None:
                    continue
                a, b = w
                r, M = self.residue(k1, l1)
                first = a + ((r - a) % M)
                if first > b:
                    continue
                n_windows += 1
                cnt = (b - first) // M + 1
                n_cand += cnt
                if n_cand > max_candidates:
                    info.update(status="INCONCLUSIVE: too many candidates", n_shapes=n_shapes)
                    return info, outcomes
                for n1 in range(first, b + 1, M):
                    st, x = self.verify(n1, e, lm_lo, suf)
                    if st == "discard":
                        key = x.split(":")[1].strip() if ":" in x else x
                        outcomes["discard"][key] = outcomes["discard"].get(key, 0) + 1
                    else:
                        outcomes[st].append((n1, x))
            if m == 1:
                # single block: tau = log((n+d)/(n+d 2^{-l})) = lambda for some l; brute force small n
                pass
        if m == 1:
            for n1 in range(max(1, n1_lo - 2), n1_hi + 3):
                if n1 % 2 == 1:
                    st, x = self.verify(n1, e, lm_lo, suf)
                    n_cand += 1
                    if st != "discard":
                        outcomes[st].append((n1, x))
        info.update(n_shapes=n_shapes, n_windows=n_windows, n_candidates=n_cand,
                    n_cycle=len(outcomes["cycle"]), n_survive=len(outcomes["survive"]))
        return info, outcomes
