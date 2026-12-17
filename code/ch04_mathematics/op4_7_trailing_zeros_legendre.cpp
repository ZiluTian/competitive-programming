// OP 4.7 — Legendre's formula: the exponent of a prime p in n! is
//     v_p(n!) = floor(n/p) + floor(n/p^2) + floor(n/p^3) + ...
// (count multiples of p, then add the extra factor of the multiples of
// p^2, etc.).  Constraints: 1 <= n <= 10^18, p prime <= 10^9.
// O(log_p n) terms.  The overflow-safe power loop: stop multiplying
// once p^i would exceed n — the guard `pw > n / p` tests that without
// ever forming the overflowing product.  (Classic CSES 1618 "Trailing
// Zeros" is the p = 5 case; see §4.11.)
#include <iostream>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    long long n, p;
    if (!(cin >> n >> p)) return 0;

    long long e = 0, pw = p;
    while (pw <= n) {
        e += n / pw;
        if (pw > n / p) break;           // pw * p would exceed n
        pw *= p;
    }
    cout << e << '\n';
}