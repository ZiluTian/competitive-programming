// REFERENCE COMPONENT — ref_binary_search: a predicate search, pinned.
//
// Chapter 5 §5.3's reference: the half-open-interval binary search applied
// to a pure predicate — "smallest k with k*k >= N" (the ceiling square
// root) — on a fixed list of N values, including the 0/1 corners and a
// 10^18 scale case.  The fixture pins every answer; tests/oracles.py
// recomputes them with Python's math.isqrt.
//
// The loop is the one §5.3 pins down: invariant [lo, hi) with the answer
// always inside; mid rounded DOWN (lo + (hi-lo)/2) so that hi = mid is safe
// (mid < hi always, no infinite loop); the predicate is monotone (true for
// all k >= the answer), so the answer is the FIRST true.
//
// k*k is computed in int64: k <= 2*10^9 here, so k*k <= 4*10^18 < the
// int64 max 9.2*10^18 — no overflow, but the margin is only a factor of 2,
// which is exactly why the search bound is 2*10^9 and not larger.
//
// Input:  (none — the N list is built in).  Output: fixed lines.
#include <bits/stdc++.h>
using namespace std;

// Smallest k >= 0 with k*k >= N, by half-open binary search on [0, LIM].
long long ceil_sqrt(long long N, long long LIM) {
    long long lo = 0, hi = LIM;  // invariant: answer in [lo, hi]; hi feasible
    while (lo < hi) {
        long long mid = lo + (hi - lo) / 2;  // round down: mid < hi
        if (mid * mid >= N)
            hi = mid;          // mid satisfies: answer is mid or left
        else
            lo = mid + 1;      // mid fails: answer is right
    }
    return lo;
}

int main() {
    const long long LIM = 2000000000LL;  // 2*10^9; (2*10^9)^2 = 4*10^18 < int64 max
    // Corners: 0 and 1; perfect squares 9, 16, 10^18; just-above/just-below.
    for (long long N : {0LL, 1LL, 2LL, 3LL, 8LL, 9LL, 10LL, 15LL, 16LL,
                        17LL, 1000000000000000000LL}) {
        long long k = ceil_sqrt(N, LIM);
        // Self-check against the neighbour: k works, k-1 does not (or k==0).
        assert(k * k >= N);
        assert(k == 0 || (k - 1) * (k - 1) < N);
        cout << N << " " << k << "\n";
    }
    return 0;
}
