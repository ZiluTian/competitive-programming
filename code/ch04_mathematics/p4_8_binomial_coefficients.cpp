// P4.8 — CSES 1079 "Binomial Coefficients": C(a, b) mod 1e9+7 for
// n <= 10^5 queries, 0 <= b <= a <= 10^6.
//
// Precompute factorials and INVERSE factorials up to 10^6 once:
//     fact[i]     = i!            mod MOD
//     invfact[i]  = (i!)^{-1}     mod MOD   (Fermat: fact[MAX]^(MOD-2),
//                                            then walk downward: invfact[i-1]
//                                            = invfact[i] * i)
// Each query is then three multiplications:
//     C(a, b) = fact[a] * invfact[b] * invfact[a-b].
// The downward invfact recurrence is the standard O(1)-per-entry trick:
// it avoids 10^6 modular exponentiations.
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

    const int MAXN = 1000000;             // constraint: a <= 10^6
    vector<long long> fact(MAXN + 1), invfact(MAXN + 1);
    fact[0] = 1;
    for (int i = 1; i <= MAXN; i++) fact[i] = fact[i - 1] * i % MOD;
    invfact[MAXN] = pw(fact[MAXN], MOD - 2);
    for (int i = MAXN; i >= 1; i--) invfact[i - 1] = invfact[i] * i % MOD;

    int n;
    if (!(cin >> n)) return 0;
    while (n--) {
        long long a, b;
        cin >> a >> b;
        cout << fact[a] * invfact[b] % MOD * invfact[a - b] % MOD << '\n';
    }
}