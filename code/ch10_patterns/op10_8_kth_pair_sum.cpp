// OP 10.8 — K-th Smallest Pair Sum (original, Ch. 10 §10.2 / §10.4)
//
// Binary search on the answer + two-pointer counting.  Given n integers,
// report the k-th smallest value of a_i + a_j over all pairs i < j.
//
// Pattern: the predicate "at least k pairs have sum <= X" is monotone in
// X, so bisect X over [a[0]+a[1], a[n-2]+a[n-1]].  Each test counts pairs
// with sum <= X in O(n) with two pointers on the sorted array (if the
// extreme pair fits, every pair (l, l+1..r) fits — add r-l and advance l;
// otherwise retreat r).  The smallest X passing the test IS the k-th
// smallest pair sum.  O(n log(max sum)).  This is the "bisect + greedy
// check" of Chapter 6 §6.3.2 with a counting check instead of feasibility.
//
// Input:  n k   then n integers (1 <= k <= n(n-1)/2, a_i <= 1e9).
// Output: the k-th smallest pair sum.
#include <algorithm>
#include <iostream>
#include <vector>

using namespace std;

// number of pairs i < j with a[i] + a[j] <= X  (a sorted)
long long count_pairs_le(const vector<long long>& a, long long X) {
    long long cnt = 0;
    int l = 0, r = (int)a.size() - 1;
    while (l < r) {
        if (a[l] + a[r] <= X) {
            cnt += r - l;              // a[l] pairs with every index in (l, r]
            ++l;
        } else {
            --r;                       // a[r] too big even for a[l]
        }
    }
    return cnt;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    long long k;
    cin >> n >> k;
    vector<long long> a(n);
    for (int i = 0; i < n; ++i) cin >> a[i];
    sort(a.begin(), a.end());

    long long lo = a[0] + a[1];
    long long hi = a[n - 2] + a[n - 1];
    while (lo < hi) {                  // smallest X with count_pairs_le(X) >= k
        long long mid = lo + (hi - lo) / 2;
        if (count_pairs_le(a, mid) >= k)
            hi = mid;
        else
            lo = mid + 1;
    }
    cout << lo << '\n';
    return 0;
}