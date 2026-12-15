// P6.9 — solution to CSES 1649 "Dynamic Range Minimum Queries" (segment tree).
//
// Point assignment + range min is the segment tree's home turf:
//  - a sparse table cannot survive the updates,
//  - a Fenwick tree cannot subtract minima (min(l..r) != min(l..x) - min(l..y)).
// This is the same recursive skeleton as segment_tree_preview.cpp with the
// merge changed from + to min and the identity element from 0 to INT_MAX.
//
// Build: g++ -std=c++20 -O2 p6_9_dynamic_range_min.cpp
// Run:   ./a.out < tests/p6_9_dynamic_range_min.in
#include <bits/stdc++.h>
using namespace std;

struct SegTree {
    int n;
    vector<int> t;                  // t[node] = min over the node's interval

    SegTree(const vector<int> &a)
        : n((int)a.size()), t(4 * max(1, (int)a.size())) {
        build(1, 0, n - 1, a);
    }

    void build(int node, int l, int r, const vector<int> &a) {
        if (l == r) { t[node] = a[l]; return; }
        int m = (l + r) / 2;
        build(2 * node, l, m, a);
        build(2 * node + 1, m + 1, r, a);
        t[node] = min(t[2 * node], t[2 * node + 1]);
    }

    void set_at(int node, int l, int r, int pos, int v) {
        if (l == r) { t[node] = v; return; }
        int m = (l + r) / 2;
        if (pos <= m) set_at(2 * node, l, m, pos, v);
        else          set_at(2 * node + 1, m + 1, r, pos, v);
        t[node] = min(t[2 * node], t[2 * node + 1]);
    }

    int query(int node, int l, int r, int ql, int qr) {
        if (qr < l || r < ql) return INT_MAX;      // disjoint -> identity
        if (ql <= l && r <= qr) return t[node];    // covered
        int m = (l + r) / 2;
        return min(query(2 * node, l, m, ql, qr),
                   query(2 * node + 1, m + 1, r, ql, qr));
    }

    void update(int pos, int v) { set_at(1, 0, n - 1, pos, v); }
    int range_min(int l, int r) { return query(1, 0, n - 1, l, r); }
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, q;
    cin >> n >> q;
    vector<int> a(n);
    for (int &x : a) cin >> x;
    SegTree st(a);

    while (q--) {
        int type;
        cin >> type;
        if (type == 1) {
            int k, u;
            cin >> k >> u;
            st.update(k - 1, u);
        } else {
            int l, r;
            cin >> l >> r;
            cout << st.range_min(l - 1, r - 1) << '\n';
        }
    }
    return 0;
}