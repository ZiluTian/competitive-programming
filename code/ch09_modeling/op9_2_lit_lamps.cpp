// OP 9.2 — Lit Lamps (original, Ch. 9 §9.3)
//
// n lamps stand in a row, numbered 1..n, all off.  For each i = 1..n
// you press switch i, which toggles every lamp whose number is a
// multiple of i.  After all n presses, how many lamps are on?
// (1 <= n <= 10^9 — simulating the presses is O(n log n) harmonic and
// fits, but the modeling answer is instant.)
//
// Modeling move (small cases -> conjecture -> parity proof): lamp j is
// toggled once per divisor of j, so it is ON iff j has an odd number of
// divisors iff j is a perfect square.  Answer: floor(sqrt(n)).
// (Divisors pair d <-> j/d except when d = j/d — the square root —
// which is exactly when the count is odd.)
#include <iostream>
#include <cmath>

using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    long long n;
    cin >> n;
    long long r = (long long)sqrtl((long double)n);
    while (r > 0 && r * r > n) --r;          // guard float rounding
    while ((r + 1) * (r + 1) <= n) ++r;
    cout << r << '\n';
    return 0;
}