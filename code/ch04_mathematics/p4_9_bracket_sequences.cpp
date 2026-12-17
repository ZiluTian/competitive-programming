// P4.9 — CSES 2064 "Bracket Sequences I": count balanced bracket
// sequences of length n (1 <= n <= 10^6) mod 1e9+7.
//
// Odd n has no balanced sequence (pairs cannot split evenly) -> 0.
// For even n the count is the Catalan number C_{n/2}, and the cleanest
// derivation is REFLECTION: among all C(n, n/2) sequences with n/2 open
// and n/2 close brackets, the invalid ones are in bijection with the
// sequences having n/2 + 1 opens and n/2 - 1 closes (reflect the path
// at its first touch of the line "opens = closes - 1"; the reflected
// prefix flips the endpoint from -1 to +1, so the image ends two higher
// than 0).  By symmetry C(n, n/2+1) = C(n, n/2-1), so the count is the
// same either way:
//     answer = C(n, n/2) - C(n, n/2 + 1)   (mod 10^9+7).
// Same factorial/inverse-factorial table as P4.8.
#include <iostream>
#include <vector>
using namespace std;

const long long MOD = 1000000007LL;

long long pw(long long b, long long e) {
    long long r = 1;
    b %= MOD;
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

    const int MAXN = 1000000;
    vector<long long> fact(MAXN + 1), invfact(MAXN + 1);
    fact[0] = 1;
    for (int i = 1; i <= MAXN; i++) fact[i] = fact[i - 1] * i % MOD;
    invfact[MAXN] = pw(fact[MAXN], MOD - 2);
    for (int i = MAXN; i >= 1; i--) invfact[i - 1] = invfact[i] * i % MOD;

    auto C = [&](long long N, long long K) -> long long {
        if (K < 0 || K > N) return 0;
        return fact[N] * invfact[K] % MOD * invfact[N - K] % MOD;
    };

    long long n;
    if (!(cin >> n)) return 0;
    if (n % 2 != 0) {
        cout << 0 << '\n';
        return 0;
    }
    cout << (C(n, n / 2) - C(n, n / 2 + 1) + MOD) % MOD << '\n';
}