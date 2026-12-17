// P5.5 — CSES 2168 "Nested Ranges Check" (https://cses.fi/problemset/task/2168)
// For each of n ranges [x, y], decide whether it CONTAINS some other range
// and whether some other range CONTAINS it.  n <= 2*10^5, 1 <= x < y <= 10^9,
// no range appears twice.  Output: two lines of 0/1 in input order.
//
// The comparator is the lesson: range [a,b] contains [c,d] iff a <= c and
// d <= b.  Sort by (start ascending, end DESCENDING).  In that order:
//   - every j after i has start_j >= start_i, and among equal starts the
//     larger end comes first;
//   - i contains some other range  iff  min(end_j over j > i) <= end_i
//     (a SUFFIX minimum of ends);
//   - some range contains i        iff  max(end_j over j < i) >= end_i
//     (a PREFIX maximum of ends) — for j < i with equal start, end_j > end_i
//     by the descending tiebreak, so the prefix max test is exact.
// Two sweeps, two arrays, O(n log n).  The descending-end tiebreak is what
// makes equal-start ranges behave: [2,4] and [2,9] — the wider one comes
// first and contains the narrower, which the prefix-max test sees.
//
// Input:  n, then n lines "x y".
// Output: line 1: for each range, 1 if it contains another else 0.
//         line 2: for each range, 1 if contained by another else 0.
#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    cin >> n;
    struct Range { long long a, b; int id; };
    vector<Range> r(n);
    for (int i = 0; i < n; ++i) {
        cin >> r[i].a >> r[i].b;
        r[i].id = i;
    }

    // (start asc, end desc) — the tiebreak direction is the whole trick.
    sort(r.begin(), r.end(), [](const Range &p, const Range &q) {
        if (p.a != q.a) return p.a < q.a;
        return p.b > q.b;
    });

    vector<int> contains(n, 0), contained(n, 0);

    // Suffix minima of ends: contains[i] = (suffix_min[i+1] <= b_i).
    vector<long long> suf_min(n + 1, LLONG_MAX);
    for (int i = n - 1; i >= 0; --i)
        suf_min[i] = min(suf_min[i + 1], r[i].b);
    for (int i = 0; i < n; ++i)
        if (suf_min[i + 1] <= r[i].b) contains[r[i].id] = 1;

    // Prefix maxima of ends: contained[i] = (prefix_max[i-1] >= b_i).
    long long pref_max = LLONG_MIN;
    for (int i = 0; i < n; ++i) {
        if (pref_max >= r[i].b) contained[r[i].id] = 1;
        pref_max = max(pref_max, r[i].b);
    }

    for (int i = 0; i < n; ++i) cout << contains[i] << " \n"[i == n - 1];
    for (int i = 0; i < n; ++i) cout << contained[i] << " \n"[i == n - 1];
    return 0;
}
