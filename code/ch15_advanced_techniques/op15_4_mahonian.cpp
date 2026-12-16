// OP 15.4 — Permutations by inversion count (original problem; the
// counting twin of P15.9's expected inversions). Input: n, k
// (1 <= n <= 500, 0 <= k <= n(n-1)/2). Output: the number of
// permutations of 1..n with EXACTLY k inversions, modulo 1e9+7.
//
// Solution: DP over insertion. Building a permutation by inserting the
// values 1..n one at a time (insert value i into a permutation of the
// remaining i-1 values), inserting i creates 0..i-1 new inversions
// depending on its position — so if dp_{i-1}[j] counts permutations of
// length i-1 with j inversions, then
//   dp_i[j] = dp_{i-1}[j] + dp_{i-1}[j-1] + ... + dp_{i-1}[j-i+1],
// a sliding window of width i over the previous row. O(n * K) with
// K = n(n-1)/2 <= 124750, one modular add/subtract per cell.
// (n=3 rows: 1 2 2 1 — sum 6 = 3!; n=4: 1 3 5 6 5 3 1 — sum 24.)
#include <cstdint>
#include <iostream>
#include <vector>

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    long long n, k;
    if (!(std::cin >> n >> k)) return 0;
    const long long MOD = 1000000007;
    long long max_k = n * (n - 1) / 2;
    if (k > max_k) {
        std::cout << 0 << '\n';
        return 0;
    }
    int K = (int)max_k;
    std::vector<long long> dp(K + 1, 0), nd(K + 1, 0);
    dp[0] = 1;  // length 1: one permutation, zero inversions
    for (int i = 2; i <= n; i++) {
        long long window = 0;
        for (int j = 0; j <= K; j++) {
            window += dp[j];
            if (j >= i) window -= dp[j - i];
            nd[j] = window % MOD;
            if (nd[j] < 0) nd[j] += MOD;
        }
        dp.swap(nd);
    }
    std::cout << dp[k] % MOD << '\n';
    return 0;
}
