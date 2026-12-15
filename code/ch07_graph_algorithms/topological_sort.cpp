// Ch7 §7.6 — Topological sort (Kahn's algorithm) for directed graphs.
//
// Repeatedly take any node whose in-degree is 0 ("no unfinished prerequisite"),
// output it, and delete its outgoing edges. If fewer than n nodes come out,
// the leftovers form/hang on a directed cycle — no valid order exists.
//
// Tie-breaking: nodes enter the queue in the order their in-degree hits 0
// (scanning 1..n initially, then in edge-relaxation order). Any valid order
// is accepted by judges; this one reproduces the official CSES 1679 example.
//
// Input:  n m, then m lines "a b" (course a must be completed before b).
// Output: a topological order on one line, or IMPOSSIBLE if there is a cycle.
// Build: g++ -std=c++20 -O2 topological_sort.cpp
// Run:   ./a.out < tests/topological_sort.in     -> 3 4 1 5 2
#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, m;
    cin >> n >> m;
    vector<vector<int>> adj(n + 1);
    vector<int> indeg(n + 1, 0);
    for (int i = 0; i < m; i++) {
        int a, b;
        cin >> a >> b;
        adj[a].push_back(b);
        indeg[b]++;
    }

    queue<int> dq;
    for (int i = 1; i <= n; i++)
        if (indeg[i] == 0)
            dq.push(i);

    vector<int> order;
    order.reserve(n);
    while (!dq.empty()) {
        int u = dq.front();
        dq.pop();
        order.push_back(u);
        for (int v : adj[u])
            if (--indeg[v] == 0)     // this prerequisite was the last one
                dq.push(v);
    }

    if ((int)order.size() < n) {
        cout << "IMPOSSIBLE\n";      // unprocessed nodes lie on/behind a cycle
    } else {
        for (int i = 0; i < n; i++)
            cout << order[i] << (i + 1 == n ? '\n' : ' ');
    }
    return 0;
}