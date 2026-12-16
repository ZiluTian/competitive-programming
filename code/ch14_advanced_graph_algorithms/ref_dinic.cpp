// ref_dinic — the canonical Dinic max-flow (§14.7).
// BFS builds a level graph (shortest augmenting-path distances in
// residual edges), DFS pushes a blocking flow through it, repeat
// until the sink is unreachable.  O(V^2 E) worst case, and in
// practice far better; the unit-capacity and small-graph instances
// of this chapter (§14.7.2, §14.7.3) are deep inside its comfort
// zone.
//
// Input:  n m; then m lines "a b c" (directed edge a -> b,
//         capacity c).  Source is 1, sink is n.
// Output: the maximum flow value.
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
        int rev;  // index of the reverse edge in g[to]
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
    Dinic din(n);
    for (int i = 0; i < m; i++) {
        int a, b;
        long long c;
        cin >> a >> b >> c;
        din.add_edge(a, b, c);
    }
    cout << din.max_flow(1, n) << "\n";
    return 0;
}