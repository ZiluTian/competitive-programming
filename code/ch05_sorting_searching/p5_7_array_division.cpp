// P5.7 — CSES 1085 "Array Division" (https://cses.fi/problemset/task/1085)
// Divide an array of n positive integers into k contiguous subarrays so that
// the MAXIMUM subarray sum is as small as possible; print that maximum.
// n <= 2*10^5, 1 <= k <= n, 1 <= x_i <= 10^9  (sum <= 2*10^14 -> int64).
//
// THE book's binary-search-on-the-answer flagship.  Two observations:
//
//   1. MONOTONE PREDICATE.  "Can the array be split into at most k parts
//      with every part's sum <= C?" is monotone in C: if C works, every
//      larger C works (the same split is still valid).  So the feasible C's
//      are a suffix of the number line and the answer is the first feasible
//      C — exactly the shape §5.3 teaches.
//
//   2. THE FEASIBILITY CHECK IS GREEDY.  For a fixed C, fill each part with
//      as many elements as fit; counting parts greedily is optimal because
//      every x_i >= 1 (adding an element never decreases a part's sum, so
//      taking the longest possible prefix can only help the next part).
//      If the greedy needs more than k parts, C is infeasible.
//
// Search range: [max(x_i), sum(x_i)] — below max(x_i) even one element
// overflows C; at sum(x_i) one part holds everything.  int64 everywhere:
// the sum reaches 2*10^14, five orders of magnitude past int32.
//
// Input:  n k, then n integers.
// Output: the minimal achievable maximum subarray sum.
#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    long long k;
    cin >> n >> k;
    vector<long long> a(n);
    long long lo = 0, hi = 0;
    for (int i = 0; i < n; ++i) {
        cin >> a[i];
        lo = max(lo, a[i]);   // C can never go below the largest element
        hi += a[i];           // ... and one part holding everything suffices
    }

    // feasible(C): greedy part count <= k ?
    auto feasible = [&](long long C) {
        long long parts = 1, cur = 0;
        for (long long v : a) {
            if (cur + v > C) {  // start a new part
                ++parts;
                cur = v;
                if (parts > k) return false;
            } else {
                cur += v;
            }
        }
        return parts <= k;
    };

    // First feasible C in [lo, hi]: half-open invariant [lo, hi), the form
    // §5.3 pins down.  hi starts infeasible-free (hi is always feasible);
    // lo is the first candidate.
    while (lo < hi) {
        long long mid = lo + (hi - lo) / 2;  // overflow-safe midpoint
        if (feasible(mid))
            hi = mid;          // mid works: answer is mid or left of it
        else
            lo = mid + 1;      // mid fails: answer is right of it
    }
    cout << lo << "\n";
    return 0;
}
