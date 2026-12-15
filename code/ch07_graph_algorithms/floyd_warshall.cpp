// Ch7 §7.7.3 — Floyd-Warshall: ALL-PAIRS shortest paths in O(n^3).
//
// d[k] trick: after considering intermediates 1..k, d[i][j] is the best
// i->j cost using only intermediates <= k. The recurrence
//     d[i][j] = min(d[i][j], d[i][k] + d[k][j])
// is only valid with k as the OUTERMOST loop: inner updates would reuse
// half-updated values and silently compute the wrong closure.
//
// Handles negative edge weights (and even negative edges) fine — what it
// cannot survive is a negative CYCLE (the diagonal would go negative and
// keep improving; detect d[i][i] < 0 afterwards if that possibility exists).
//
// Input:  n m, then m lines "a b w" (DIRECTED edge a -> b; for an undirected
//         input, feed both directions). Multiple edges: the smallest wins.
// Output: n lines of n integers: dist[i][j], -1 if unreachable, 0 on the
//         diagonal.
// Build: g++ -std=c++20 -O2 floyd_warshall.cpp
// Run:   ./a.out < tests/floyd_warshall.in
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, m;
    cin >> n >> m;
    const ll INF = LLONG_MAX / 4;
    vector<vector<ll>> d(n + 1, vector<ll>(n + 1, INF));
    for (int i = 1; i <= n; i++)
        d[i][i] = 0;
    for (int i = 0; i < m; i++) {
        int a, b;
        ll w;
        cin >> a >> b >> w;
        d[a][b] = min(d[a][b], w);    // keep the smallest of multiple edges
    }

    for (int k = 1; k <= n; k++)      // k OUTERMOST — see header comment
        for (int i = 1; i <= n; i++)
            for (int j = 1; j <= n; j++)
                if (d[i][k] < INF && d[k][j] < INF)
                    d[i][j] = min(d[i][j], d[i][k] + d[k][j]);

    for (int i = 1; i <= n; i++) {
        for (int j = 1; j <= n; j++)
            cout << (d[i][j] == INF ? -1 : d[i][j]) << (j == n ? '\n' : ' ');
    }
    return 0;
}