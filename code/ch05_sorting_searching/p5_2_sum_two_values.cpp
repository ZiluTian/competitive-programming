// P5.2 — CSES 1640 "Sum of Two Values" (https://cses.fi/problemset/task/1640)
// Find two positions whose values sum to x, or IMPOSSIBLE.
// n <= 2*10^5, 1 <= x, a_i <= 10^9.  "If there are several solutions, you
// may print any of them" — the judge accepts any valid pair, so the local
// harness checks validity with tests/p5_2_sum_two_values.check.py instead of
// diffing.
//
// Two routes, both O(n log n); this program uses the SORT + BOUNDS route
// because it is the chapter's subject:
//   1. sort (value, original-index) pairs, keeping the original positions;
//   2. for each i, the partner must equal x - a[i]; binary-search the sorted
//      array for that value's [lower_bound, upper_bound) range and pick any
//      index in it that is not i itself.
// The two-pointer route (l=0, r=n-1 moving inward) is equally valid and is
// what OP 5.3's feasibility check uses; here the bounds route shows the
// lookup form of binary search that §5.2 is about.
//
// Input:  n x, then n integers.
// Output: two 1-based positions (any valid pair), or IMPOSSIBLE.
#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    long long x;
    cin >> n >> x;
    vector<pair<long long, int>> v(n);  // (value, 1-based position)
    for (int i = 0; i < n; ++i) {
        long long a;
        cin >> a;
        v[i] = {a, i + 1};
    }

    // Sort by value; keep positions alongside so the answer can report them.
    sort(v.begin(), v.end());

    for (int i = 0; i < n; ++i) {
        long long need = x - v[i].first;
        // Range of sorted entries equal to `need`: [lo, hi).
        auto lo = lower_bound(v.begin(), v.end(), make_pair(need, INT_MIN));
        auto hi = upper_bound(v.begin(), v.end(), make_pair(need, INT_MAX));
        for (auto it = lo; it != hi; ++it) {
            if (it != v.begin() + i) {  // a different POSITION
                cout << v[i].second << " " << it->second << "\n";
                return 0;
            }
        }
    }
    cout << "IMPOSSIBLE\n";
    return 0;
}
