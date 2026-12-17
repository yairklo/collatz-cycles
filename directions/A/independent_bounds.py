"""Independent, straight-line recomputation (plain mpmath, 120 digits, no shared code) of the
numbers the Stage-2 exclusion rests on: lambda, the envelope e_2, e_3, e_92, the range of the
global minimum n_1 and the bound on l_92.  Uses the simplified inequalities with explicit slack
(eta <= 1e-40 is absorbed by subtracting 1e-30 from every lower bound).
Run: python3 directions/A/independent_bounds.py
"""
from mpmath import mp, mpf, log, exp

mp.dps = 120
K = 205632218873398596256
L = 120287136981023372109
m = 92
dl = log(3) / log(2)
lam = (K + L) * log(2) - K * log(3)
c = 1 / (dl - 1)                     # eta ignored, compensated by slack below
G = lambda r: (dl**r - 1) / (dl - 1)
print("lambda           =", mp.nstr(lam, 25))
# envelope with x_1 <= X1 (positions before j are bounded by the chain from x_1)
def env(j, X1):
    A = sum(c + (X1 - c) * dl**(i - 1) for i in range(1, j))
    return c + (K - A - (m - j + 1) * c) / G(m - j + 1) - mpf(10)**-30
X1_crude = log(1 / (exp(lam / m) - 1) + 1, 2)          # SdW Cor 5 type bound
print("X1 crude (Cor 5)  =", mp.nstr(X1_crude, 12))
print("e2, e3 (crude X1) =", mp.nstr(env(2, X1_crude), 12), mp.nstr(env(3, X1_crude), 12))
# case split: if x_1 >= y then lambda <= log(1+1/n) + sum_{j>=2} log(1 + 1/max(n, 2^{e_j}-1))
def feasible(y, X1):
    n = 2**y - 1
    s = log(1 + 1 / n)
    for j in range(2, m + 1):
        ej = env(j, X1)
        s += log(1 + 1 / max(n, 2**ej - 1 if ej > 0 else n))
    return s >= lam
X1 = X1_crude
for _ in range(6):
    lo_, hi_ = mpf(72), X1
    for _ in range(120):
        mid = (lo_ + hi_) / 2
        if feasible(mid, X1):
            lo_ = mid
        else:
            hi_ = mid
    X1 = hi_
print("x_1 upper bound   =", mp.nstr(X1, 15), " n_1 <=", mp.nstr(2**X1 - 1, 25))
e92 = env(92, X1)
print("e_92              =", mp.nstr(e92, 15))
lm = e92 - X1 - 1
print("l_92 >=           ", mp.nstr(lm, 15))
n1_lo = (1 - exp(lam) * mpf(2)**(-lm)) / (exp(lam) - 1)
print("n_1 >=            ", mp.nstr(n1_lo, 25), " log2 =", mp.nstr(log(n1_lo, 2), 15))
print("e2, e3 (final X1) =", mp.nstr(env(2, X1), 15), mp.nstr(env(3, X1), 15))
print("max x_2 = delta x_1max - 1 =", mp.nstr(dl * X1 - 1, 12), " (< e_3 - ? see report)")
