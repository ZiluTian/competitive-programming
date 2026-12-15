// p8_9_removal_game.cpp — CSES 1097 (Removal Game).
// Two players alternately remove the first or last number of a list,
// each adding it to their own score; maximize your score. Print the
// first player's optimal score. https://cses.fi/problemset/task/1097
//
// Input:  n (1 <= n <= 5000); then n integers (-10^9 <= x_i <= 10^9)
// Output: maximum score of the first player under optimal play
//
// Game DP: dp[l][r] = best score the player to move can get from x[l..r].
// Taking x[l] leaves the opponent dp[l+1][r] from the remaining sum —
// so your gain is x[l] + (S(l+1..r) - dp[l+1][r]) (the opponent's best
// on the remainder is exactly what you do NOT get). Same for the right end.
// Values can be NEGATIVE, so dp must be initialized to the true base
// (dp[l][l] = x[l]) — never to 0. n = 5000 -> a full table is 200 MB;
// rolling arrays by interval length keep it O(n). O(n^2) time.
#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    cin >> n;
    vector<long long> x(n), pre(n + 1, 0);
    for (auto& v : x) cin >> v;
    for (int i = 0; i < n; i++) pre[i + 1] = pre[i] + x[i];

    vector<long long> cur(n, 0), nxt(n, 0);
    for (int i = 0; i < n; i++) cur[i] = x[i];  // length-1 intervals
    for (int len = 2; len <= n; len++) {
        for (int l = 0; l + len - 1 < n; l++) {
            int r = l + len - 1;
            long long takeL = x[l] + (pre[r + 1] - pre[l + 1]) - cur[l + 1];
            long long takeR = x[r] + (pre[r] - pre[l]) - cur[l];
            nxt[l] = max(takeL, takeR);
        }
        swap(cur, nxt);
    }

    cout << cur[0] << "\n";
}
