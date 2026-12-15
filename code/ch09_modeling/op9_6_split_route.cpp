// OP 9.6 — Split the Delivery Route (original, Ch. 9 §9.2 / §9.4)
//
// A courier must drive a sequence of legs a_1..a_n (n <= 2*10^5,
// a_i <= 10^4) and hand the route to exactly k drivers in sequence
// (1 <= k <= n), each driving one contiguous non-empty block of legs.
// Minimize the largest total any single driver has to drive.  Report
// that smallest possible maximum.
//
// Modeling move (monotone predicate -> bisect the answer): "can we
// split into at most k parts with every part <= X?" is monotone in X
// (larger X is never harder), and the greedy "fill each part until the
// next leg would overflow" computes the minimum number of parts for a
// given X in O(n).  Bisect X over [max a_i, sum a_i]: O(n log sum).
// (This is the "binary search + greedy check" that Chapter 6 §6.3.2
// pointed at; Chapter 10 names it as a pattern.)
#include <iostream>
#include <vector>

using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, k;
    cin >> n >> k;
    vector<long long> a(n);
    long long lo = 0, hi = 0;
    for (int i = 0; i < n; ++i) {
        cin >> a[i];
        lo = max(lo, a[i]);
        hi += a[i];
    }

    auto feasible = [&](long long cap) {
        long long parts = 1, cur = 0;
        for (int i = 0; i < n; ++i) {
            if (cur + a[i] > cap) {
                ++parts;
                cur = a[i];
            } else {
                cur += a[i];
            }
        }
        return parts <= k;  // fewer parts can always be split further up to n
    };

    while (lo < hi) {
        long long mid = lo + (hi - lo) / 2;
        if (feasible(mid)) hi = mid;
        else lo = mid + 1;
    }
    cout << lo << '\n';
    return 0;
}