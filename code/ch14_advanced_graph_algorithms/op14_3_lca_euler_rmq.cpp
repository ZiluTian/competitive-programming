// OP 14.3 — LCA by Euler tour + sparse table (§14.4.3).
// Original problem for this book.  Tested program:
// code/ch14_advanced_graph_algorithms/op14_3_lca_euler_rmq.cpp.
//
// Definition.  A tree with q LCA queries (all given up front).  For
// each query "a b", output the lowest common ancestor.
//
// Input:  n q; then n-1 lines "a b" (tree edges); then q lines "a b"
// Output: the LCA per query, one per line
//
// Solution — the OFFLINE contrast to ref_lifting's binary jumping.
// Flatten the tree into its Euler tour: a walk of 2n-1 vertices that
// visits v once per entry plus once after every returned child.  The
// tour has the property that LCA(a, b) is the SHALLOWEST vertex
// between first[a] and first[b] — so LCA becomes a range-minimum
// query on tour depths, answered by Chapter 6's sparse table in O(1).
// Build O(n log n), query O(1), but the queries must be known up
// front (offline): binary lifting pays O(log n) per query and needs
// nothing pre-known.  Same answers, opposite trade.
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

    // iterative DFS building the Euler tour (entry + post-child returns)
    vector<int> euler, depth(n + 1, 0), first(n + 1, -1);
    vector<int> it(n + 1, 0), par(n + 1, 0), stk;
    vector<char> vis(n + 1, 0);
    vis[1] = 1;
    stk.push_back(1);
    first[1] = 0;
    euler.push_back(1);
    while (!stk.empty()) {
        int v = stk.back();
        if (it[v] < (int)g[v].size()) {
            int u = g[v][it[v]++];
            if (u == par[v] || vis[u]) continue;
            vis[u] = 1;
            par[u] = v;
            depth[u] = depth[v] + 1;
            first[u] = (int)euler.size();
            euler.push_back(u);
            stk.push_back(u);
        } else {
            stk.pop_back();
            if (!stk.empty()) euler.push_back(stk.back());
        }
    }

    // sparse table over euler positions: sparse[j][i] = the position in
    // [i, i + 2^j) whose euler vertex is SHALLOWEST.  Query in O(1):
    // two overlapping windows cover [l, r].
    int L = (int)euler.size();
    int LOG = 1;
    while ((1 << LOG) <= L) LOG++;
    vector<vector<int>> sparse(LOG, vector<int>(L));
    for (int i = 0; i < L; i++) sparse[0][i] = i;
    for (int j = 1; j < LOG; j++)
        for (int i = 0; i + (1 << j) <= L; i++) {
            int a = sparse[j - 1][i];
            int b = sparse[j - 1][i + (1 << (j - 1))];
            sparse[j][i] = depth[euler[a]] <= depth[euler[b]] ? a : b;
        }
    auto log2f = [](int x) { return 31 - __builtin_clz(x); };
    auto rmq = [&](int l, int r) {
        int j = log2f(r - l + 1);
        int a = sparse[j][l];
        int b = sparse[j][r - (1 << j) + 1];
        return depth[euler[a]] <= depth[euler[b]] ? a : b;
    };

    for (int i = 0; i < q; i++) {
        int a, b;
        cin >> a >> b;
        int l = first[a], r = first[b];
        if (l > r) swap(l, r);
        // the shallowest tour vertex in [l, r] IS the LCA
        cout << euler[rmq(l, r)] << "\n";
    }
    return 0;
}