// P5.1 — CSES 1621 "Distinct Numbers" (https://cses.fi/problemset/task/1621)
// Count the distinct values among n integers.  n <= 2*10^5, 1 <= x_i <= 10^9.
//
// The whole lesson is in one line: after sorting, distinct values are exactly
// the positions where a[i] != a[i-1].  Sorting costs O(n log n) and turns
// "are these equal?" (a hash-set lookup) into "is the neighbour equal?" (an
// adjacent compare) — the cheapest possible test.  A std::set would also
// work (O(n log n) with worse constants); the point of the chapter is that
// the SORT is the reusable move.
//
// Input:  n, then n integers.
// Output: one integer — the number of distinct values.
#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    cin >> n;
    vector<int> a(n);
    for (int &v : a) cin >> v;

    sort(a.begin(), a.end());

    // Every position whose value differs from its left neighbour starts a
    // new run; position 0 always starts one.
    int distinct = 1;
    for (int i = 1; i < n; ++i)
        if (a[i] != a[i - 1]) ++distinct;

    cout << distinct << "\n";
    return 0;
}
