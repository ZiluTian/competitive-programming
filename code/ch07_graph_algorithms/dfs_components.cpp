// Ch7 §7.4 — DFS: count connected components of an undirected graph.
//
// Same question, same output format as Ch6's dsu.cpp ("<count> <largest>") —
// two different tools with identical answers. The stress test (stress_graphs.py)
// cross-checks them on random graphs.
//
// Recursion depth = component depth: a 10^5-node path graph can overflow the
// default stack with recursive DFS. For such graphs prefer BFS (same component
// logic, no recursion) or an explicit stack. Fine here for clarity.
//
// Input:  n m, then m lines "u v" (undirected edge).
// Output: number of components and the size of the largest one.
// Build: g++ -std=c++20 -O2 dfs_components.cpp
// Run:   ./a.out < tests/dfs_components.in     -> 2 3
#include <bits/stdc++.h>
using namespace std;

vector<vector<int>> adj;
vector<char> vis;

// Returns the number of nodes in the component containing s.
int dfs(int s) {
    vis[s] = 1;
    int size = 1;
    for (int v : adj[s])
        if (!vis[v])
            size += dfs(v);
    return size;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, m;
    cin >> n >> m;
    adj.assign(n + 1, {});
    for (int i = 0; i < m; i++) {
        int u, v;
        cin >> u >> v;
        adj[u].push_back(v);
        adj[v].push_back(u);
    }

    vis.assign(n + 1, 0);
    int components = 0, largest = 0;
    for (int i = 1; i <= n; i++) {
        if (!vis[i]) {
            components++;
            largest = max(largest, dfs(i));
        }
    }
    cout << components << ' ' << largest << '\n';
    return 0;
}