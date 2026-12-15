// Ch7 §7.8 — Prim's MST, grown from node 1 with a priority queue. O(m log n).
//
// Mirror image of Kruskal: instead of sorting edges globally, Prim keeps ONE
// growing tree and repeatedly adds the cheapest edge leaving it. Same input
// and output as kruskal.cpp — the stress test (stress_mst.py) cross-checks
// the two on hundreds of random graphs.
//
// Rule of thumb: dense graphs (m ~ n^2) -> Prim with an adjacency-matrix
// scan, O(n^2); sparse graphs (the usual contest case) -> Prim with a heap
// or Kruskal. Kruskal wins when edges arrive pre-sorted or when you also
// want the component structure along the way.
//
// Input:  n m, then m lines "a b w" (undirected edge with cost w).
// Output: total MST cost, or IMPOSSIBLE if the graph is disconnected.
// Build: g++ -std=c++20 -O2 prim.cpp
// Run:   ./a.out < tests/prim.in                -> 14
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
    vector<ll> best(n + 1, INF);     // cheapest edge connecting v to the tree
    vector<char> used(n + 1, 0);
    priority_queue<pair<ll, int>, vector<pair<ll, int>>, greater<>> pq;
    best[1] = 0;
    pq.push({0, 1});

    ll total = 0;
    int grown = 0;
    while (!pq.empty()) {
        auto [w, u] = pq.top();
        pq.pop();
        if (used[u]) continue;       // stale entry
        used[u] = 1;
        total += best[u];            // w == best[u] for the first pop of u
        grown++;
        for (auto [v, vw] : adj[u]) {
            if (!used[v] && vw < best[v]) {
                best[v] = vw;
                pq.push({vw, v});
            }
        }
    }

    if (grown < n)
        cout << "IMPOSSIBLE\n";
    else
        cout << total << '\n';
    return 0;
}