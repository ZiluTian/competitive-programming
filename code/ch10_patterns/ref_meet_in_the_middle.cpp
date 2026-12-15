// REFERENCE — Meet in the middle (Ch. 10 §10.5 template)
//
// The split-and-enumerate template, demonstrated on the DECISION version of
// subset sum: is there a subset of n <= 40 numbers summing to exactly x?
// (CSES 1628 counts the subsets; OP 10.6 optimizes "closest to x" — this
// is the simplest of the three, the template underneath.)
//
// 2^40 is too many, but 2^20 is not: enumerate every subset sum of each
// half, sort one half, and for each sum of the other half binary-search its
// complement.  O(2^(n/2) * n).  Subset sums are built with the
// lowest-set-bit recurrence out[mask] = out[mask ^ bit] + a[bit].
#include <algorithm>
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

    for (long long s : left) {
        if (binary_search(right.begin(), right.end(), x - s)) {
            cout << "YES\n";
            return 0;
        }
    }
    cout << "NO\n";
    return 0;
}