// P14.9 — CSES 1695 "Police Chase" (Chapter 14, §14.7.3).
// https://cses.fi/problemset/task/1695
//
// Minimum EDGE cut = max flow, with the one modeling trick undirected
// graphs need: each two-way street becomes TWO directed unit arcs,
// a -> b and b -> a, each with its own residual pair.  (One arc per
// street would forbid flow in the b -> a direction entirely.)  Max
// flow = min number of streets whose removal separates 1 from n
// (max-flow min-cut, §14.7.4).  The CUT ITSELF falls out of the
// residual graph: after max flow, BFS from the source over edges with
// residual capacity marks the source side S; every street with one
// endpoint in S and one outside is a crossing edge — and each is
// saturated, so the cut has exactly max-flow many streets.
// The judge accepts ANY minimum cut, so the harness checks with
// tests/p14_9_police_chase.check.py.
//
// Input:  n m; then m lines "a b" (undirected street, 1-based)
// Output: k, then k lines with the k street indices (1-based)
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

    // vertices reachable from s through residual capacity
    vector<char> min_cut_side(int s) {
        vector<char> vis(n + 1, 0);
        queue<int> q;
        vis[s] = 1;
        q.push(s);
        while (!q.empty()) {
            int v = q.front();
            q.pop();
            for (const Edge& e : g[v])
                if (e.cap > 0 && !vis[e.to]) {
                    vis[e.to] = 1;
                    q.push(e.to);
                }
        }
        return vis;
    }
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    if (!(cin >> n >> m)) return 0;
    vector<pair<int, int>> edges(m);
    Dinic din(n);
    for (int i = 0; i < m; i++) {
        int a, b;
        cin >> a >> b;
        edges[i] = {a, b};
        din.add_edge(a, b, 1);  // one directed unit arc...
        din.add_edge(b, a, 1);  // ...plus the opposite one
    }

    long long k = din.max_flow(1, n);
    vector<char> side = din.min_cut_side(1);

    cout << k << "\n";
    for (int i = 0; i < m; i++)
        if (side[edges[i].first] != side[edges[i].second])
            cout << edges[i].first << " " << edges[i].second << "\n";
    return 0;
}
