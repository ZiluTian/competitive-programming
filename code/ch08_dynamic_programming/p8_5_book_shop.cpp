// p8_5_book_shop.cpp — CSES 1158 (Book Shop): 0/1 knapsack.
// Maximize pages bought with total price <= x; each book at most once.
// https://cses.fi/problemset/task/1158
//
// Input:  n and x (1 <= n <= 1000, 1 <= x <= 10^5); then n prices h_i
//         and n page counts s_i (1 <= h_i, s_i <= 1000)
// Output: maximum pages
//
// Weight = price, value = pages, capacity = x, each item once.
// 1D rolling array, DESCENDING budget: dp[w] = best pages with budget <= w.
// Descending order is what makes "at most once" work — ascending would
// reuse the same book (that would be the unbounded variant). O(n * x).
#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, x;
    cin >> n >> x;
    vector<int> h(n), s(n);
    for (auto& v : h) cin >> v;
    for (auto& v : s) cin >> v;

    vector<int> dp(x + 1, 0);
    for (int i = 0; i < n; i++) {
        for (int w = x; w >= h[i]; w--) {
            dp[w] = max(dp[w], dp[w - h[i]] + s[i]);
        }
    }

    cout << dp[x] << "\n";
}
