// ref_lazy — the canonical LAZY segment tree (§13.4).
// Range add + range sum: the two-tag-free classic (one tag kind).
//
// The invariant: t[v] already INCLUDES every tag pending at v; the
// tags at v are still owed to v's children.  push(v) applies v's tag
// to both children; apply(v, d) updates t[v] by d*len and records d.
//
// Input:  n q; a_1..a_n; q lines "1 a b d" or "2 a b"
// Output: range sum per "2" query, one per line.
#include <iostream>
#include <vector>
using namespace std;

struct LazySegTree {
    int n;
    vector<long long> t, tag;
    vector<long long> a;
    LazySegTree(const vector<long long>& a_) : a(a_), n((int)a_.size() - 1),
        t(4 * n + 4, 0), tag(4 * n + 4, 0) {
        build(1, 1, n);
    }
    void build(int v, int l, int r) {
        tag[v] = 0;
        if (l == r) {
            t[v] = a[l];
            return;
        }
        int m = (l + r) / 2;
        build(2 * v, l, m);
        build(2 * v + 1, m + 1, r);
        t[v] = t[2 * v] + t[2 * v + 1];
    }
    void apply(int v, int len, long long d) {
        t[v] += d * len;
        tag[v] += d;
    }
    void push(int v, int l, int r) {
        if (tag[v] == 0) return;
        int m = (l + r) / 2;
        apply(2 * v, m - l + 1, tag[v]);
        apply(2 * v + 1, r - m, tag[v]);
        tag[v] = 0;
    }
    void update(int v, int l, int r, int ql, int qr, long long d) {
        if (ql <= l && r <= qr) {
            apply(v, r - l + 1, d);
            return;
        }
        push(v, l, r);
        int m = (l + r) / 2;
        if (ql <= m) update(2 * v, l, m, ql, qr, d);
        if (qr > m) update(2 * v + 1, m + 1, r, ql, qr, d);
        t[v] = t[2 * v] + t[2 * v + 1];
    }
    long long query(int v, int l, int r, int ql, int qr) {
        if (ql <= l && r <= qr) return t[v];
        push(v, l, r);
        int m = (l + r) / 2;
        long long res = 0;
        if (ql <= m) res += query(2 * v, l, m, ql, qr);
        if (qr > m) res += query(2 * v + 1, m + 1, r, ql, qr);
        return res;
    }
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, q;
    if (!(cin >> n >> q)) return 0;
    vector<long long> a(n + 1);
    for (int i = 1; i <= n; i++) cin >> a[i];
    LazySegTree st(a);
    while (q--) {
        int type;
        cin >> type;
        if (type == 1) {
            int l, r;
            long long d;
            cin >> l >> r >> d;
            st.update(1, 1, n, l, r, d);
        } else {
            int l, r;
            cin >> l >> r;
            cout << st.query(1, 1, n, l, r) << '\n';
        }
    }
    return 0;
}