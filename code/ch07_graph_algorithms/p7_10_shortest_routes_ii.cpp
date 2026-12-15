// P7.10 — solution to CSES 1672 "Shortest Routes II".
//
// Reasoning: n <= 500 but up to q = 10^5 queries => precompute ALL pairs
// once with Floyd-Warshall (§7.7.3): O(n^3) = 1.25 * 10^8 simple operations,
// then every query is one array lookup. Roads are UNDIRECTED: store both
// directions (min for parallel edges).
//
// (Alternative that also passes: run Dijkstra per DISTINCT query source and
// cache its distance row — better when q is small or the graph is sparse.
// The constraint shape n <= 500, q large is the classic "all-pairs" signal.)
//
// Distances: 500 * 10^9 = 5 * 10^11 => long long. Unreachable pairs print
// -1.
//
// Complexity: O(n^3 + q).
//
// Input:  n m q, then m lines "a b c" (undirected road), then q lines "a b".
// Output: one answer per query.
// Build: g++ -std=c++20 -O2 p7_10_shortest_routes_ii.cpp
// Run:   ./a.out < tests/p7_10_shortest_routes_ii.in
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, m, q;
    cin >> n >> m >> q;
    const ll INF = LLONG_MAX / 4;
    vector<vector<ll>> d(n + 1, vector<ll>(n + 1, INF));
    for (int i = 1; i <= n; i++)
        d[i][i] = 0;
    for (int i = 0; i < m; i++) {
        int a, b;
        ll c;
        cin >> a >> b >> c;
        d[a][b] = min(d[a][b], c);    // undirected: both directions...
        d[b][a] = min(d[b][a], c);
    }

    for (int k = 1; k <= n; k++)      // k OUTERMOST (see §7.7.3)
        for (int i = 1; i <= n; i++)
            for (int j = 1; j <= n; j++)
                if (d[i][k] < INF && d[k][j] < INF)
                    d[i][j] = min(d[i][j], d[i][k] + d[k][j]);

    for (int i = 0; i < q; i++) {
        int a, b;
        cin >> a >> b;
        cout << (d[a][b] == INF ? -1 : d[a][b]) << '\n';
    }
    return 0;
}