// OP 4.6 — Expected number of fair-coin flips until k consecutive heads
// first appear (1 <= k <= 60).  The answer is an EXACT integer,
//     E = 2^{k+1} - 2,
// and this program builds it the way the derivation does, from the
// state differences:
//   E_j = expected additional flips given a current run of j heads,
//   E_j = 1 + (E_{j+1} + E_0)/2   for j < k,   E_k = 0.
// Subtracting consecutive equations gives E_j - E_{j+1} = 2^{j+1}, and
// summing the differences from j = 0 up to the boundary E_k = 0:
//     E_0 = sum_{j=0}^{k-1} 2^{j+1} = 2^{k+1} - 2.
// For k <= 60 the sum is at most 2^61 - 2 < 2^63 - 1: long long holds
// it exactly, no modular arithmetic anywhere.  (The exact-rational
// linear-system solve and the closed form agree for k = 1..8 — the
// linear solve is the independent derivation; the stress suite then
// checks every drawn k <= 60 against the closed form, whose small-k
// agreement with the linear solve is what licenses it at k = 60.)
#include <iostream>
using namespace std;

int main() {
    long long k;
    if (!(cin >> k)) return 0;
    long long e = 0;
    for (int j = 0; j < k; j++)
        e += 1LL << (j + 1);             // 2^1 + 2^2 + ... + 2^k
    cout << e << '\n';
}