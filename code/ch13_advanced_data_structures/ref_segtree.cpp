// ref_segtree — the canonical RECURSIVE segment tree (§13.2).
// Point set + range max.  This is the template the chapter builds on:
// build / update / query, each O(log n).
//
// Input:  n q; a_1..a_n; q lines "1 k x" or "2 a b"
// Output: range max per "2" query, one per line.
#include <iostream>
#include <vector>
#include <algorithm>
using namespace std;

struct SegTree {
    int n;
    vector<long long> t;  // 1-based nodes; t[v] = max of node v's range
    SegTree(const vector<long long>& a) : n((int)a.size() - 1), t(4 * n + 4) {
        build(1, 1, n, a);
    }
    void build(int v, int l, int r, const vector<long long>& a) {
        if (l == r) {
            t[v] = a[l];
            return;
        }
        int m = (l + r) / 2;
        build(2 * v, l, m, a);
        build(2 * v + 1, m + 1, r, a);
        t[v] = max(t[2 * v], t[2 * v + 1]);
    }
    void update(int v, int l, int r, int pos, long long x) {
        if (l == r) {
            t[v] = x;
            return;
        }
        int m = (l + r) / 2;
        if (pos <= m) update(2 * v, l, m, pos, x);
        else update(2 * v + 1, m + 1, r, pos, x);
        t[v] = max(t[2 * v], t[2 * v + 1]);
    }
    long long query(int v, int l, int r, int ql, int qr) const {
        if (ql <= l && r <= qr) return t[v];
        int m = (l + r) / 2;
        if (qr <= m) return query(2 * v, l, m, ql, qr);
        if (ql > m) return query(2 * v + 1, m + 1, r, ql, qr);
        return max(query(2 * v, l, m, ql, qr),
                   query(2 * v + 1, m + 1, r, ql, qr));
    }
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, q;
    if (!(cin >> n >> q)) return 0;
    vector<long long> a(n + 1);
    for (int i = 1; i <= n; i++) cin >> a[i];
    SegTree st(a);
    while (q--) {
        int type;
        cin >> type;
        if (type == 1) {
            int k;
            long long x;
            cin >> k >> x;
            st.update(1, 1, n, k, x);
        } else {
            int l, r;
            cin >> l >> r;
            cout << st.query(1, 1, n, l, r) << '\n';
        }
    }
    return 0;
}