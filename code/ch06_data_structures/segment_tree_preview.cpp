// Ch6 §6.7 — Segment tree PREVIEW (full treatment in Ch13).
// Same interface as the Fenwick tree (point add, range sum) to set up
// the comparison. Ch13 covers lazy propagation, min/max, custom merges.
// Build: g++ -std=c++20 -O2 segment_tree_preview.cpp
// Run:   ./a.out < tests/segment_tree_preview.in
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

struct SegTree {
    int n;
    vector<ll> t;  // t[node] = merge over that node's interval

    SegTree(const vector<ll> &a)
        : n((int)a.size()), t(4 * max(1, (int)a.size())) {
        build(1, 0, n - 1, a);
    }

    void build(int node, int l, int r, const vector<ll> &a) {
        if (l == r) {
            t[node] = a[l];
            return;
        }
        int m = (l + r) / 2;
        build(2 * node, l, m, a);
        build(2 * node + 1, m + 1, r, a);
        t[node] = t[2 * node] + t[2 * node + 1];
    }
    void add(int node, int l, int r, int pos, ll v) {
        if (l == r) {
            t[node] += v;
            return;
        }
        int m = (l + r) / 2;
        if (pos <= m) add(2 * node, l, m, pos, v);
        else          add(2 * node + 1, m + 1, r, pos, v);
        t[node] = t[2 * node] + t[2 * node + 1];
    }
    ll sum(int node, int l, int r, int ql, int qr) {
        if (qr < l || r < ql) return 0;            // disjoint
        if (ql <= l && r <= qr) return t[node];    // fully covered
        int m = (l + r) / 2;
        return sum(2 * node, l, m, ql, qr)
             + sum(2 * node + 1, m + 1, r, ql, qr);
    }

    void update(int pos, ll v) { add(1, 0, n - 1, pos, v); }
    ll query(int l, int r) { return sum(1, 0, n - 1, l, r); }
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, q;
    cin >> n >> q;
    vector<ll> a(n);
    for (int i = 0; i < n; i++) cin >> a[i];
    SegTree st(a);

    while (q--) {
        int type;
        cin >> type;
        if (type == 1) {
            int p;
            ll v;
            cin >> p >> v;
            st.update(p - 1, v);
        } else {
            int l, r;
            cin >> l >> r;
            cout << st.query(l - 1, r - 1) << '\n';
        }
    }
    return 0;
}