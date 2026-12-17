// P4.2 — CSES 1082 "Sum of Divisors": sum_{i=1}^n sigma(i) mod 1e9+7,
// with n up to 10^12 — far too big for any O(n) sieve.
//
// Two ideas stack here:
//   1. SWAP THE SUMMATION ORDER.  sum_{i<=n} sigma(i) counts every pair
//      (d, i) with d | i exactly once; grouping by d instead of by i,
//      each d <= n contributes d to every multiple of d up to n, i.e.
//          sum_{i<=n} sigma(i) = sum_{d=1}^n  d * floor(n / d).
//   2. DIVISOR BLOCKS.  floor(n/d) takes only O(sqrt n) distinct values,
//      and d runs in contiguous blocks of constant quotient q = n/l:
//      the block ends at r = n/q.  Per block the inner sum is the
//      arithmetic series l + (l+1) + ... + r = (l+r)(r-l+1)/2.
// O(sqrt n) blocks: 2*10^6 iterations at n = 10^12.
#include <iostream>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    const long long MOD = 1000000007LL;
    const long long INV2 = 500000004LL;   // inverse of 2 mod MOD

    long long n;
    if (!(cin >> n)) return 0;

    long long ans = 0;
    for (long long l = 1; l <= n; ) {
        long long q = n / l;              // quotient of this block
        long long r = n / q;              // largest d with floor(n/d) == q
        // Sum of d over [l, r], mod MOD:  (l+r)(r-l+1)/2.
        // l + r <= 2*10^12 fits in long long; reduce before multiplying.
        long long len = (r - l + 1) % MOD;
        long long mid = (l + r) % MOD;
        long long tri = mid * len % MOD * INV2 % MOD;
        ans = (ans + (q % MOD) * tri) % MOD;
        l = r + 1;
    }
    cout << ans << '\n';
}