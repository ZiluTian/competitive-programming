// P7.5 — solution to CSES 1668 "Building Teams".
//
// Reasoning: "no two friends on the same team" = 2-color the friendship
// graph (§7.5). A valid assignment exists iff the graph is bipartite iff it
// has no odd cycle. BFS each component: root gets color 1, neighbors flip;
// an edge inside one color class proves IMPOSSIBLE. Disconnected graphs are
// fine — run BFS on every uncolored node.
//
// The judge accepts ANY valid split; this deterministic BFS (nodes scanned
// 1..n, colors 1/2) reproduces the official example's "1 2 2 1 2".
//
// Complexity: O(n + m).
//
// Input:  n m, then m lines "a b" (friendship, undirected).
// Output: n team numbers (1/2), or IMPOSSIBLE.
// Build: g++ -std=c++20 -O2 p7_5_building_teams.cpp
// Run:   ./a.out < tests/p7_5_building_teams.in     -> 1 2 2 1 2
#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, m;
    cin >> n >> m;
    vector<vector<int>> adj(n + 1);
    for (int i = 0; i < m; i++) {
        int a, b;
        cin >> a >> b;
        adj[a].push_back(b);
        adj[b].push_back(a);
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
                    ok = false;                // odd cycle -> no valid split
                    break;
                }
            }
        }
    }

    if (!ok) {
        cout << "IMPOSSIBLE\n";
        return 0;
    }
    for (int i = 1; i <= n; i++)
        cout << color[i] << (i == n ? '\n' : ' ');
    return 0;
}