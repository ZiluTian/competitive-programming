// Ch7 §7.5 — Bipartiteness check (2-coloring) for an UNDIRECTED graph.
//
// A graph is bipartite iff its vertices split into two sides where every edge
// crosses sides — equivalently, iff it has NO cycle of odd length. BFS gives
// the 2-coloring: root of each component gets color 1, every neighbor gets the
// opposite color. An edge joining two same-colored nodes proves an odd cycle.
// Run BFS on EVERY uncolored node: the graph may be disconnected.
//
// Input:  n m, then m lines "u v" (undirected edge).
// Output: YES + one line of colors (1/2 per node), or NO.
// Build: g++ -std=c++20 -O2 bipartite_check.cpp
// Run:   ./a.out < tests/bipartite_check.in     -> YES / 1 2 2 1 2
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
        adj[u].push_back(v);
        adj[v].push_back(u);
    }

    vector<int> color(n + 1, 0);
    bool ok = true;
    for (int s = 1; s <= n && ok; s++) {
        if (color[s]) continue;
        color[s] = 1;
        queue<int> dq;
        dq.push(s);
        while (!dq.empty() && ok) {
            int u = dq.front();
            dq.pop();
            for (int v : adj[u]) {
                if (!color[v]) {
                    color[v] = 3 - color[u];   // flip sides
                    dq.push(v);
                } else if (color[v] == color[u]) {
                    ok = false;                // edge inside one side => odd cycle
                    break;
                }
            }
        }
    }

    if (!ok) {
        cout << "NO\n";
    } else {
        cout << "YES\n";
        for (int i = 1; i <= n; i++)
            cout << color[i] << (i == n ? '\n' : ' ');
    }
    return 0;
}