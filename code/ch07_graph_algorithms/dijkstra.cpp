// Ch7 §7.7.1 — Dijkstra with a priority queue: shortest paths from node 1
// in a directed graph with NON-NEGATIVE edge weights.
//
// Invariant: when a node is POPPED from the priority queue, its distance is
// final — because every alternative route to it would have to leave the
// source through edges of weight >= 0, so it cannot beat the popped value.
// That is exactly why negative weights break Dijkstra (§7.7.2).
//
// The queue can hold STALE entries: when we improve dist[v] we push a new
// pair but cannot delete the old one. The guard `if (d > dist[u]) continue`
// skips outdated pops. (Writing it as `if (d != dist[u])` also works; `>` is
// the safer habit.)
//
// Input:  n m, then m lines "a b w" (directed edge a -> b, weight w >= 1).
// Output: dist[1..n] from node 1 (-1 = unreachable), one line.
// Build: g++ -std=c++20 -O2 dijkstra.cpp
// Run:   ./a.out < tests/dijkstra.in            -> 0 5 2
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
        adj[a].push_back({b, w});
    }

    const ll INF = LLONG_MAX / 4;      // big, but a+b never overflows
    vector<ll> dist(n + 1, INF);
    // min-heap: priority_queue is a max-heap by default; greater<> inverts it.
    priority_queue<pair<ll, int>, vector<pair<ll, int>>, greater<>> pq;
    dist[1] = 0;
    pq.push({0, 1});
    while (!pq.empty()) {
        auto [d, u] = pq.top();
        pq.pop();
        if (d > dist[u]) continue;     // stale entry: a better pop already ran
        for (auto [v, w] : adj[u]) {
            if (d + w < dist[v]) {
                dist[v] = d + w;
                pq.push({dist[v], v});
            }
        }
    }

    for (int i = 1; i <= n; i++)
        cout << (dist[i] == INF ? -1 : dist[i]) << (i == n ? '\n' : ' ');
    return 0;
}