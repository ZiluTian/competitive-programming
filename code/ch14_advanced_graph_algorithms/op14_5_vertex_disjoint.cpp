// OP 14.5 — Maximum vertex-disjoint paths via node splitting
// (§14.7.5).  Original problem for this book.  Tested program:
// code/ch14_advanced_graph_algorithms/op14_5_vertex_disjoint.cpp.
//
// Definition.  A simple directed graph (at most one edge per ordered
// pair, no self-loops).  Paths are internally vertex-disjoint when
// they share NO vertex except possibly the endpoints.  Report the
// maximum number of internally vertex-disjoint paths from 1 to n.
// (Menger's theorem, vertex form: this equals the minimum number of
// intermediate vertices whose removal disconnects 1 from n.)
//
// Input:  n m; then m lines "a b"
// Output: one integer — the maximum number of vertex-disjoint paths
//
// Solution: NODE SPLITTING.  Every vertex v becomes two nodes,
// v_in = v and v_out = v + n, joined by a unit edge; every graph edge
// a -> b becomes a_out -> b_in with capacity 1.  Source = 1_out,
// sink = n_in, so 1 and n are never "removed" but every intermediate
// vertex carries exactly one unit of capacity — one path per unit of
// flow, by construction.  Max flow (Dinic, §14.7.1) is the answer.
// Menger then gives the minimum vertex cut for free, as the residual
// side of the same computation.
#include <iostream>
#include <vector>
#include <queue>
#include <climits>
#include <algorithm>
using namespace std;

struct Dinic {
    struct Edge {
        int to;
        long long cap;
        int rev;
    };
    int n;
    vector<vector<Edge>> g;
    vector<int> level, iter;
    explicit Dinic(int n) : n(n), g(n + 1), level(n + 1), iter(n + 1) {}

    void add_edge(int a, int b, long long c) {
        g[a].push_back({b, c, (int)g[b].size()});
        g[b].push_back({a, 0, (int)g[a].size() - 1});
    }

    bool bfs(int s, int t) {
        level.assign(n + 1, -1);
        queue<int> q;
        level[s] = 0;
        q.push(s);
        while (!q.empty()) {
            int v = q.front();
            q.pop();
            for (const Edge& e : g[v])
                if (e.cap > 0 && level[e.to] < 0) {
                    level[e.to] = level[v] + 1;
                    q.push(e.to);
                }
        }
        return level[t] >= 0;
    }

    long long dfs(int v, int t, long long f) {
        if (v == t) return f;
        for (int& i = iter[v]; i < (int)g[v].size(); i++) {
            Edge& e = g[v][i];
            if (e.cap > 0 && level[v] < level[e.to]) {
                long long d = dfs(e.to, t, min(f, e.cap));
                if (d > 0) {
                    e.cap -= d;
                    g[e.to][e.rev].cap += d;
                    return d;
                }
            }
        }
        return 0;
    }

    long long max_flow(int s, int t) {
        long long flow = 0;
        while (bfs(s, t)) {
            fill(iter.begin(), iter.end(), 0);
            long long f;
            while ((f = dfs(s, t, LLONG_MAX)) > 0) flow += f;
        }
        return flow;
    }
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    if (!(cin >> n >> m)) return 0;
    // split graph: v_in = v, v_out = v + n  (1-based vertices)
    Dinic din(2 * n);
    for (int v = 2; v <= n - 1; v++)
        din.add_edge(v, v + n, 1);  // intermediate: one unit
    // v = 1: no in->out (source IS 1_out = n + 1)
    // v = n: no in->out (sink IS n_in = n)
    for (int i = 0; i < m; i++) {
        int a, b;
        cin >> a >> b;
        din.add_edge(a + n, b, 1);  // a_out -> b_in
    }
    cout << din.max_flow(n + 1, n) << "\n";
    return 0;
}
