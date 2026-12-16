// P13.7 — CSES 1138 "Path Queries" (Chapter 13, §13.7).
// https://cses.fi/problemset/task/1138
//
// Despite the name, this is NOT an arbitrary-path problem: the query
// is the sum of values on the ROOT-to-node path.  The reduction is
// the dual of P13.6, and it teaches the same lesson from the other
// side — decide which side of the query the update lives on:
//
//   rootpath(t) = sum of v_a over ancestors a of t (including t).
//   Setting v_s := x changes rootpath(t) by (x - v_s) for EXACTLY
//   the t in subtree(s) — s is an ancestor of t iff t is in s's
//   subtree.  So: Euler tour -> RANGE ADD on [tin[s], tout[s]],
//   POINT QUERY at tin[t].  A BIT over the difference array does
//   both in O(log n).
//
// Initial values: range-add v_v over [tin[v], tout[v]] for every v
// (O(n log n)); then every point query is a prefix sum.
//
// Input:  n q; values; n-1 edges; q lines "1 s x" or "2 s"
// Output: root-path sum per "2" query, one per line.
#include <iostream>
#include <vector>
using namespace std;

// BIT with range add + point query (difference-array Fenwick)
struct BIT {
    int n;
    vector<long long> t;
    BIT(int n_) : n(n_), t(n_ + 2, 0) {}
    void add(int i, long long v) {
        for (; i <= n; i += i & -i) t[i] += v;
    }
    void range_add(int l, int r, long long v) {
        add(l, v);
        if (r + 1 <= n) add(r + 1, -v);
    }
    long long point(int i) const {
        long long s = 0;
        for (; i > 0; i -= i & -i) s += t[i];
        return s;
    }
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, q;
    if (!(cin >> n >> q)) return 0;
    vector<long long> val(n + 1);
    for (int i = 1; i <= n; i++) cin >> val[i];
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
    vector<int> tin(n + 1, 0), tout(n + 1, 0), parent(n + 1, 0), it(n + 1, 0);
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
            it[u] = start[u];
            tin[u] = timer++;
            stk.push_back(u);
        } else {
            tout[v] = timer - 1;
            stk.pop_back();
        }
    }
    BIT bit(n);
    for (int v = 1; v <= n; v++) bit.range_add(tin[v], tout[v], val[v]);
    while (q--) {
        int type, s;
        cin >> type >> s;
        if (type == 1) {
            long long x;
            cin >> x;
            bit.range_add(tin[s], tout[s], x - val[s]);
            val[s] = x;
        } else {
            cout << bit.point(tin[s]) << '\n';
        }
    }
    return 0;
}
