// P14.1 — CSES 1683 "Planets and Kingdoms" (Chapter 14, §14.1.4).
// https://cses.fi/problemset/task/1683
//
// Two planets share a kingdom EXACTLY when each reaches the other —
// which is the definition of one strongly connected component.  So
// the problem IS the SCC computation: Kosaraju's two passes (iterative
// on both — n = 10^5 admits a chain graph), then relabel.  The judge
// accepts ANY consistent labeling, so the harness checks the output
// with tests/p14_1_planets_kingdoms.check.py (partition validity +
// component count against an independent oracle).
//
// Input:  n m; then m lines "a b" (teleporter a -> b)
// Output: line 1: number of kingdoms k
//         line 2: n labels, one per planet (any consistent numbering)
#include <iostream>
#include <vector>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    if (!(cin >> n >> m)) return 0;
    vector<vector<int>> g(n + 1), gr(n + 1);
    for (int i = 0; i < m; i++) {
        int a, b;
        cin >> a >> b;
        g[a].push_back(b);
        gr[b].push_back(a);
    }

    // pass 1: finish order on G (iterative DFS)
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

    // pass 2: DFS on the REVERSE graph in reverse finish order; each
    // tree is one SCC.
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

    cout << k << "\n";
    for (int v = 1; v <= n; v++)
        cout << comp[v] << (v == n ? "\n" : " ");
    return 0;
}