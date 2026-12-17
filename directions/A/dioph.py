"""Direction A: Diophantine machinery of Simons-de Weger 2010 [SdW10] and Hercher 2023 [H23].

Rigour conventions (README rule 3):
  * delta = log 3 / log 2 is enclosed in an mpmath interval (iv) at a working precision chosen per
    call; every rational used in a decision is an exact Fraction built from an interval endpoint
    on the conservative side.
  * continued-fraction partial quotients a_n are taken only where the CFs of the lower and upper
    endpoints agree, so every a_n, p_n, q_n returned is exact.
  * eps bounds (H23 Thm 21 / Cor 17 / Thm 27) are evaluated in interval arithmetic and the UPPER
    endpoint is used; the smallest denominator in (delta, delta + eps) is computed for the
    enlarged rational interval (delta_lo, delta_hi + eps_hi), which can only make it smaller,
    so the resulting lower bound on K stays valid.
  * K1, J2, K2 (SdW10 Lemmas 14/16) are reported to the paper's precision with mp floats
    (50+ digits); they are upper bounds whose last digits we round up.

Notation as in the papers: K = #odd elements (= our k), L = #even elements, K + L = our S,
m = number of local minima (= our #{e_i >= 2}).
"""
from __future__ import annotations

import math
from fractions import Fraction
from functools import lru_cache

import mpmath
from mpmath import iv, mp, mpf

# ---------------------------------------------------------------- exact helpers


def mpf_to_fraction(x) -> Fraction:
    """Exact conversion of an mpmath binary float (mp or iv endpoint) to a Fraction,
    without re-rounding to the current mp precision."""
    t = x._mpf_ if hasattr(x, "_mpf_") else None
    if t is None:  # iv endpoint (degenerate ivmpf): take its exact lower=upper tuple
        lo, hi = x._mpi_
        assert lo == hi
        t = lo
    sign, man, exp, bc = t
    if man == 0 and exp == 0:
        return Fraction(0)
    v = Fraction(int(man)) * (Fraction(2) ** int(exp))
    return -v if sign else v


def iv_bounds(x) -> tuple[Fraction, Fraction]:
    """Exact rational endpoints of an iv interval."""
    lo, hi = x._mpi_
    return _tuple_to_fraction(lo), _tuple_to_fraction(hi)


def _tuple_to_fraction(t) -> Fraction:
    sign, man, exp, bc = t
    if man == 0:
        if exp != 0:
            raise ValueError("inf/nan endpoint")
        return Fraction(0)
    v = Fraction(int(man)) * (Fraction(2) ** int(exp))
    return -v if sign else v


def delta_interval(dps: int):
    iv.dps = dps
    return iv.log(iv.mpf(3)) / iv.log(iv.mpf(2))


def delta_bounds(dps: int) -> tuple[Fraction, Fraction]:
    lo, hi = iv_bounds(delta_interval(dps))
    # sanity, exact: 2^p vs 3^q for a convergent decides which side it is on
    assert Fraction(19, 12) < lo < hi < Fraction(65, 41), (lo, hi)
    return lo, hi


def cf_of_fraction(x: Fraction, nmax: int) -> list[int]:
    out = []
    for _ in range(nmax):
        a = x.numerator // x.denominator
        out.append(a)
        x -= a
        if x == 0:
            break
        x = 1 / x
    return out


@lru_cache(maxsize=None)
def delta_cf(nterms: int) -> tuple[int, ...]:
    """Exact first nterms partial quotients of delta (common prefix of the CFs of both endpoints)."""
    dps = max(60, int(nterms * 1.25) + 60)
    while True:
        lo, hi = delta_bounds(dps)
        a, b = cf_of_fraction(lo, nterms + 5), cf_of_fraction(hi, nterms + 5)
        common = []
        for x, y in zip(a, b):
            if x != y:
                break
            common.append(x)
        # the last agreeing term may still be unreliable if the next disagree; drop it
        if len(common) - 1 >= nterms:
            return tuple(common[:nterms])
        dps *= 2


