// P14.2 — CSES 1682 "Flight Routes Check" (Chapter 14, §14.1.5).
// https://cses.fi/problemset/task/1682
//
// "Can every city reach every other city?" is the degenerate SCC
// question: YES iff the whole graph is ONE component.  The cheap
// decision needs no SCC machinery at all — two DFS runs decide it:
// everything reachable from 1, and everything that reaches 1 (a DFS
// from 1 on the REVERSE graph).  Both full <=> strongly connected.
// The witness falls out of whichever run fell short: an unreachable
// w gives (1, w); a node that cannot reach 1 gives (w, 1).
//
// The SCC view is still the right lens (§14.1.4's problem needs the
// components themselves); this problem is where the chapter shows the
// reduction going BOTH ways: the strong structure answers a weak
// question, and the weak question has a weak solution.
//
// Input:  n m; then m lines "a b" (one-way flight a -> b)
// Output: "YES", or "NO" followed by a line "a b" with cities such
//         that a cannot reach b (any valid pair)
#include <iostream>
#include <vector>
using namespace std;

// iterative DFS from s over adjacency list g; marks vis; returns the
// set of reached vertices via vis.
static void dfs_mark(int s, const vector<vector<int>>& g, vector<char>& vis) {
    vector<int> it(g.size(), 0), stk;
    vis[s] = 1;
    stk.push_back(s);
    while (!stk.empty()) {
        int v = stk.back();
        if (it[v] < (int)g[v].size()) {
            int u = g[v][it[v]++];
            if (!vis[u]) { vis[u] = 1; stk.push_back(u); }
        } else {
            stk.pop_back();
        }
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    if (!(cin >> n >> m)) return 0;
    vector<vector<int>> g(n + 1), gr(n + 1);
    for (int i = 0; i < m; i++) {
        int a, b;
        cin >> a >> b;
        g[a].push_back(b);
        gr[b].push_back(a);
    }

    // run 1: what can 1 reach?
    vector<char> vis(n + 1, 0);
    dfs_mark(1, g, vis);
    for (int w = 1; w <= n; w++)
        if (!vis[w]) {
            cout << "NO\n" << 1 << " " << w << "\n";
            return 0;
        }

    // run 2: what can reach 1?  (= DFS from 1 on the reverse graph)
    vis.assign(n + 1, 0);
    dfs_mark(1, gr, vis);
    for (int w = 1; w <= n; w++)
        if (!vis[w]) {
            cout << "NO\n" << w << " " << 1 << "\n";
            return 0;
        }

    cout << "YES\n";
    return 0;
}