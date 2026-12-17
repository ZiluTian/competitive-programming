// OP 5.2 — Counting a value range with the STL bounds family 🟢
//
// The library counterpart of OP 5.1: given a SORTED array and q queries
// [L, R], count how many elements lie in [L, R].  The whole answer is two
// bounds:
//     count = upper_bound(R) - lower_bound(L)
// because lower_bound(L) is the first index >= L and upper_bound(R) is the
// first index > R; everything between lies in [L, R].  equal_range(x) is
// the pair (lower_bound(x), upper_bound(x)) in one call — the same two
// iterators, packaged.
//
// This is the shape behind P5.2's partner lookup and behind every "how many
// keys fall in this window" problem: sort once, answer each query in
// O(log n) with two binary searches.
//
// Input:  n q, then n sorted integers, then q lines "L R".
// Output: q lines — the count of elements in [L, R] for each query.
#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, q;
    cin >> n >> q;
    vector<long long> a(n);
    for (long long &v : a) cin >> v;

    while (q--) {
        long long L, R;
        cin >> L >> R;
        auto lo = lower_bound(a.begin(), a.end(), L);  // first >= L
        auto hi = upper_bound(a.begin(), a.end(), R);  // first > R
        cout << (hi - lo) << "\n";
    }
    return 0;
}