def convergents_of(cf) -> list[tuple[int, int]]:
    """[(p_0,q_0), (p_1,q_1), ...] with SdW10 indexing: p_0/q_0 = a_0/1."""
    out = []
    p0, q0, p1, q1 = 1, 0, cf[0], 1
    out.append((p1, q1))
    for a in cf[1:]:
        p0, q0, p1, q1 = p1, q1, a * p1 + p0, a * q1 + q0
        out.append((p1, q1))
    return out


@lru_cache(maxsize=None)
def delta_convergents(nterms: int) -> tuple[tuple[int, int], ...]:
    conv = tuple(convergents_of(delta_cf(nterms)))
    # exact cross-check on the side of each small convergent: p/q > delta <=> 2^p > 3^q
    for n, (p, q) in enumerate(conv[:12]):  # p <= ~10^5: exact powers are cheap
        assert ((1 << p) > 3 ** q) == (n % 2 == 1), (n, p, q)  # SdW10 Lemma 9(d)
    return conv


def simplest_between(a: Fraction, b) -> Fraction:
    """The fraction with the smallest denominator in the OPEN interval (a, b), 0 < a < b
    (b may be None = +infinity).  Continued-fraction descent; the object of H23 Lemma 22."""
    fl = a.numerator // a.denominator
    if b is None or Fraction(fl + 1) < b:
        return Fraction(fl + 1)
    # fl <= a < b <= fl + 1
    if a == fl:
        inner = simplest_between(1 / (b - fl), None)
    else:
        inner = simplest_between(1 / (b - fl), 1 / (a - fl))
    return fl + 1 / inner


def neg_log10(x: Fraction) -> int:
    """An integer >= -log10(x) - 1 for 0 < x < 1 (digit count; no float underflow)."""
    return max(0, len(str(x.denominator)) - len(str(x.numerator)) + 1)


def min_denominator_above_delta(eps_hi: Fraction, dps: int | None = None) -> int:
    """Smallest q such that some p/q lies in (delta, delta + eps) for the enclosure used.
    Valid lower bound for K whenever delta < (K+L)/K < delta + eps."""
    if dps is None:
        dps = max(80, neg_log10(eps_hi) + 60)
    lo, hi = delta_bounds(dps)
    assert hi - lo < eps_hi / 10**10, "precision too low for this eps"
    return simplest_between(lo, hi + eps_hi).denominator


def denominator_lower_bound_cheap(eps_hi: Fraction, T: int, nterms: int = 2000) -> bool:
    """Rigorous cheap test: returns True if NO fraction p/q with q <= T lies in (delta, delta+eps).
    Uses SdW10 Lemma 9(b),(c): for q < q_n, |p - q delta| >= |p_{n-1} - q_{n-1} delta| >
    1/(q_{n-1} + q_n). Pick n with q_{n-1} <= T < q_n; then p/q - delta > 1/(T (q_{n-1}+q_n))."""
    conv = delta_convergents(nterms)
    for n in range(1, len(conv)):
        if conv[n - 1][1] <= T < conv[n][1]:
            return eps_hi <= Fraction(1, T * (conv[n - 1][1] + conv[n][1]))
    raise ValueError("need more CF terms")


# ---------------------------------------------------------------- SdW10 section 4: Lemma 10 / Cor 11


def sdw_lemma10_rows(X0: int, nterms: int = 60) -> list[tuple[int, int, int, int]]:
    """Generalised Crandall (SdW10 Lemma 10): if q_n + q_{n+1} <= log2 * X0 / m then K > q_n.
    Returns rows (n, m_lo, m_hi, q_n): for m_lo <= m <= m_hi the best such n is this n.
    m_max(n) = floor(log2 * X0 / (q_n + q_{n+1})), decided with a rigorous log2 enclosure."""
    conv = delta_convergents(nterms)
    iv.dps = 80
    l2 = iv.log(iv.mpf(2)) * X0
    l2lo, l2hi = iv_bounds(l2)
    mmax = {}
    for n in range(4, len(conv) - 1):  # Lemma 1 in SdW needs n >= 4
        s = conv[n][1] + conv[n + 1][1]
        a, b = math.floor(l2lo / s), math.floor(l2hi / s)
        assert a == b, "floor not decided"
        mmax[n] = a
    rows = []
    prev_hi = 0
    for n in sorted(mmax, reverse=True):
        hi = mmax[n]
        if hi > prev_hi:
            rows.append((n, prev_hi + 1, hi, conv[n][1]))
            prev_hi = hi
    return rows


