/* Find cycles of T_d(m) = (3m+d)/2^{v2(3m+d)} on positive odd integers,
 * for every odd d with |d| <= DMAX and gcd(d,3) = 1, from all starts m0 < N.
 *
 * Negative cycles of 3n+d are positive cycles of 3n-d, so signed d with m > 0 covers both signs.
 * Every positive orbit with min element < N is found exactly (the start equal to the min returns
 * to itself without dropping below it). If an orbit runs MAXSTEP steps without dropping below m0,
 * Brent's algorithm locates the cycle it entered (possibly with min >= N) and reports it too.
 *
 * Output lines: d m_min k S   (k = number of odd elements, S = total halvings)
 * Usage: find_cycles DMAX N   (duplicates possible; dedupe downstream) */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
typedef __int128 i128;
static long D;
static int step(i128 *x, long *v) {           /* returns 0 if orbit leaves m > 0 */
    i128 y = 3 * (*x) + D;
    if (y <= 0) return 0;
    int c = __builtin_ctzll((unsigned long long)(y & 0xFFFFFFFFFFFFFFFFULL));
    if ((y & 0xFFFFFFFFFFFFFFFFULL) == 0) { c = 0; while ((y & 1) == 0) { y >>= 1; c++; } }
    else y >>= c;
    *x = y; *v = c; return 1;
}
static void print_u128(i128 x) { char b[64]; int i = 63; b[i] = 0; do { b[--i] = '0' + (int)(x % 10); x /= 10; } while (x); fputs(b + i, stdout); }
static void report_cycle_from(i128 x) {       /* x is on a cycle */
    i128 mn = x, y = x; long k = 0, S = 0, v;
    do { step(&y, &v); k++; S += v; if (y < mn) mn = y; } while (y != x);
    printf("%ld ", D); print_u128(mn); printf(" %ld %ld\n", k, S);
}
int main(int argc, char **argv) {
    long dmax = atol(argv[1]); long long N = atoll(argv[2]);
    const long MAXSTEP = 20000; const i128 LIMIT = (i128)1 << 120;
    long overflow = 0;
    for (D = -dmax; D <= dmax; D++) {
        if (D % 2 == 0 || D % 3 == 0) continue;
        for (long long m0 = 1; m0 < N; m0 += 2) {
            if (m0 % 3 == 0) continue;
            i128 x = m0; long k = 0, S = 0, v, n = 0;
            int done = 0;
            while (n < MAXSTEP) {
                if (!step(&x, &v)) { done = 1; break; }
                k++; S += v; n++;
                if (x == m0) { printf("%ld %lld %ld %ld\n", D, m0, k, S); done = 1; break; }
                if (x < m0) { done = 1; break; }
                if (x > LIMIT) { overflow++; fprintf(stderr, "overflow d=%ld m0=%lld\n", D, m0); done = 1; break; }
            }
            if (!done) {                       /* Brent: find the cycle this orbit entered */
                i128 tort = x, hare = x; long power = 1, lam = 1, ok = 1;
                if (!step(&hare, &v)) ok = 0;
                while (ok && tort != hare) {
                    if (power == lam) { tort = hare; power *= 2; lam = 0; }
                    if (!step(&hare, &v) || hare > LIMIT) { ok = 0; break; }
                    lam++;
                    if (power > (1L << 26)) { ok = 0; break; }
                }
                if (ok) report_cycle_from(hare); else { overflow++; fprintf(stderr, "unresolved d=%ld m0=%lld\n", D, m0); }
            }
        }
    }
    fprintf(stderr, "overflow/unresolved: %ld\n", overflow);
    return 0;
}
