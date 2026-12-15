// Ch7 §7.5 — Directed cycle detection by DFS 3-coloring.
//
// Colors: 0 = white (unvisited), 1 = gray (ON the current DFS stack),
// 2 = black (fully explored). An edge u->v into a GRAY node closes a cycle:
// v is an ancestor of u on the current path. An edge into a BLACK node never
// does (that part of the graph was already proven cycle-free).
// (Undirected graphs are different: any non-parent back edge is a cycle —
// see §7.5. Undirected "cycle" here would just mean "not a forest".)
//
// Input:  n m, then m lines "a b" (directed edge a -> b).
// Output: YES if the graph has a directed cycle, else NO.
// Build: g++ -std=c++20 -O2 directed_cycle.cpp
// Run:   ./a.out < tests/directed_cycle.in      -> YES
#include <bits/stdc++.h>
using namespace std;

vector<vector<int>> adj;
vector<int> color;      // 0 white, 1 gray, 2 black
bool found = false;

void dfs(int u) {
    color[u] = 1;                       // push onto the current path
    for (int v : adj[u]) {
        if (found) return;
        if (color[v] == 1) {            // back edge to gray => cycle
            found = true;
            return;
        }
        if (color[v] == 0)
            dfs(v);
    }
    color[u] = 2;                       // pop: whole subtree is cycle-free
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, m;
    cin >> n >> m;
    adj.assign(n + 1, {});
    for (int i = 0; i < m; i++) {
        int a, b;
        cin >> a >> b;
        adj[a].push_back(b);
    }

    color.assign(n + 1, 0);
    for (int i = 1; i <= n && !found; i++)
        if (color[i] == 0)
            dfs(i);

    cout << (found ? "YES" : "NO") << '\n';
    return 0;
}