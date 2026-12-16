// OP 10.9 — Divisible by K (original, Ch. 10 §10.9)
//
// Given n integers (negatives allowed) and a modulus k, count the
// contiguous subarrays whose sum is divisible by k.
//
// Pattern: the §10.3.1 counting idiom, bucketed by residue.  The subarray
// (i, j] sums to P[j] - P[i], divisible by k exactly when P[i] and P[j]
// share a residue mod k.  Sweep left to right keeping a hash map of how
// many earlier prefixes have each residue; for each prefix, add the count
// in its own bucket, then insert.  O(n) expected.
// (Three traps: C++ % keeps the dividend's sign, so a negative prefix
// needs ((x % k) + k) % k; the prefix (±2e14) AND the answer (up to
// n(n+1)/2) are long long; cnt[0] = 1 — the empty prefix — must be
// seeded, and the query must come BEFORE the insert.)
//
// Input:  n k   then n integers (1 <= n <= 2e5, |a_i| <= 1e9, 1 <= k <= 1e9).
// Output: the number of subarrays whose sum is divisible by k.
#include <iostream>
#include <unordered_map>
#include <vector>

using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    long long k;
    cin >> n >> k;

    unordered_map<int, int> cnt;    // residue -> how many earlier prefixes
    cnt.reserve(n * 2);
    cnt[0] = 1;                     // the empty prefix sums to 0

    long long prefix = 0;
    long long answer = 0;
    for (int i = 0; i < n; ++i) {
        long long a;
        cin >> a;
        prefix += a;
        int residue = (int)(((prefix % k) + k) % k);  // % keeps the sign of the dividend
        answer += cnt[residue];   // earlier prefixes with the same residue
        ++cnt[residue];           // query BEFORE insert
    }
    cout << answer << '\n';
    return 0;
}
