// OP 4.3 — Count monotone lattice paths from (0,0) to (n,m) using only
// RIGHT and UP steps that NEVER visit the forbidden cell (fx, fy).
// Constraints: 0 <= n, m <= 10^6, 0 <= fx <= n, 0 <= fy <= m.
//
// One subtraction of inclusion-exclusion: every path either avoids the
// obstacle or passes through it, and paths through a fixed cell split
// independently into "there" and "from there":
//     total   = C(n + m, n)
//     through = C(fx + fy, fx) * C((n - fx) + (m - fy), n - fx)
//     answer  = total - through   (mod 10^9+7)
// The obstacle is inside the grid by constraint, so "through" is always
// a real split — no boundary cases beyond the obstacle sitting ON the
// start or end cell (answer 0 there, which the formula gives for free).
// Factorial table up to n + m <= 2*10^6.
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

    long long n, m, fx, fy;
    if (!(cin >> n >> m >> fx >> fy)) return 0;

    const int MAXN = 2000000;             // n + m <= 2*10^6
    vector<long long> fact(MAXN + 1), invfact(MAXN + 1);
    fact[0] = 1;
    for (int i = 1; i <= MAXN; i++) fact[i] = fact[i - 1] * i % MOD;
    invfact[MAXN] = pw(fact[MAXN], MOD - 2);
    for (int i = MAXN; i >= 1; i--) invfact[i - 1] = invfact[i] * i % MOD;

    auto C = [&](long long N, long long K) -> long long {
        if (K < 0 || K > N) return 0;
        return fact[N] * invfact[K] % MOD * invfact[N - K] % MOD;
    };

    long long total = C(n + m, n);
    long long through =
        C(fx + fy, fx) * C(n - fx + m - fy, n - fx) % MOD;
    cout << (total - through + MOD) % MOD << '\n';
}