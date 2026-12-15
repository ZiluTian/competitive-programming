// OP 10.5 — Range Count Queries (original, Ch. 10 §10.7)
//
// Coordinate compression / sorted value domain.  Given n values (each up
// to 1e9) and q queries [L, R], count how many values fall in each range.
//
// Pattern: the values are huge but few — sort them once, and every query
// becomes two binary searches: upper_bound(R) - lower_bound(L).  This is
// the "compress the value domain to sorted indices" move; the same trick
// powers rank queries and offline sweeps.  O((n + q) log n).
//
// Input:  n q   then n integers, then q lines "L R" (1 <= L <= R <= 1e9).
// Output: q lines, one count per query.
#include <algorithm>
#include <iostream>
#include <vector>

using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, q;
    cin >> n >> q;
    vector<long long> a(n);
    for (int i = 0; i < n; ++i) cin >> a[i];
    sort(a.begin(), a.end());

    string out;
    for (int i = 0; i < q; ++i) {
        long long L, R;
        cin >> L >> R;
        auto lo = lower_bound(a.begin(), a.end(), L);   // first >= L
        auto hi = upper_bound(a.begin(), a.end(), R);   // first >  R
        out += to_string(hi - lo);
        out += '\n';
    }
    cout << out;
    return 0;
}