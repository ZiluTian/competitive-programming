// P13.8 — CSES 1136 "Counting Paths" (Chapter 13, §13.8).
// https://cses.fi/problemset/task/1136
//
// Static problem: m paths given up front; count, per node, how many
// paths pass through it.  The tree-difference trick turns "add 1 to
// every node on path(a,b)" into four point updates:
//
//   diff[a]++, diff[b]++, diff[lca]--, diff[parent(lca)]--
//
// and then the count at node x is the SUM OF DIFF OVER x's SUBTREE
// (each path's +1s and -1s cancel exactly off its path).  Combined
// with the Euler tour of P13.6, every answer is one range sum.
//
// LCA comes free from the heavy-light decomposition machinery of
// §13.8: climb chains until both nodes share one — O(log n) chains.
// (Binary lifting is the other standard tool; Ch. 14 formalizes it.)
//
// Input:  n m; n-1 edges; m lines "a b"
// Output: n integers — count per node, space-separated.
#include <iostream>
#include <vector>
#include <algorithm>
using namespace std;

struct BIT {
    int n;
    vector<long long> t;
    BIT(int n_) : n(n_), t(n_ + 1, 0) {}
    void add(int i, long long v) {
        for (; i <= n; i += i & -i) t[i] += v;
    }
    long long sum(int i) const {
        long long s = 0;
        for (; i > 0; i -= i & -i) s += t[i];
        return s;
    }
    long long range(int l, int r) const { return sum(r) - sum(l - 1); }
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    if (!(cin >> n >> m)) return 0;
    vector<int> ea(n - 1), eb(n - 1), deg(n + 2, 0);
    for (int e = 0; e < n - 1; e++) {
        cin >> ea[e] >> eb[e];
        deg[ea[e]]++;
        deg[eb[e]]++;
    }
    vector<int> start(n + 2, 0);
    for (int i = 1; i <= n; i++) start[i + 1] = start[i] + deg[i];
    vector<int> adj(max(1, 2 * (n - 1)));
    {
        vector<int> fillPos = start;
        for (int e = 0; e < n - 1; e++) {
            adj[fillPos[ea[e]]++] = eb[e];
            adj[fillPos[eb[e]]++] = ea[e];
        }
    }
    // iterative DFS: parent, depth, order, tin, tout
    vector<int> parent(n + 1, 0), depth(n + 1, 0), order;
    vector<int> tin(n + 1, 0), tout(n + 1, 0), it(n + 1, 0);
    order.reserve(n);
    vector<int> stk;
    stk.reserve(n);
    it[1] = start[1];
    tin[1] = 1;
    stk.push_back(1);
    int timer = 2;
    while (!stk.empty()) {
        int v = stk.back();
        if (it[v] < start[v + 1]) {
            int u = adj[it[v]++];
            if (u == parent[v]) continue;
            parent[u] = v;
            depth[u] = depth[v] + 1;
            it[u] = start[u];
            tin[u] = timer++;
            stk.push_back(u);
            order.push_back(u);
        } else {
            tout[v] = timer - 1;
            stk.pop_back();
        }
    }
    // subtree sizes (reverse DFS order), heavy child
    vector<int> sz(n + 1, 1), heavy(n + 1, 0);
    for (int i = (int)order.size() - 1; i >= 0; i--) {
        int v = order[i];
        sz[parent[v]] += sz[v];
    }
    for (int v = 1; v <= n; v++) {
        int best = 0;
        for (int j = start[v]; j < start[v + 1]; j++) {
            int u = adj[j];
            if (u == parent[v]) continue;
            if (best == 0 || sz[u] > sz[best]) best = u;
        }
        heavy[v] = best;
    }
    // chain decomposition: head[v], pos[v] — iterative, heavy-first
    vector<int> head(n + 1, 0), pos(n + 1, 0);
    {
        int cur = 1;
        vector<pair<int, int>> st2;  // (node, chain head)
        st2.push_back({1, 1});
        while (!st2.empty()) {
            auto [v, h] = st2.back();
            st2.pop_back();
            head[v] = h;
            pos[v] = cur++;
            // push light children first so heavy pops next (LIFO)
            for (int j = start[v]; j < start[v + 1]; j++) {
                int u = adj[j];
                if (u == parent[v] || u == heavy[v]) continue;
                st2.push_back({u, u});
            }
            if (heavy[v]) st2.push_back({heavy[v], h});
        }
    }
    auto lca = [&](int a, int b) {
        while (head[a] != head[b]) {
            if (depth[head[a]] < depth[head[b]]) swap(a, b);
            a = parent[head[a]];
        }
        return depth[a] < depth[b] ? a : b;
    };
    // tree-difference over paths, then subtree sums
    vector<long long> diff(n + 1, 0);
    for (int p = 0; p < m; p++) {
        int a, b;
        cin >> a >> b;
        int l = lca(a, b);
        diff[a]++;
        diff[b]++;
        diff[l]--;
        if (parent[l]) diff[parent[l]]--;
    }
    BIT bit(n);
    for (int v = 1; v <= n; v++) bit.add(tin[v], diff[v]);
    for (int v = 1; v <= n; v++) {
        if (v > 1) cout << ' ';
        cout << bit.range(tin[v], tout[v]);
    }
    cout << '\n';
    return 0;
}
