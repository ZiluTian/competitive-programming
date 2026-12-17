// OP 1.1 — Pairs under the limit 🟢 (original problem for this book;
// the tour problem of Ch. 1 §1.5, walked start to finish there).
//
// Count the pairs (i < j) with a[i] + a[j] <= X.
//
// Method: sort, then two pointers.  After sorting, the smallest element
// pairs with a PREFIX of the rest: if a[lo] + a[hi] <= X then every
// a[k] with k <= hi satisfies a[lo] + a[k] <= a[lo] + a[hi] <= X, so
// all hi - lo pairs with first element lo are counted at once and lo
// advances; otherwise the largest partner is too big and hi steps down.
// O(n log n) for the sort, O(n) for the scan.  The stress suite
// cross-checks every answer against a literal O(n^2) double loop.
//
// Sizes: 1 <= n <= 2*10^5, 1 <= a[i] <= 10^9, 1 <= X <= 10^9.
// The answer can be C(2*10^5, 2) = 19,999,900,000 — past int32's
// 2,147,483,647 — so the count is long long (Ch. 2 §2.5's accountant's
// rule; the max fixture pins it).  A pair sum is at most 2*10^9, which
// fits int32 with zero margin, but is computed in long long anyway:
// widen when the margin is thin.
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    ll X;
    cin >> n >> X;
    vector<ll> a(n);
    for (int i = 0; i < n; i++) cin >> a[i];
    sort(a.begin(), a.end());
    ll cnt = 0;
    int lo = 0, hi = n - 1;
    while (lo < hi) {
        if (a[lo] + a[hi] <= X) {
            // sorted: a[k] <= a[hi] for all k <= hi, so every pair
            // (lo, lo+1 .. hi) fits — count them all, advance lo
            cnt += hi - lo;
            lo++;
        } else {
            // the largest partner is too big for a[lo]; try one smaller
            hi--;
        }
    }
    cout << cnt << "\n";
    return 0;
}
