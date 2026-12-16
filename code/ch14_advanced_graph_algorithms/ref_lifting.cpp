// ref_lifting — the canonical binary-lifting table (§14.4).
// up[j][v] = the vertex 2^j steps above v (0 = above the root).
// Build: one BFS from the root fills parent/depth; the table is n log n.
// Queries: k-th ancestor (bit decomposition of k) and LCA (lift the
// deeper endpoint to equal depth, then jump both down together while
// their ancestors differ).  O(log n) per query, fully ONLINE — no
// offline preprocessing of the queries (the contrast: OP 14.3).
//
// This is the machinery Chapter 13 §13.8.2 previewed: P13.8's LCA by
// chain climb reused the HLD it already had; binary lifting builds
// its own n log n table and needs no decomposition at all.
//
// Input:  n q; then n-1 lines "a b" (undirected tree edges); then
//         q lines: "1 a b" (LCA of a and b) or "2 v k" (the k-th
//         ancestor of v; 0 if v has fewer than k ancestors)
// Output: one integer per query.
#include <iostream>
#include <vector>
#include <algorithm>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, q;
    if (!(cin >> n >> q)) return 0;
    vector<vector<int>> g(n + 1);
    for (int i = 0; i < n - 1; i++) {
        int a, b;
        cin >> a >> b;
        g[a].push_back(b);
        g[b].push_back(a);
    }

    // iterative BFS from root 1: parent, depth, discovery order
    vector<int> par(n + 1, 0), depth(n + 1, 0), order;
    vector<char> vis(n + 1, 0);
    order.reserve(n);
    vis[1] = 1;
    order.push_back(1);
    for (size_t i = 0; i < order.size(); i++) {
        int v = order[i];
        for (int u : g[v])
            if (!vis[u]) {
                vis[u] = 1;
                par[u] = v;
                depth[u] = depth[v] + 1;
                order.push_back(u);
            }
    }

    int LOG = 1;
    while ((1 << LOG) < n) LOG++;
    LOG++;
    vector<vector<int>> up(LOG, vector<int>(n + 1, 0));
    for (int v = 1; v <= n; v++) up[0][v] = par[v];
    for (int j = 1; j < LOG; j++)
        for (int v = 1; v <= n; v++)
            up[j][v] = up[j - 1][up[j - 1][v]];
    // up[*][0] = 0: the "above the root" sentinel maps to itself.

    auto kth = [&](int v, long long k) {
        if (k >= n) return 0;  // depth < n, so any k >= n is above root
        for (int j = 0; j < LOG; j++)
            if ((k >> j) & 1) v = up[j][v];
        return v;
    };

    auto lca = [&](int a, int b) {
        if (depth[a] < depth[b]) swap(a, b);
        int diff = depth[a] - depth[b];
        for (int j = 0; j < LOG; j++)
            if ((diff >> j) & 1) a = up[j][a];
        if (a == b) return a;
        for (int j = LOG - 1; j >= 0; j--)
            if (up[j][a] != up[j][b]) {
                a = up[j][a];
                b = up[j][b];
            }
        return par[a];
    };

    for (int i = 0; i < q; i++) {
        int type;
        cin >> type;
        if (type == 1) {
            int a, b;
            cin >> a >> b;
            cout << lca(a, b) << "\n";
        } else {
            int v;
            long long k;
            cin >> v >> k;
            cout << kth(v, k) << "\n";
        }
    }
    return 0;
}