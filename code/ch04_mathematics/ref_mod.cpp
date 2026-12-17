// REF — The modular-arithmetic toolbox (reference component for
// Ch. 4 §4.5).  Every operation a contest modulus problem needs, with
// the overflow and inverse discipline that makes each one safe:
//
//   pw(a, b)        binary exponentiation, O(log b)
//   mulmod(a, b, m) (a*b) mod m for m up to ~9*10^18 via __int128 —
//                   plain long long multiplication overflows once
//                   a*b > 9.2*10^18, and the overflow is SILENT
//   inv_fermat(a, p)  a^{p-2} mod p — prime modulus only
//   inv_ext(a, m)     extended Euclid — any m with gcd(a, m) = 1
//   comb(a, b)        fact[a] * invfact[b] * invfact[a-b]
//
// The demo pins the toolbox on values checkable by hand or by an
// independent oracle (tests/oracles.py recomputes every line):
//   pow 2^10, 0^0 (the problem convention), 3^0, 123^123
//   fermat 2^100 mod 101 (101 prime -> 1)
//   mulmod (4*10^9)^2 mod (10^18+7) — the product overflows int64
//   inv 3 mod 10^9+7, inv 6 mod 35, inv 2 mod 4 (no inverse -> -1)
//   comb C(5,3), C(8,1), C(9,5), C(100,50)
#include <iostream>
#include <vector>
using namespace std;

const long long MOD = 1000000007LL;

long long pw(long long a, long long e, long long m = MOD) {
    long long r = 1 % m;
    a %= m;
    if (a < 0) a += m;
    while (e > 0) {
        if (e & 1) r = r * a % m;
        a = a * a % m;
        e >>= 1;
    }
    return r;
}

// (a*b) mod m for a, b < m <= ~9*10^18: __int128 holds the product.
long long mulmod(long long a, long long b, long long m) {
    return (long long)((__int128)a * b % m);
}

// a^{-1} mod m via extended Euclid; -1 when gcd(a, m) != 1.
long long inv_ext(long long a, long long m) {
    long long old_r = a, r = m, old_s = 1, s = 0;
    while (r != 0) {
        long long q = old_r / r;
        long long t = old_r - q * r;
        old_r = r;
        r = t;
        t = old_s - q * s;
        old_s = s;
        s = t;
    }
    if (old_r != 1) return -1;
    return (old_s % m + m) % m;
}

// a^{-1} mod p = a^{p-2} mod p (Fermat's little theorem); prime p only,
// and a not divisible by p.  The demo below shows it agreeing with
// inv_ext on an invertible input — two routes, one answer.
long long inv_fermat(long long a, long long p) {
    return pw(a, p - 2, p);
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    cout << "pow 2^10 mod 1000000007 = " << pw(2, 10) << '\n';
    cout << "pow 0^0 mod 1000000007 = " << pw(0, 0) << '\n';
    cout << "pow 3^0 mod 1000000007 = " << pw(3, 0) << '\n';
    cout << "pow 123^123 mod 1000000007 = " << pw(123, 123) << '\n';
    cout << "fermat 2^100 mod 101 = " << pw(2, 100, 101) << '\n';
    cout << "mulmod (4*10^9)^2 mod (10^18+7) = "
         << mulmod(4000000000LL, 4000000000LL, 1000000000000000007LL)
         << '\n';
    cout << "inv 3 mod 1000000007 = " << inv_ext(3, MOD) << '\n';
    cout << "inv 6 mod 35 = " << inv_ext(6, 35) << '\n';
    cout << "inv 2 mod 4 = " << inv_ext(2, 4) << '\n';
    cout << "fermat inv 3 mod 1000000007 = " << inv_fermat(3, MOD) << '\n';

    // factorial / inverse-factorial table, C(100, 50)
    const int MAXN = 100;
    vector<long long> fact(MAXN + 1), invfact(MAXN + 1);
    fact[0] = 1;
    for (int i = 1; i <= MAXN; i++) fact[i] = fact[i - 1] * i % MOD;
    invfact[MAXN] = pw(fact[MAXN], MOD - 2);
    for (int i = MAXN; i >= 1; i--) invfact[i - 1] = invfact[i] * i % MOD;
    auto C = [&](int a, int b) {
        if (b < 0 || b > a) return 0LL;
        return fact[a] * invfact[b] % MOD * invfact[a - b] % MOD;
    };
    cout << "comb C(5,3) = " << C(5, 3) << '\n';
    cout << "comb C(8,1) = " << C(8, 1) << '\n';
    cout << "comb C(9,5) = " << C(9, 5) << '\n';
    cout << "comb C(100,50) mod 1000000007 = " << C(100, 50) << '\n';
}