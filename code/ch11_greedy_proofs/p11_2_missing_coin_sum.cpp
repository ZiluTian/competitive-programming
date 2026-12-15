// P11.2 — Missing Coin Sum (CSES 2183)
// n coins with positive values; find the smallest sum that no subset makes.
//
// Proof (loop invariant + contradiction, §11.3): process coins sorted
// ascending, maintaining the invariant
//     INV: every value in [1..S] is formable by a subset of the coins seen.
// It holds trivially (S = 0). Adding coin c:
//   - if c <= S + 1: the new formable range extends to [1..S + c]
//     (for v in [S+1..S+c], v - c is in [0..S], formable or empty).
//   - if c > S + 1: INV breaks open: any subset containing c is >= c > S+1;
//     any subset not containing c is <= S. So S+1 is unformable, and since
//     [1..S] is fully formable, the answer is exactly S+1.
// The greedy "take every coin that extends the range, stop at the first
// that doesn't" is therefore exact — the stop point is a proof, not a
// heuristic.
#include <algorithm>
#include <iostream>
#include <vector>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    cin >> n;
    vector<long long> x(n);
    for (int i = 0; i < n; ++i) cin >> x[i];

    sort(x.begin(), x.end());

    long long S = 0;                      // [1..S] all formable (INV)
    for (long long c : x) {
        if (c > S + 1) break;             // S+1 is the answer (proof above)
        S += c;
    }
    cout << S + 1 << "\n";
    return 0;
}
