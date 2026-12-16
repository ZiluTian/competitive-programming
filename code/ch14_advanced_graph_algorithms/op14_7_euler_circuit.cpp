// OP 14.7 — Directed Euler circuit (§14.9.1).
// Original problem for this book.  Tested program:
// code/ch14_advanced_graph_algorithms/op14_7_euler_circuit.cpp.
//
// Definition.  A directed graph with m >= 1 edges.  An Euler CIRCUIT
// is a closed walk using every edge exactly once.  If one exists,
// print YES followed by the circuit as m lines of edge indices
// (1-based, in traversal order, starting from any edge); otherwise
// print NO.  (The directed-Euler theorem, §14.9.1: a circuit exists
// iff every vertex has in-degree == out-degree AND the edges form one
// connected component — connectivity through the underlying undirected
// view; balance + connectivity together force strong connectivity of
// the edge-carrying part.)
//
// Input:  n m; then m lines "a b" (directed edge a -> b)
// Output: "YES" + m lines of edge indices, or "NO"
//
// Solution: Hierholzer with an explicit stack (§14.9.1): walk edges
// forward, splicing sub-circuits back in as dead ends are hit.  The
// finishing order of vertices, reversed, IS the circuit; here we
// record the ENTERING edge of each finished vertex instead, which is
// the same reversal one level over.  O(n + m).
#include <iostream>
#include <vector>
#include <queue>
#include <algorithm>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    if (!(cin >> n >> m)) return 0;
    vector<vector<pair<int, int>>> g(n + 1);  // (to, edge id 0-based)
    vector<vector<pair<int, int>>> ug(n + 1);  // undirected view
    vector<int> indeg(n + 1, 0), outdeg(n + 1, 0);
    for (int i = 0; i < m; i++) {
        int a, b;
        cin >> a >> b;
        g[a].push_back({b, i});
        ug[a].push_back({b, i});
        ug[b].push_back({a, i});
        outdeg[a]++;
        indeg[b]++;
    }

    // theorem check: balanced + one connected component of edges
    for (int v = 1; v <= n; v++)
        if (indeg[v] != outdeg[v]) {
            cout << "NO\n";
            return 0;
        }
    int start = -1;
    for (int v = 1; v <= n; v++)
        if (outdeg[v] > 0) {
            start = v;
            break;
        }
    // start exists since m >= 1
    {
        vector<char> vis(n + 1, 0);
        queue<int> q;
        vis[start] = 1;
        q.push(start);
        long long seen = 0;  // edges touched
        vector<char> eseen(m, 0);
        while (!q.empty()) {
            int v = q.front();
            q.pop();
            for (auto [u, eid] : ug[v])
                if (!eseen[eid]) {
                    eseen[eid] = 1;
                    seen++;
                    if (!vis[u]) {
                        vis[u] = 1;
                        q.push(u);
                    }
                }
        }
        if (seen != m) {
            cout << "NO\n";
            return 0;
        }
    }

    // Hierholzer, iterative.  Stack frames: (vertex, entering edge).
    // On finishing a vertex, record its entering edge; the reverse of
    // that record is the circuit's edge order.
    vector<int> ptr(n + 1, 0);
    vector<int> sv, se;  // parallel stacks: vertex, entering edge (-1)
    vector<int> rev;
    rev.reserve(m);
    sv.push_back(start);
    se.push_back(-1);
    while (!sv.empty()) {
        int v = sv.back();
        if (ptr[v] < (int)g[v].size()) {
            auto [u, eid] = g[v][ptr[v]++];
            sv.push_back(u);
            se.push_back(eid);
        } else {
            rev.push_back(se.back());
            sv.pop_back();
            se.pop_back();
        }
    }
    // The start vertex finishes LAST, so its sentinel (-1) is the
    // LAST element pushed; the first m entries are the circuit edges
    // in reverse traversal order.  Reverse them in place, keep the
    // sentinel out of the output.
    reverse(rev.begin(), rev.end() - 1);

    cout << "YES\n";
    for (int i = 0; i < m; i++) cout << rev[i] + 1 << "\n";
    return 0;
}