def lemma10_K_lower(m: int, X0: int, nterms: int = 60) -> int:
    """Largest q_n with q_n + q_{n+1} <= log2*X0/m (SdW10 Lemma 10): K > q_n."""
    for n, lo, hi, q in sdw_lemma10_rows(X0, nterms):
        if lo <= m <= hi:
            return q
    raise ValueError(m)


# ---------------------------------------------------------------- SdW10 section 3, 5, 6: c_m, K1, J2, K2

LN2 = None


def _setmp(dps=60):
    mp.dps = dps


def sdw_b(X0: int):
    _setmp()
    d = mp.log(3) / mp.log(2)
    return (1 + mpf(1) / X0) / mpf(2) ** (1 / d)


def sdw_cm(m: int, X0: int):
    """c_m from SdW10 Lemma 7 proof: x0^{-D} < (1+1/X0)^m b^{delta/(delta-1) (D - m)} 2^{-K},
    D = (delta^m - 1)/(delta - 1); so c_m = (1+1/X0)^{m/D} b^{delta/(delta-1) (1 - m/D)}."""
    _setmp()
    d = mp.log(3) / mp.log(2)
    D = (d ** m - 1) / (d - 1)
    b = sdw_b(X0)
    return (1 + mpf(1) / X0) ** (m / D) * b ** (d / (d - 1) * (1 - m / D))


def _largest_root(g, x_start):
    """Largest root of g (g -> -inf as x -> inf, g > 0 somewhere at/below x_start)."""
    lo = mpf(x_start)
    assert g(lo) > 0, "start point not on positive side"
    hi = lo * 2
    while g(hi) > 0:
        lo, hi = hi, hi * 2
    for _ in range(400):
        mid = (lo + hi) / 2
        if g(mid) > 0:
            lo = mid
        else:
            hi = mid
    return hi


def sdw_K1(m: int, X0: int):
    """Largest x with exp(-13.3 (0.46057 + log x)) = m c_m 2^{-x (delta-1)/(delta^m - 1)}.
    The constants 13.3 and 0.46057 are SdW10 Lemma 12 (from Rhin 1987) -- quoted, not re-derived."""
    _setmp()
    d = mp.log(3) / mp.log(2)
    D = (d ** m - 1) / (d - 1)
    lmc = mp.log(m * sdw_cm(m, X0))
    # log RHS - log LHS ; positive for moderate x, negative for huge x
    g = lambda x: lmc - x * mp.log(2) / D + mpf("13.3") * (mpf("0.46057") + mp.log(x))
    return _largest_root(g, 2)


def sdw_J2K2(m: int, X0: int, C):
    """Largest x with m c_m 2^{-x/D} = log2 / (C x).  C = 2 -> J2(m);  C = A(m)+2 -> K2(m)."""
    _setmp()
    d = mp.log(3) / mp.log(2)
    D = (d ** m - 1) / (d - 1)
    lmc = mp.log(m * sdw_cm(m, X0))
    g = lambda x: lmc - x * mp.log(2) / D - mp.log(mp.log(2) / (C * x))
    return _largest_root(g, 1)


def sdw_nA(m: int, X0: int, nterms: int = 700) -> tuple[int, int]:
    """n(m) = index of the smallest 'champion' n (even, a_n > a_k for all even k < n) with
    K1(m) < q_{n-1};  A(m) = max{a_0, a_2, ..., a_{n(m)-2}}  (SdW10 section 6.2)."""
    cf = delta_cf(nterms)
    conv = delta_convergents(nterms)
    K1 = sdw_K1(m, X0)
    best = -1
    for n in range(0, nterms, 2):
        if cf[n] > best:  # n is a champion
            if n >= 2 and K1 < conv[n - 1][1]:
                A = max(cf[k] for k in range(0, n - 1, 2))
                return n, A
            best = cf[n]
    raise ValueError("need more CF terms")


def sdw_K2(m: int, X0: int):
    n, A = sdw_nA(m, X0)
    return sdw_J2K2(m, X0, A + 2)


