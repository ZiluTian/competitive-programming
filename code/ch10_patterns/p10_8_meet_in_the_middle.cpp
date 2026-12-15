// CSES 1628 "Meet in the Middle" — https://cses.fi/problemset/task/1628
//
// Count subsets of n numbers (n <= 40) whose sum equals x.
// 1 <= x <= 10^9, 1 <= t_i <= 10^9.
//
// Pattern (meet in the middle): 2^40 subsets cannot be enumerated, but
// 2^20 can.  Split the array into two halves; enumerate every subset
// sum of each half (<= 2^20 ~ 10^6 each).  A full subset sums to x iff
// one half contributes s and the other x - s.  Sort the second half's
// sums and, for each sum s of the first half, count occurrences of x - s
// with two binary searches.  O(2^(n/2) * n/2) time — the canonical
// sqrt-of-brute-force jump.  (The empty subset counts: sum 0.)
#include <algorithm>
#include <iostream>
#include <vector>

using namespace std;

// enumerate all subset sums of a[lo..hi) into out
void subset_sums(const vector<long long>& a, int lo, int hi,
                 vector<long long>& out) {
    int cnt = hi - lo;
    out.resize(1 << cnt);
    out[0] = 0;
    for (int mask = 1; mask < (1 << cnt); ++mask) {
        int bit = __builtin_ctz(mask);          // lowest set bit
        out[mask] = out[mask ^ (1 << bit)] + a[lo + bit];
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    long long x;
    cin >> n >> x;
    vector<long long> t(n);
    for (int i = 0; i < n; ++i) cin >> t[i];

    int half = n / 2;
    vector<long long> left, right;
    subset_sums(t, 0, half, left);
    subset_sums(t, half, n, right);
    sort(right.begin(), right.end());

    long long count = 0;
    for (long long s : left) {
        long long need = x - s;
        // number of right-sums equal to need:
        auto lo = lower_bound(right.begin(), right.end(), need);
        auto hi = upper_bound(right.begin(), right.end(), need);
        count += hi - lo;
    }
    cout << count << '\n';
    return 0;
}