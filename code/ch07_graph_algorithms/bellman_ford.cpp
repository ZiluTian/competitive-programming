// Ch7 §7.7.2 — Bellman-Ford: shortest paths from node 1 with ARBITRARY
// (possibly negative) edge weights, plus negative-cycle detection.
//
// Mechanics: after round r, dist[v] <= (best cost of any walk from 1 to v
// using at most r edges). Every simple shortest path uses <= n-1 edges, so
// n-1 rounds settle all distances; a round that STILL changes something is
// proof that some walk can be improved forever — a negative cycle reachable
// from node 1.
//
// (For "is there a negative cycle ANYWHERE, reachable from nowhere in
// particular" — e.g. CSES 1197 Cycle Finding — start with dist[*] = 0, which
// is a virtual super-source connected to every node by a 0-weight edge.
// See p7_9_cycle_finding.cpp.)
//
// Input:  n m, then m lines "a b w" (directed edge a -> b, w may be negative).
// Output: dist[1..n] (-1 = unreachable), or NEGATIVE CYCLE.
// Build: g++ -std=c++20 -O2 bellman_ford.cpp
// Run:   ./a.out < tests/bellman_ford.in        -> NEGATIVE CYCLE
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

struct Edge {
    int a, b;
    ll w;
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, m;
    cin >> n >> m;
    vector<Edge> edges(m);
    for (int i = 0; i < m; i++)
        cin >> edges[i].a >> edges[i].b >> edges[i].w;

    const ll INF = LLONG_MAX / 4;
    vector<ll> dist(n + 1, INF);
    dist[1] = 0;

    bool neg_cycle = false;
    for (int round = 1; round <= n; round++) {
        bool changed = false;
        for (const Edge &e : edges) {
            if (dist[e.a] == INF) continue;          // unreachable: cannot relax
            if (dist[e.a] + e.w < dist[e.b]) {
                dist[e.b] = dist[e.a] + e.w;
                changed = true;
            }
        }
        if (!changed) break;                          // converged early
        if (round == n) neg_cycle = true;             // n-th round still moving
    }

    if (neg_cycle) {
        cout << "NEGATIVE CYCLE\n";
    } else {
        for (int i = 1; i <= n; i++)
            cout << (dist[i] == INF ? -1 : dist[i]) << (i == n ? '\n' : ' ');
    }
    return 0;
}