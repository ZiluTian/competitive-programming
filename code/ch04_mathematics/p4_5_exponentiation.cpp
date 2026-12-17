// P4.5 — CSES 1095 "Exponentiation": a^b mod 1e9+7 for n <= 2*10^5
// queries, 0 <= a, b <= 10^9, with the problem's convention 0^0 = 1.
//
// Binary exponentiation: write b in binary; a^b is the product of
// a^{2^i} over the set bits.  O(log b) ~ 30 modular multiplications per
// query.  The loop naturally returns 1 when b = 0, which is exactly the
// 0^0 = 1 convention — no special case needed.
#include <iostream>
using namespace std;

const long long MOD = 1000000007LL;

long long pw(long long a, long long b) {
    long long r = 1;
    a %= MOD;
    while (b > 0) {
        if (b & 1) r = r * a % MOD;
        a = a * a % MOD;
        b >>= 1;
    }
    return r;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    if (!(cin >> n)) return 0;
    while (n--) {
        long long a, b;
        cin >> a >> b;
        cout << pw(a, b) << '\n';
    }
}