# ---------------------------------------------------------------- H23 Theorem 21 / Cor 17 / Thm 27


def h23_m2_admissible(m: int, m2: int, K: int, X0: int) -> bool:
    """Premise of H23 Thm 21:  m2 <= m  and  (delta^m2 - 1)/(delta - 1) * log(162/97 X0)/log 2
    <= (m2/m) K.  Decided in interval arithmetic (must hold for the whole enclosure)."""
    if not (1 <= m2 <= m):
        return False
    iv.dps = 60
    d = iv.log(iv.mpf(3)) / iv.log(iv.mpf(2))
    lhs = (d ** m2 - 1) / (d - 1) * iv.log(iv.mpf(162) / 97 * X0) / iv.log(iv.mpf(2))
    rhs = iv.mpf(m2) / m * K
    return bool(lhs.b <= rhs.a)


def h23_eps_thm21(m: int, m2: int, K: int, X0: int, dps: int = 60, first_scale=1):
    """Upper bound eps with (K+L)/K < delta + eps (H23 Thm 21 incl. its two special cases),
    as an iv interval.  m2 = 0 means Corollary 17."""
    iv.dps = dps
    d = iv.log(iv.mpf(3)) / iv.log(iv.mpf(2))
    l2 = iv.log(iv.mpf(2))
    pref = 1 / (K * 3 * l2)
    if m2 == 0:
        return pref * iv.mpf(97) / 54 * m / X0 * first_scale
    v = iv.mpf(m2) / m * K * (d - 1) / (d ** m2 - 1)
    tail = 3 / (iv.mpf(2) ** v - 1) + 3 * (m2 - 1) / (iv.mpf(2) ** v - 1) ** d
    if m2 == m:
        first = iv.mpf(0)
    elif m2 == m - 1:
        first = iv.mpf(3) / X0
    else:
        first = (97 * (m - m2) + 73) / (54 * iv.mpf(X0))
    # first_scale != 1 is ONLY for the sensitivity study in obstacle.md (a hypothetical better
    # constant in H23 Thm 14); every claimed result uses first_scale = 1.
    return pref * (first * first_scale + tail)


def h23_largest_m2(m: int, K: int, X0: int) -> int:
    """Largest admissible m2 (0 if none).  The premise LHS/m2 = (delta^m2 - 1)/((delta-1) m2) *
    log2(162/97 X0) is strictly increasing in m2 and the RHS/m2 = K/m is constant, so the admissible
    m2 form an initial segment 1..M: binary search, then confirm M and M+1 directly."""
    lo, hi = 0, m  # invariant: lo admissible (or 0), hi+1 not admissible or > m
    if not h23_m2_admissible(m, 1, K, X0):
        return 0
    lo = 1
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if h23_m2_admissible(m, mid, K, X0):
            lo = mid
        else:
            hi = mid - 1
    assert h23_m2_admissible(m, lo, K, X0) and (lo == m or not h23_m2_admissible(m, lo + 1, K, X0))
    return lo


def h23_step(m: int, K: int, X0: int, choose: str = "largest", first_scale=1):
    """One step of the H23 Thm 23 bootstrap.  choose='largest': largest admissible m2 (as printed
    in H23);  'best': the admissible m2 (incl. 0 = Cor 17) that minimises eps.  Returns
    (m2, eps_hi as Fraction, new K lower bound)."""
    if choose == "largest":
        m2 = h23_largest_m2(m, K, X0)
        e = h23_eps_thm21(m, m2, K, X0, first_scale=first_scale)
    else:
        cands = [0] + list(range(1, h23_largest_m2(m, K, X0) + 1))
        es = [(iv_bounds(h23_eps_thm21(m, x, K, X0, first_scale=first_scale))[1], x) for x in cands]
        _, m2 = min(es)
        e = h23_eps_thm21(m, m2, K, X0, first_scale=first_scale)
    eps_hi = iv_bounds(e)[1]
    return m2, eps_hi


