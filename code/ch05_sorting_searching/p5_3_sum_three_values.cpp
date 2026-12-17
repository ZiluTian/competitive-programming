// P5.3 — CSES 1641 "Sum of Three Values" (https://cses.fi/problemset/task/1641)
// Find three distinct positions whose values sum to x, or IMPOSSIBLE.
// n <= 5000, 1 <= x, a_i <= 10^9.  Any valid triple is accepted; the local
// harness checks validity with tests/p5_3_sum_three_values.check.py.
//
// The reduction is the chapter's pattern one level up: fix the FIRST element,
// then the remaining "find two summing to a target" is P5.2's two-pointer
// search on the sorted suffix.  O(n^2) total — at most n^2 = 2.5*10^7
// steps for n = 5000, comfortably inside the limit.  (The hash-set variant of P5.2 would also
// work here; two pointers is chosen because it needs no hash and keeps the
// indices visible.)
//
// Input:  n x, then n integers.
// Output: three 1-based positions (any valid triple), or IMPOSSIBLE.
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
    sort(v.begin(), v.end());

    for (int i = 0; i < n; ++i) {
        long long need2 = x - v[i].first;
        // Two pointers over the suffix (i+1 .. n-1) for a pair summing to
        // need2.  l moves up when the pair is too small, r down when too big;
        // they never cross i because the search range starts at i+1.
        int l = i + 1, r = n - 1;
        while (l < r) {
            long long s = v[l].first + v[r].first;
            if (s == need2) {
                cout << v[i].second << " " << v[l].second << " "
                     << v[r].second << "\n";
                return 0;
            }
            if (s < need2)
                ++l;
            else
                --r;
        }
    }
    cout << "IMPOSSIBLE\n";
    return 0;
}
