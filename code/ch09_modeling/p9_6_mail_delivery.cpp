// CSES 1691 "Mail Delivery" — https://cses.fi/problemset/task/1691
//
// Find a route from crossing 1 (the post office) that uses every street
// exactly once and returns to 1 — an Eulerian circuit.  n <= 10^5,
// m <= 2*10^5, simple undirected graph.
//
// Modeling move (the degrees tell the story): a closed walk uses every
// edge exactly once iff (a) every crossing has even degree — each visit
// enters and leaves by two edges — and (b) all streets lie in one
// connected component (the one containing the post office; isolated
// crossings elsewhere are irrelevant).  Hierholzer's algorithm then
// builds the circuit: walk edges until stuck, splice dead-end loops
// back in.  Written iteratively — m can be 2*10^5, deeper than any
// default stack budget.
#include <iostream>
#include <vector>

using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, m;
    cin >> n >> m;
    vector<vector<pair<int, int>>> adj(n + 1);  // (neighbor, edge id)
    vector<int> deg(n + 1, 0);
    for (int e = 0; e < m; ++e) {
        int a, b;
        cin >> a >> b;
        adj[a].push_back({b, e});
        adj[b].push_back({a, e});
        ++deg[a];
        ++deg[b];
    }

    // Condition (a): every degree even.
    for (int v = 1; v <= n; ++v)
        if (deg[v] % 2) {
            cout << "IMPOSSIBLE\n";
            return 0;
        }

    // Condition (b): every edge reachable from vertex 1.
    {
        vector<char> seen(n + 1, 0);
        vector<int> stack{1};
        seen[1] = 1;
        int reached = 0;  // edges touched
        while (!stack.empty()) {
            int u = stack.back();
            stack.pop_back();
            for (auto [v, id] : adj[u]) {
                ++reached;  // each undirected edge counted twice; fine for a boolean test
                if (!seen[v]) {
                    seen[v] = 1;
                    stack.push_back(v);
                }
            }
        }
        if (reached != 2 * m) {
            cout << "IMPOSSIBLE\n";
            return 0;
        }
    }

    // Hierholzer, iterative.  `used[e]` marks streets already walked;
    // `it[v]` is the next adjacency slot of v to examine.
    vector<char> used(m, 0);
    vector<size_t> it(n + 1, 0);
    vector<int> stack{1}, circuit;
    while (!stack.empty()) {
        int v = stack.back();
        if (it[v] < adj[v].size()) {
            auto [w, id] = adj[v][it[v]++];
            if (!used[id]) {
                used[id] = 1;
                stack.push_back(w);
            }
        } else {
            circuit.push_back(v);
            stack.pop_back();
        }
    }

    // circuit is the Euler circuit reversed; it has m + 1 vertices.
    if ((int)circuit.size() != m + 1) {  // belt and braces
        cout << "IMPOSSIBLE\n";
        return 0;
    }
    for (int i = m; i >= 0; --i)
        cout << circuit[i] << " \n"[i == 0];
    return 0;
}