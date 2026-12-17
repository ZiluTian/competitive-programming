// P5.4 — CSES 1642 "Sum of Four Values" (https://cses.fi/problemset/task/1642)
// Find four distinct positions whose values sum to x, or IMPOSSIBLE.
// n <= 1000, 1 <= x, a_i <= 10^9.  Any valid quadruple is accepted; the local
// harness checks validity with tests/p5_4_sum_four_values.check.py.
//
// The pair-sum table is the chapter's "trade a loop for a structure" move
// (Chapter 4's thesis, here in arrays): build EVERY pair's sum once —
// O(n^2) = 5*10^5 pairs — into a hash map from sum to the pairs achieving
// it.  Then for each candidate pair (k, l), the other two must sum to
// x - a_k - a_l; one hash lookup finds them.  O(n^2) expected time.
//
// Why a VECTOR of pairs per sum, not one: the stored pair may share an index
// with (k, l), and positions must be distinct.  Scanning the sum's bucket for
// the first DISJOINT pair is always correct (if any quadruple exists, the
// complementary pair is in the bucket), at the cost of a slow worst case on
// adversarial all-equal inputs; n <= 1000 keeps even that harmless.  The
// stress suite cross-checks against O(n^4) enumeration.
//
// Input:  n x, then n integers.
// Output: four 1-based positions (any valid quadruple), or IMPOSSIBLE.
#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    long long x;
    cin >> n >> x;
    vector<long long> a(n + 1);  // 1-based values
    for (int i = 1; i <= n; ++i) cin >> a[i];

    // bucket[sum] = all pairs (i, j), i < j, with a[i] + a[j] == sum.
    unordered_map<long long, vector<pair<int, int>>> bucket;
    bucket.reserve(n * (n - 1) / 2 * 2);
    for (int i = 1; i <= n; ++i)
        for (int j = i + 1; j <= n; ++j)
            bucket[a[i] + a[j]].push_back({i, j});

    for (int k = 1; k <= n; ++k) {
        for (int l = k + 1; l <= n; ++l) {
            long long need = x - a[k] - a[l];
            auto it = bucket.find(need);
            if (it == bucket.end()) continue;
            for (auto [i, j] : it->second) {
                if (i != k && i != l && j != k && j != l) {
                    cout << k << " " << l << " " << i << " " << j << "\n";
                    return 0;
                }
            }
        }
    }
    cout << "IMPOSSIBLE\n";
    return 0;
}
