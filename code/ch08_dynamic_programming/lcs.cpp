// lcs.cpp — Longest Common Subsequence: length + one actual subsequence.
//
// Input:  two lines, strings s and t (1 <= |s|, |t| <= 2000, any characters)
// Output: line 1: LCS length
//         line 2: one LCS (the deterministic backtrace below picks exactly one)
//
// State: dp[i][j] = LCS length of s[0..i) and t[0..j).
// Transition: dp[i][j] = dp[i-1][j-1] + 1            if s[i-1] == t[j-1]
//                     = max(dp[i-1][j], dp[i][j-1]) otherwise.
// Backtrace from (n, m) with a FIXED tie-break rule (prefer moving up) —
// any fixed rule makes the output deterministic, which is what a test
// fixture needs.
#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    string s, t;
    cin >> s >> t;
    int n = (int)s.size(), m = (int)t.size();

    vector<vector<int>> dp(n + 1, vector<int>(m + 1, 0));
    for (int i = 1; i <= n; i++) {
        for (int j = 1; j <= m; j++) {
            if (s[i - 1] == t[j - 1]) dp[i][j] = dp[i - 1][j - 1] + 1;
            else dp[i][j] = max(dp[i - 1][j], dp[i][j - 1]);
        }
    }

    cout << dp[n][m] << "\n";

    string lcs;
    int i = n, j = m;
    while (i > 0 && j > 0) {
        if (s[i - 1] == t[j - 1]) {
            lcs.push_back(s[i - 1]);
            i--, j--;
        } else if (dp[i - 1][j] >= dp[i][j - 1]) {
            i--;
        } else {
            j--;
        }
    }
    reverse(lcs.begin(), lcs.end());
    cout << lcs << "\n";
}
