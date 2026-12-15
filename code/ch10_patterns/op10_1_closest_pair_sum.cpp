// OP 10.1 — Closest Pair Sum (original, Ch. 10 §10.2)
//
// Two pointers on a sorted array.  Given n >= 2 integers and a target t,
// find the pair (i < j) whose sum is closest to t; report the smallest
// absolute difference |a_i + a_j - t|.
//
// Pattern: sort, then converge two pointers from the ends.  If the current
// sum is below t, only advancing the left pointer can raise it; if above,
// only retreating the right can lower it — so the walk never skips the
// optimal pair.  O(n log n) for the sort, O(n) for the walk.
//
// Input:  n t   then n integers (|a_i|, |t| <= 1e9).
// Output: the minimum |sum - t|.
#include <algorithm>
#include <climits>
#include <cstdlib>
#include <iostream>
#include <vector>

using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    long long t;
    cin >> n >> t;
    vector<long long> a(n);
    for (int i = 0; i < n; ++i) cin >> a[i];
    sort(a.begin(), a.end());

    long long best = LLONG_MAX;
    int l = 0, r = n - 1;
    while (l < r) {
        long long s = a[l] + a[r];
        long long d = llabs(s - t);
        if (d < best) best = d;
        if (s == t) { best = 0; break; }   // perfect hit, cannot do better
        if (s < t) ++l;                    // need a bigger sum
        else --r;                          // need a smaller sum
    }
    cout << best << '\n';
    return 0;
}