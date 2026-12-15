// P7.8 — solution to Codeforces 20C "Dijkstra?" (★1900) — chapter challenge.
//
// Reasoning: same Dijkstra as §7.7.1, with three twists:
//   1. The graph is UNDIRECTED (store both directions).
//   2. We must print a shortest PATH, not just distances: keep par[v] =
//      the node that last improved dist[v]; when the queue pops n (or at
//      the end), walk par backwards from n and reverse.
//   3. There is NO reachability guarantee (and m may be 0): if dist[n]
//      stays INF, print -1.
// The judge accepts any shortest path. On the official example the shortest
// 1->5 path is UNIQUE — cost 5 via 1-4-3-5, while every other route costs
// 7 (traced in the chapter) — so the fixture is an exact diff.
//
// Weights up to 10^6 over up to 10^5 edges => distances up to 10^11:
// long long.
//
// Complexity: O((n + m) log n).
//
// Input:  n m, then m lines "a b w" (undirected edge, length w).
// Output: -1, or the vertices of a shortest 1->n path, space-separated.
// Build: g++ -std=c++20 -O2 p7_8_dijkstra_path.cpp
// Run:   ./a.out < tests/p7_8_dijkstra_path.in    -> 1 4 3 5
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, m;
    cin >> n >> m;
    vector<vector<pair<int, ll>>> adj(n + 1);
    for (int i = 0; i < m; i++) {
        int a, b;
        ll w;
        cin >> a >> b >> w;
        adj[a].push_back({b, w});    // undirected: both directions
        adj[b].push_back({a, w});
    }

    const ll INF = LLONG_MAX / 4;
    vector<ll> dist(n + 1, INF);
    vector<int> par(n + 1, 0);
    priority_queue<pair<ll, int>, vector<pair<ll, int>>, greater<>> pq;
    dist[1] = 0;
    pq.push({0, 1});
    while (!pq.empty()) {
        auto [d, u] = pq.top();
        pq.pop();
        if (d > dist[u]) continue;   // stale entry
        for (auto [v, w] : adj[u]) {
            if (d + w < dist[v]) {
                dist[v] = d + w;
                par[v] = u;          // v was last improved via u
                pq.push({dist[v], v});
            }
        }
    }

    if (dist[n] == INF) {
        cout << -1 << '\n';
        return 0;
    }

    vector<int> path;
    for (int v = n; v != 0; v = par[v])   // par[1] stays 0 => stop
        path.push_back(v);
    reverse(path.begin(), path.end());

    for (size_t i = 0; i < path.size(); i++)
        cout << path[i] << (i + 1 == path.size() ? '\n' : ' ');
    return 0;
}