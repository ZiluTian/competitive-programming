// OP 14.1 — SCC sizes and the condensation (§14.1.6).
// Original problem for this book.  Tested program:
// code/ch14_advanced_graph_algorithms/op14_1_scc_sizes.cpp.
//
// Definition.  A directed network.  Report (a) the number of SCCs and
// (b) the number of edges that CONNECT DIFFERENT SCCs — the condensation's
// edge count (multi-edges counted individually).  The condensation of
// any digraph is a DAG (§14.2.1 leans on this); its edge count is the
// first statistic every "how interconnected is this network?" report
// asks for.
//
// Input:  n m; then m lines "a b" (directed edge a -> b)
// Output: one line: k E — k SCCs, E edges between different SCCs
//
// Solution: Kosaraju (as §14.1.2), then one pass over the edges:
// comp[a] != comp[b] counts toward E.  O(n + m).
#include <iostream>
#include <vector>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    if (!(cin >> n >> m)) return 0;
    vector<vector<int>> g(n + 1), gr(n + 1);
    vector<pair<int, int>> edges;
    edges.reserve(m);
    for (int i = 0; i < m; i++) {
        int a, b;
        cin >> a >> b;
        g[a].push_back(b);
        gr[b].push_back(a);
        edges.push_back({a, b});
    }

    // Kosaraju pass 1: finish order on G
    vector<char> vis(n + 1, 0);
    vector<int> it(n + 1, 0), order, stk;
    order.reserve(n);
    for (int s = 1; s <= n; s++) {
        if (vis[s]) continue;
        vis[s] = 1;
        stk.push_back(s);
        while (!stk.empty()) {
            int v = stk.back();
            if (it[v] < (int)g[v].size()) {
                int u = g[v][it[v]++];
                if (!vis[u]) { vis[u] = 1; stk.push_back(u); }
            } else {
                order.push_back(v);
                stk.pop_back();
            }
        }
    }

    // pass 2: reverse graph, reverse finish order
    vector<int> comp(n + 1, 0);
    vis.assign(n + 1, 0);
    int k = 0;
    for (int i = n - 1; i >= 0; i--) {
        int s = order[i];
        if (vis[s]) continue;
        k++;
        vis[s] = 1;
        stk.clear();
        stk.push_back(s);
        while (!stk.empty()) {
            int v = stk.back();
            stk.pop_back();
            comp[v] = k;
            for (int u : gr[v])
                if (!vis[u]) { vis[u] = 1; stk.push_back(u); }
        }
    }

    long long cross = 0;
    for (auto [a, b] : edges)
        if (comp[a] != comp[b]) cross++;

    cout << k << " " << cross << "\n";
    return 0;
}