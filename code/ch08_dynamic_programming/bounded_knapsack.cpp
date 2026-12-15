// bounded_knapsack.cpp — bounded knapsack via binary splitting.
// Each item type has a count limit; split each count into powers of two
// (1, 2, 4, ..., remainder) so every combination of copies is representable,
// then run 0/1 knapsack on the O(n log cnt) resulting items.
//
// Input:  first line n and W (1 <= n <= 100, 0 <= W <= 10^4);
//         then n lines "w v cnt" (1 <= w <= W, 1 <= v <= 10^9, 0 <= cnt <= 10^4)
// Output: maximum total value with total weight <= W
#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    long long W;
    cin >> n >> W;

    vector<long long> dp(W + 1, 0);  // dp[w] = best value with budget <= w
    for (int i = 0; i < n; i++) {
        long long w, v;
        long long cnt;
        cin >> w >> v >> cnt;
        long long take = 1;  // binary-split sizes: 1, 2, 4, ..., remainder
        while (cnt > 0) {
            long long k = min(take, cnt);
            long long cw = w * k, cv = v * k;
            if (cw <= W) {  // 0/1 pass over the bundle (descending = at most once)
                for (long long j = W; j >= cw; j--) {
                    dp[j] = max(dp[j], dp[j - cw] + cv);
                }
            }
            cnt -= k;
            take <<= 1;
        }
    }

    cout << dp[W] << "\n";
}
