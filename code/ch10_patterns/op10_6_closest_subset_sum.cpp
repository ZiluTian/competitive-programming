// OP 10.6 — Closest Subset Sum (original, Ch. 10 §10.5)
//
// Meet in the middle, optimization flavor.  Given n <= 40 positive
// integers and a target x, find the subset whose sum is closest to x and
// report the smallest |sum - x| (the empty subset, sum 0, is allowed).
//
// Pattern: same split-and-enumerate as CSES 1628 (which COUNTS exact-sum
// subsets); here the glue is different — sort the second half's sums and,
// for each sum s of the first half, binary-search the value closest to
// x - s (checking both neighbors).  Decision -> count -> optimize is the
// natural progression of one technique.  O(2^(n/2) * n).
//
// Input:  n x   then n positive integers (sum <= 4e10, use long long).
// Output: the minimum |subset sum - x|.
#include <algorithm>
#include <climits>
#include <cstdlib>
#include <iostream>
#include <vector>

using namespace std;

void subset_sums(const vector<long long>& a, int lo, int hi,
                 vector<long long>& out) {
    int cnt = hi - lo;
    out.resize(1 << cnt);
    out[0] = 0;
    for (int mask = 1; mask < (1 << cnt); ++mask) {
        int bit = __builtin_ctz(mask);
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

    long long best = LLONG_MAX;
    for (long long s : left) {
        long long need = x - s;
        // closest right-sum to `need`: the first >= need, and the one before
        auto it = lower_bound(right.begin(), right.end(), need);
        if (it != right.end())
            best = min(best, llabs(*it - need));
        if (it != right.begin())
            best = min(best, llabs(*prev(it) - need));
    }
    cout << best << '\n';
    return 0;
}