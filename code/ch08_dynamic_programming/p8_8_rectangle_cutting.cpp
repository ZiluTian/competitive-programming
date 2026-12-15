// p8_8_rectangle_cutting.cpp — CSES 1744 (Rectangle Cutting).
// Minimum number of straight cuts to cut an a x b rectangle into squares
// (each cut splits one rectangle into two, integer sides).
// https://cses.fi/problemset/task/1744
//
// Input:  a and b (1 <= a, b <= 500)
// Output: minimum number of moves
//
// Interval-DP-on-two-dimensions: dp[x][y] = min cuts for an x x y rectangle.
// dp[x][x] = 0; otherwise try every cut along the short side (k x y pieces)
// and along the long side (x x k pieces): dp = min(pieces) + 1.
// By symmetry dp[x][y] = dp[y][x], only x <= y is computed; cuts k and
// side-k mirror each other, so half the splits suffice. O(a^2 b^2 / 4)-ish,
// comfortably inside the limits for 500 x 500.
#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int a, b;
    cin >> a >> b;
    if (a > b) swap(a, b);

    vector<vector<int>> dp(a + 1, vector<int>(b + 1, 0));
    for (int x = 1; x <= a; x++) {
        dp[x][x] = 0;
        for (int y = x + 1; y <= b; y++) {
            int best = INT_MAX;
            // cut along the short side x: pieces k x y and (x-k) x y
            for (int k = 1; k <= x / 2; k++) {
                best = min(best, dp[k][y] + dp[x - k][y] + 1);
            }
            // cut along the long side y: pieces x x k and x x (y-k)
            for (int k = 1; k <= y / 2; k++) {
                int left = (k < x) ? dp[k][x] : dp[x][k];        // mirror if needed
                int right = (y - k < x) ? dp[y - k][x] : dp[x][y - k];
                best = min(best, left + right + 1);
            }
            dp[x][y] = best;
        }
    }

    cout << dp[a][b] << "\n";
}
