// OP 5.4 — Minimum shipping capacity: minimize the maximum 🟡
//
// The MINIMIZE-THE-MAXIMUM mirror of OP 5.3 (§5.4).  n packages with weights
// w_i must be shipped IN ORDER over at most D days; each day's total weight
// must not exceed the capacity C.  Find the smallest C that works.
// 1 <= n <= 2*10^5, 1 <= D <= 2*10^5, 1 <= w_i <= 10^9 (sum <= 2*10^14).
//
// Predicate: "can all packages ship in <= D days with capacity C?" —
// monotone INCREASING in C (bigger capacity never hurts), so feasible C's
// are a suffix and the answer is the FIRST feasible C.  Feasibility is a
// greedy day count: walk the packages in order, accumulate into the current
// day, open a new day whenever the next package would overflow.
//
// Two boundary facts set the search range:
//   - C < max(w_i) is infeasible (one package alone overflows);
//   - C = sum(w_i) is feasible whenever D >= n (and D >= n is required for
//     ANY solution, since each day carries a positive-weight prefix).
// If D >= n the answer is exactly max(w_i): give each package its own day.
//
// Input:  n D, then n weights (in shipping order).
// Output: the minimal capacity C.
#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, D;
    cin >> n >> D;
    vector<long long> w(n);
    long long lo = 0, hi = 0;
    for (int i = 0; i < n; ++i) {
        cin >> w[i];
        lo = max(lo, w[i]);
        hi += w[i];
    }
    if (D >= n) {  // every package can have its own day
        cout << lo << "\n";
        return 0;
    }

    // feasible(C): greedy day count <= D ?
    auto feasible = [&](long long C) {
        long long days = 1, cur = 0;
        for (long long v : w) {
            if (cur + v > C) {
                ++days;
                cur = v;
                if (days > D) return false;
            } else {
                cur += v;
            }
        }
        return days <= D;
    };

    // First feasible C: half-open [lo, hi), hi always feasible.
    while (lo < hi) {
        long long mid = lo + (hi - lo) / 2;
        if (feasible(mid))
            hi = mid;
        else
            lo = mid + 1;
    }
    cout << lo << "\n";
    return 0;
}
