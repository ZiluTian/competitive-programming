// Ch7 §7.3 — Breadth-first search: distances from node 1 in an UNWEIGHTED graph.
//
// BFS explores in "rings": every node at distance d is dequeued before any
// node at distance d+1, so the first time BFS reaches a node it has arrived
// along a shortest path. Marking on arrival (dist[v] != -1) is what makes
// each node enqueue exactly once.
//
// Input:  n m, then m lines "u v" (undirected edge).
// Output: n space-separated integers: dist[1..n] from node 1 (-1 = unreachable).
// Build: g++ -std=c++20 -O2 bfs_distances.cpp
// Run:   ./a.out < tests/bfs_distances.in      -> 0 1 1 1 2
#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, m;
    cin >> n >> m;
    vector<vector<int>> adj(n + 1);
    for (int i = 0; i < m; i++) {
        int u, v;
        cin >> u >> v;
        adj[u].push_back(v);   // undirected: store both directions
        adj[v].push_back(u);
    }

    const int UNREACHED = -1;
    vector<int> dist(n + 1, UNREACHED);
    queue<int> dq;
    dist[1] = 0;
    dq.push(1);
    while (!dq.empty()) {
        int u = dq.front();
        dq.pop();
        for (int v : adj[u]) {
            if (dist[v] == UNREACHED) {     // first arrival = shortest
                dist[v] = dist[u] + 1;
                dq.push(v);
            }
        }
    }

    for (int i = 1; i <= n; i++)
        cout << dist[i] << (i == n ? '\n' : ' ');
    return 0;
}