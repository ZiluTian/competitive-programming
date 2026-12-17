// P4.4 — CSES 2182 "Divisor Analysis": the number N is given as a prime
// factorization N = p_1^k_1 * ... * p_n^k_n (n <= 10^5, p_i <= 10^6,
// k_i <= 10^9).  Print, mod 1e9+7: the NUMBER, SUM, and PRODUCT of all
// divisors of N.
//
// From the factorization, all three are products over primes:
//   count = prod (k_i + 1)
//   sum   = prod (p_i^{k_i+1} - 1) / (p_i - 1)        (geometric series)
//
// The PRODUCT is the interesting one.  The exponent of p_i in
// prod_{d | N} d is  d(N) * k_i / 2  (each divisor pairs with N/d; the
// average exponent of p_i across divisors is k_i/2, times d(N) divisors).
// d(N) itself is astronomically large, but Fermat lets us reduce the
// exponent mod p-1 = 1e9+6.  The /2 is the trap: d*k_i/2 mod (p-1) is
// NOT (d mod (p-1))*k_i/2 in general.  The fix is to track
//   dmod = d(N) mod 2*(p-1)
// (one extra bit of parity — 2*(p-1) = 2000000012 still fits in a
// long long), then the exponent is
//   e_i = (dmod * k_i mod 2*(p-1)) / 2,
// which is an exact integer congruent to d*k_i/2 mod (p-1).  Halving
// AFTER reducing mod 2*(p-1) is legal because d*k_i is always even
// (if d(N) is odd then every k_i is even, since d(N) odd <=> all k_i+1
// odd).  Cross-checked against full divisor enumeration on every random
// factorization the stress suite draws (100 per run) and on every
// fixture instance; at k = 10^9 enumeration is impossible, so the
// formula route there rests on that small-scale agreement.
#include <iostream>
#include <vector>
using namespace std;

const long long MOD = 1000000007LL;

long long pw(long long b, long long e) {
    long long r = 1;
    b %= MOD;
    if (b < 0) b += MOD;
    while (e > 0) {
        if (e & 1) r = r * b % MOD;
        b = b * b % MOD;
        e >>= 1;
    }
    return r;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    if (!(cin >> n)) return 0;
    vector<long long> p(n), k(n);
    const long long P2 = 2 * (MOD - 1);   // 2*(p-1) = 2000000012

    long long cnt = 1, dmod = 1, sum = 1;
    for (int i = 0; i < n; i++) {
        cin >> p[i] >> k[i];
        cnt = cnt * ((k[i] + 1) % MOD) % MOD;
        dmod = dmod * ((k[i] + 1) % P2) % P2;
    }
    for (int i = 0; i < n; i++) {
        // geometric series (p^{k+1} - 1)/(p - 1); p-1 < MOD and >= 1, so
        // the inverse exists (MOD is prime and p_i != MOD).
        long long g = (pw(p[i], k[i] + 1) - 1 + MOD) % MOD;
        sum = sum * g % MOD * pw(p[i] - 1, MOD - 2) % MOD;
    }
    long long prod = 1;
    for (int i = 0; i < n; i++) {
        long long R = dmod * (k[i] % P2) % P2;   // = d*k_i mod 2*(p-1); even
        prod = prod * pw(p[i], R / 2) % MOD;     // exponent < p-1
    }
    cout << cnt << ' ' << sum << ' ' << prod << '\n';
}