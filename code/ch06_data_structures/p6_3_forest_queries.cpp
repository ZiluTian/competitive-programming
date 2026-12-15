// P6.3 — solution to CSES 1652 "Forest Queries" (2D prefix sums on a grid).
// '.' = empty, '*' = tree; each query counts trees in rectangle y1..y2 x x1..x2.
// Build: g++ -std=c++20 -O2 p6_3_forest_queries.cpp
// Run:   ./a.out < tests/p6_3_forest_queries.in
#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, q;
    cin >> n >> q;

    // pre[i][j] = number of trees in rectangle (1,1)..(i,j). int suffices:
    // at most n*n = 10^6 trees.
    vector<vector<int>> pre(n + 1, vector<int>(n + 1, 0));
    for (int i = 1; i <= n; i++) {
        string row;
        cin >> row;
        for (int j = 1; j <= n; j++) {
            int tree = (row[j - 1] == '*');
            pre[i][j] = tree + pre[i - 1][j] + pre[i][j - 1] - pre[i - 1][j - 1];
        }
    }

    while (q--) {
        int y1, x1, y2, x2;
        cin >> y1 >> x1 >> y2 >> x2;
        cout << pre[y2][x2] - pre[y1 - 1][x2] - pre[y2][x1 - 1]
             + pre[y1 - 1][x1 - 1] << '\n';
    }
    return 0;
}