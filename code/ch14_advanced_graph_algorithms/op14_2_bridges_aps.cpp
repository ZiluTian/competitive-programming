// OP 14.2 — Bridges and articulation points (§14.3.1).
// Original problem for this book.  Tested program:
// code/ch14_advanced_graph_algorithms/op14_2_bridges_aps.cpp.
//
// Definition.  An undirected network (multi-edges allowed).  Report
// (a) every BRIDGE — an edge whose removal disconnects its component —
// and (b) every ARTICULATION POINT — a vertex whose removal
// disconnects its component.  Both come out of ONE iterative DFS with
// discovery times and low-links:
//
//   edge (p -> v) is a bridge      iff  low[v] > tin[p]
//   non-root p is an articulation  iff  some child v has low[v] >= tin[p]
//   root s is an articulation      iff  s has >= 2 DFS-tree children
//
// Read the two conditions together: low[v] > tin[p] means v's subtree
// can reach NOTHING above p, so p-v is the only way down — a bridge.
// low[v] >= tin[p] means v's subtree can reach p or above but no
// higher, so removing p separates v's subtree from the rest (or p is
// the root with another child elsewhere) — an articulation.
//
// Input:  n m; then m lines "a b" (undirected edge, 1-based indexed)
// Output: line 1: B followed by the B bridge indices (1-based, sorted)
//         line 2: A followed by the A articulation vertices (sorted)
//         (a zero count prints just "0")
//
// Solution: iterative Tarjan low-link (§14.3.1).  The parent edge is
// skipped BY EDGE INDEX, never by parent vertex — with multi-edges,
// skipping "the edge to my parent" by vertex would misread a parallel
// edge as a back-edge candidate and miss... or invent, bridges.
#include <iostream>
#include <vector>
#include <algorithm>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    if (!(cin >> n >> m)) return 0;
    vector<vector<pair<int, int>>> adj(n + 1);  // (neighbor, edge id)
    for (int i = 0; i < m; i++) {
        int a, b;
        cin >> a >> b;
        adj[a].push_back({b, i});
        adj[b].push_back({a, i});
    }

    vector<int> tin(n + 1, 0), low(n + 1, 0);
    vector<int> par_eid(n + 1, -1), it(n + 1, 0), children(n + 1, 0);
    vector<char> vis(n + 1, 0);
    vector<char> is_bridge(m, 0), is_ap(n + 1, 0);
    vector<int> stk;
    int timer = 0;

    for (int s = 1; s <= n; s++) {
        if (vis[s]) continue;
        vis[s] = 1;
        tin[s] = low[s] = ++timer;
        stk.push_back(s);
        while (!stk.empty()) {
            int v = stk.back();
            if (it[v] < (int)adj[v].size()) {
                auto [u, eid] = adj[v][it[v]++];
                if (eid == par_eid[v]) continue;  // skip the parent edge
                if (!vis[u]) {
                    vis[u] = 1;
                    tin[u] = low[u] = ++timer;
                    par_eid[u] = eid;
                    children[v]++;
                    stk.push_back(u);
                } else {
                    low[v] = min(low[v], tin[u]);
                }
            } else {
                stk.pop_back();
                if (!stk.empty()) {
                    int p = stk.back();
                    low[p] = min(low[p], low[v]);
                    if (low[v] > tin[p]) is_bridge[par_eid[v]] = 1;
                    if (p != s && low[v] >= tin[p]) is_ap[p] = 1;
                }
            }
        }
        if (children[s] >= 2) is_ap[s] = 1;
    }

    vector<int> bridges, aps;
    for (int i = 0; i < m; i++)
        if (is_bridge[i]) bridges.push_back(i + 1);
    for (int v = 1; v <= n; v++)
        if (is_ap[v]) aps.push_back(v);

    cout << bridges.size();
    for (int b : bridges) cout << " " << b;
    cout << "\n" << aps.size();
    for (int a : aps) cout << " " << a;
    cout << "\n";
    return 0;
}