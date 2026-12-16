// P13.9 — CSES 2134 "Path Queries II" (Chapter 13, §13.8).
// https://cses.fi/problemset/task/2134
//
// THE heavy-light problem: point updates on node values, queries ask
// the MAX on the path between two arbitrary nodes.  Heavy-light
// decomposition splits the tree into O(log n) chains; each chain is a
// contiguous segment of a base array, so a path a-b is covered by
// O(log n) contiguous segments, and a segment tree over the base
// array answers each in O(log n): O(log^2 n) per query.
//
// The climb: while a and b are on different chains, jump the DEEPER
// chain head to its parent (the whole chain segment head..v is
// queried as one range); when they meet on a chain, one final range
// between the two positions closes the path.
//
// Input:  n q; values v_1..v_n; n-1 edges; q lines "1 s x" or "2 a b"
// Output: path max per "2" query, one per line.
#include <iostream>
#include <vector>
#include <algorithm>
using namespace std;

const long long NEGINF = -(1LL << 60);

struct SegTree {
    int n;  // padded to power of two; leaves at [n, 2n), 0-based positions
    vector<long long> t;
    SegTree(const vector<long long>& base) {  // base is 1-based
        int m = (int)base.size() - 1;
        n = 1;
        while (n < m) n <<= 1;
        t.assign(2 * n, NEGINF);
        for (int i = 0; i < m; i++) t[n + i] = base[i + 1];
        for (int i = n - 1; i >= 1; i--) t[i] = max(t[2 * i], t[2 * i + 1]);
    }
    void set(int i0, long long v) {  // 0-based position
        int i = i0 + n;
        t[i] = v;
        for (i >>= 1; i >= 1; i >>= 1) t[i] = max(t[2 * i], t[2 * i + 1]);
    }
    long long query(int l0, int r0) const {  // 0-based half-open [l0, r0)
        long long res = NEGINF;
        for (int l = l0 + n, r = r0 + n; l < r; l >>= 1, r >>= 1) {
            if (l & 1) res = max(res, t[l++]);
            if (r & 1) res = max(res, t[--r]);
        }
        return res;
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
    vector<int> parent(n + 1, 0), depth(n + 1, 0), order;
    order.reserve(n);
    vector<int> it(n + 1, 0), stk;
    stk.reserve(n);
    it[1] = start[1];
    stk.push_back(1);
    while (!stk.empty()) {
        int v = stk.back();
        if (it[v] < start[v + 1]) {
            int u = adj[it[v]++];
            if (u == parent[v]) continue;
            parent[u] = v;
            depth[u] = depth[v] + 1;
            it[u] = start[u];
            stk.push_back(u);
            order.push_back(u);
        } else {
            stk.pop_back();
        }
    }
    vector<int> sz(n + 1, 1), heavy(n + 1, 0);
    for (int i = (int)order.size() - 1; i >= 0; i--) sz[parent[order[i]]] += sz[order[i]];
    for (int v = 1; v <= n; v++) {
        int best = 0;
        for (int j = start[v]; j < start[v + 1]; j++) {
            int u = adj[j];
            if (u == parent[v]) continue;
            if (best == 0 || sz[u] > sz[best]) best = u;
        }
        heavy[v] = best;
    }
    vector<int> head(n + 1, 0), pos(n + 1, 0);
    {
        int cur = 1;
        vector<pair<int, int>> st2;
        st2.push_back({1, 1});
        while (!st2.empty()) {
            auto [v, h] = st2.back();
            st2.pop_back();
            head[v] = h;
            pos[v] = cur++;
            for (int j = start[v]; j < start[v + 1]; j++) {
                int u = adj[j];
                if (u == parent[v] || u == heavy[v]) continue;
                st2.push_back({u, u});
            }
            if (heavy[v]) st2.push_back({heavy[v], h});
        }
    }
    vector<long long> base(n + 1);
    for (int v = 1; v <= n; v++) base[pos[v]] = val[v];
    SegTree st(base);
    auto path_max = [&](int a, int b) {
        long long res = NEGINF;
        while (head[a] != head[b]) {
            if (depth[head[a]] < depth[head[b]]) swap(a, b);
            res = max(res, st.query(pos[head[a]] - 1, pos[a]));
            a = parent[head[a]];
        }
        res = max(res, st.query(min(pos[a], pos[b]) - 1, max(pos[a], pos[b])));
        return res;
    };
    while (q--) {
        int type;
        cin >> type;
        if (type == 1) {
            int s;
            long long x;
            cin >> s >> x;
            st.set(pos[s] - 1, x);
        } else {
            int a, b;
            cin >> a >> b;
            cout << path_max(a, b) << '\n';
        }
    }
    return 0;
}