def h23_chain(m: int, K0: int, X0: int, K_target=None, choose: str = "largest", max_iter: int = 60,
              big_eps_digits: int = 1500, first_scale=1):
    """Iterate H23 Thm 21 + Lemma 22 from the lower bound K >= K0.
    Stops when K stops growing or exceeds K_target (an upper bound on K for m-cycles).
    Returns list of dicts, one per step; the last has 'contradiction': True if K > K_target."""
    out = []
    K = K0
    for _ in range(max_iter):
        m2, eps_hi = h23_step(m, K, X0, choose, first_scale)
        digits = neg_log10(eps_hi)
        row = {"m2": m2, "eps_hi": eps_hi, "K_in": K}
        if K_target is not None and digits > big_eps_digits:
            # eps astronomically small: use the cheap rigorous test against the target directly
            ok = denominator_lower_bound_cheap(eps_hi, int(K_target) + 1)
            row.update(K_out=None, beats_target_cheap=ok, contradiction=ok)
            out.append(row)
            return out
        q = min_denominator_above_delta(eps_hi)
        row["K_out"] = q
        out.append(row)
        if K_target is not None and q > K_target:
            row["contradiction"] = True
            return out
        if q <= K:
            row["contradiction"] = False
            return out
        K = q
    return out


def eps_eliahou(X0) -> Fraction:
    """Eliahou-type bound used in H23 Remark 28: (K+L)/K < delta + 1/(3 log2 X0)."""
    iv.dps = 60
    return iv_bounds(1 / (3 * iv.log(iv.mpf(2)) * X0))[1]


def eps_thm27(X0) -> Fraction:
    """H23 Thm 27: (K+L)/K < delta + (1/(3 log 2)) (3/4) / X0."""
    iv.dps = 60
    return iv_bounds(iv.mpf(3) / 4 / (3 * iv.log(iv.mpf(2)) * X0))[1]


def fractions_between(a: Fraction, b: Fraction, T: int) -> list[Fraction]:
    """All reduced fractions p/q in the open interval (a, b) with q <= T (Stern-Brocot split:
    the simplest fraction s of (a, b) has the smallest denominator, every other one lies in
    (a, s) or (s, b))."""
    s = simplest_between(a, b)
    if s.denominator > T:
        return []
    return fractions_between(a, s, T) + [s] + fractions_between(s, b, T)


def h23_candidates(m: int, X0: int, K_low: int, K_up: int, eps_at_low: Fraction):
    """Every (K, L) with K_low <= K <= K_up that survives H23 Thm 21 for an m-cycle:
    (K+L)/K in (delta, delta + eps(m, K)).  eps is decreasing in K, so first collect all reduced
    p/q in (delta, delta + eps(K_low)) with q <= K_up, then test each multiple K = j q against the
    eps evaluated AT that K (best admissible m2)."""
    lo, hi = delta_bounds(max(80, neg_log10(eps_at_low) + 60))
    out = []
    for fr in fractions_between(lo, hi + eps_at_low, K_up):
        q0 = fr.denominator
        for j in range(max(1, -(-K_low // q0)), K_up // q0 + 1):
            K = j * q0
            m2, eps = h23_step(m, K, X0, "best")
            if fr - hi >= eps:  # surely fr >= delta + eps(K): excluded. Otherwise keep (conservative)
                continue
            out.append(dict(K=K, L=j * fr.numerator - K, m2=m2))
    return out


# ---------------------------------------------------------------- formatting helpers


def sig_down(x, digits: int) -> str:
    """x rounded DOWN to `digits` significant digits, as 'd.ddd e N'."""
    return _sig(x, digits, "down")


def sig_up(x, digits: int) -> str:
    return _sig(x, digits, "up")


def sig_near(x, digits: int) -> str:
    return _sig(x, digits, "near")


def _sig(x, digits, mode):
    mp.dps = 80
    x = mpf(x) if not isinstance(x, Fraction) else mpf(x.numerator) / x.denominator
    if x == 0:
        return "0"
    e = int(mp.floor(mp.log10(x)))
    scaled = x / mpf(10) ** (e - digits + 1)
    if mode == "down":
        n = int(mp.floor(scaled))
    elif mode == "up":
        n = int(mp.ceil(scaled))
    else:
        n = int(mp.nint(scaled))
    if n >= 10 ** digits:
        n //= 10
        e += 1
    s = str(n)
    return f"{s[0]}.{s[1:]}e{e}" if digits > 1 else f"{s}e{e}"
