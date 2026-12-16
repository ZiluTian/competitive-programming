// P13.6 — CSES 1137 "Subtree Queries" (Chapter 13, §13.7).
// https://cses.fi/problemset/task/1137
//
// The Euler-tour reduction: DFS the tree, recording tin[v] on entry
// and tout[v] on exit (the last tin inside v's subtree).  Then the
// subtree of v is EXACTLY the contiguous range [tin[v], tout[v]] of
// the tour array — a tree query becomes a range query on an array,
// answerable by a Fenwick tree:
//   "1 s x": point-set at tin[s] (BIT add of the delta)
//   "2 s":   range sum over [tin[s], tout[s]]
// O(log n) per operation.  This is the Ch. 12 bridge made good:
// §12.6.2's suffix-link reverse-BFS aggregation was a small tree DP;
// the Euler tour is the same idea with a Fenwick tree underneath.
//
// DFS is iterative (n <= 2*10^5 would overflow the call stack).
//
// Input:  n q; values v_1..v_n; n-1 edges; q lines "1 s x" or "2 s"
// Output: subtree sum per "2" query, one per line.
#include <iostream>
#include <vector>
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
    int n, q;
    if (!(cin >> n >> q)) return 0;
    vector<long long> val(n + 1);
    for (int i = 1; i <= n; i++) cin >> val[i];
    // read edges once, build CSR adjacency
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
    // iterative DFS from root 1: tin/tout + parent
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
    // BIT over the tour array: position tin[v] holds val[v]
    BIT bit(n);
    for (int v = 1; v <= n; v++) bit.add(tin[v], val[v]);
    while (q--) {
        int type, s;
        cin >> type >> s;
        if (type == 1) {
            long long x;
            cin >> x;
            bit.add(tin[s], x - val[s]);
            val[s] = x;
        } else {
            cout << bit.range(tin[s], tout[s]) << '\n';
        }
    }
    return 0;
}
