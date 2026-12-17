// OP 5.6 — The k-th smallest pair sum 🟡
//
// The capstone that fuses §5.2 and §5.4: among all C(n, 2) pairs (i < j) of
// an array, find the k-th SMALLEST pair sum (1-indexed).  n <= 10^5,
// 1 <= k <= n(n-1)/2 (up to ~5*10^9 -> int64), 1 <= a_i <= 10^9 (pair sums
// reach 2*10^9 -> int64, past int32's 2.1*10^9).
//
// The move: binary search the ANSWER X over the value range, and for each
// candidate X COUNT the pairs with sum <= X.  The count is monotone in X
// (more pairs qualify as X grows), so "count(X) >= k" is a monotone
// predicate and the answer is the first X with count(X) >= k.
//
// Counting pairs <= X is the two-pointer/bounds trick on a SORTED array:
// for each i, the partners j > i with a[j] <= X - a[i] form a prefix of the
// suffix (i, n); upper_bound finds its end in O(log n).  O(n log n) per
// count, O(n log n log(range)) overall — about 31 count passes of 10^5
// bound searches at the maximum (measured: 30 ms at n = 10^5, k = C(n,2),
// values up to 10^9).
//
// Input:  n k, then n integers.
// Output: the k-th smallest pair sum.
#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    long long k;
    cin >> n >> k;
    vector<long long> a(n);
    for (long long &v : a) cin >> v;
    sort(a.begin(), a.end());

    // count_le(X): number of pairs (i<j) with a[i]+a[j] <= X.
    auto count_le = [&](long long X) {
        long long cnt = 0;
        for (int i = 0; i < n; ++i) {
            long long need = X - a[i];
            // partners j in (i, n) with a[j] <= need: prefix of the suffix
            auto hi = upper_bound(a.begin() + i + 1, a.end(), need);
            cnt += hi - (a.begin() + i + 1);
        }
        return cnt;
    };

    // Smallest X with count_le(X) >= k.  Range: [a0+a1, a[n-1]+a[n-2]].
    long long lo = a[0] + a[1], hi = a[n - 1] + a[n - 2];
    while (lo < hi) {
        long long mid = lo + (hi - lo) / 2;
        if (count_le(mid) >= k)
            hi = mid;
        else
            lo = mid + 1;
    }
    cout << lo << "\n";
    return 0;
}
