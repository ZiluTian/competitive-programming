// p8_7_edit_distance.cpp — CSES 1639 (Edit Distance).
// Minimum add/remove/replace operations to turn s into t.
// https://cses.fi/problemset/task/1639
//
// Input:  two lines, strings of uppercase letters (1 <= |s|, |t| <= 5000)
// Output: the edit distance
//
// dp[i][j] = distance between prefixes s[0..i) and t[0..j):
//   dp[i][j] = min(dp[i-1][j] + 1,            // remove s[i-1]
//                  dp[i][j-1] + 1,            // add t[j-1]
//                  dp[i-1][j-1] + (s[i-1] != t[j-1]))  // replace / match
// Only two rows are ever live -> rolling arrays, O(m) memory. O(n*m) time.
#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    string s, t;
    cin >> s >> t;
    int n = (int)s.size(), m = (int)t.size();

    vector<int> prev(m + 1), cur(m + 1);
    for (int j = 0; j <= m; j++) prev[j] = j;  // "" -> t[0..j): j inserts
    for (int i = 1; i <= n; i++) {
        cur[0] = i;  // s[0..i) -> "": i removes
        for (int j = 1; j <= m; j++) {
            cur[j] = min({prev[j] + 1, cur[j - 1] + 1,
                          prev[j - 1] + (s[i - 1] != t[j - 1])});
        }
        swap(prev, cur);
    }

    cout << prev[m] << "\n";
}
