// P7.7 — solution to CSES 1671 "Shortest Routes I".
//
// Reasoning: directed graph, weights 1..10^9, all cities reachable from
// city 1 => textbook Dijkstra (§7.7.1) with a min-heap. Distances reach
// 10^5 * 10^9 = 10^14 => long long. Multiple edges between the same pair
// are legal: the relaxation min() handles them for free (the official
// example has two 1->3 flights, 2 and 4 — the smaller wins).
//
// Complexity: O((n + m) log n).
//
// Input:  n m, then m lines "a b c" (one-way flight, length c).
// Output: n space-separated distances from city 1.
// Build: g++ -std=c++20 -O2 p7_7_shortest_routes_i.cpp
// Run:   ./a.out < tests/p7_7_shortest_routes_i.in   -> 0 5 2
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
        ll c;
        cin >> a >> b >> c;
        adj[a].push_back({b, c});    // directed: one direction only
    }

    const ll INF = LLONG_MAX / 4;
    vector<ll> dist(n + 1, INF);
    priority_queue<pair<ll, int>, vector<pair<ll, int>>, greater<>> pq;
    dist[1] = 0;
    pq.push({0, 1});
    while (!pq.empty()) {
        auto [d, u] = pq.top();
        pq.pop();
        if (d > dist[u]) continue;   // stale queue entry
        for (auto [v, w] : adj[u]) {
            if (d + w < dist[v]) {
                dist[v] = d + w;
                pq.push({dist[v], v});
            }
        }
    }

    for (int i = 1; i <= n; i++)
        cout << dist[i] << (i == n ? '\n' : ' ');
    return 0;
}