// OP 5.1 — First and last occurrence, by hand (no STL bounds) 🟢
//
// The drill every binary-search user should run once: implement the
// half-open-interval loop yourself until the invariant is reflex.  Given a
// SORTED array (duplicates allowed) and q query values, report the 1-based
// FIRST and LAST position of each value, or -1 -1 if absent.
//
// Both answers come from two hand-rolled boundary searches:
//   fb = first index with a[idx] >= x   (hand-rolled lower_bound)
//   ub = first index with a[idx] >  x   (hand-rolled upper_bound)
// If fb == n or a[fb] != x the value is absent; otherwise the occurrences
// are [fb, ub), i.e. 1-based first = fb+1, last = ub.
//
// The invariant written in the comments IS the program: [lo, hi) with the
// answer (the first index satisfying the predicate) always inside, hi
// shrinking monotonically, lo rising monotonically, loop ends when lo == hi.
// tests/oracles.py cross-checks with Python's bisect module.
//
// Input:  n q, then n sorted integers, then q query values.
// Output: q lines "first last" (1-based), or "-1 -1".
#include <bits/stdc++.h>
using namespace std;

// Hand-rolled lower_bound: first index in [lo,hi) with a[idx] >= key.
int first_ge(const vector<long long> &a, long long key) {
    int lo = 0, hi = int(a.size());  // invariant: answer in [lo, hi)
    while (lo < hi) {
        int mid = lo + (hi - lo) / 2;
        if (a[mid] >= key)
            hi = mid;        // mid satisfies: it may be the answer
        else
            lo = mid + 1;    // mid too small: answer is right of it
    }
    return lo;               // lo == hi == first satisfying index (or n)
}

// Hand-rolled upper_bound: first index with a[idx] > key.
int first_gt(const vector<long long> &a, long long key) {
    int lo = 0, hi = int(a.size());
    while (lo < hi) {
        int mid = lo + (hi - lo) / 2;
        if (a[mid] > key)
            hi = mid;
        else
            lo = mid + 1;
    }
    return lo;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, q;
    cin >> n >> q;
    vector<long long> a(n);
    for (long long &v : a) cin >> v;

    while (q--) {
        long long x;
        cin >> x;
        int fb = first_ge(a, x);
        if (fb == n || a[fb] != x) {
            cout << "-1 -1\n";
        } else {
            int ub = first_gt(a, x);
            cout << fb + 1 << " " << ub << "\n";  // last 1-based = ub
        }
    }
    return 0;
}
