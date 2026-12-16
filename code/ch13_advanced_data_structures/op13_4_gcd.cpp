// OP 13.4 — GCD queries: point update + range GCD (Chapter 13, §13.3).
// Original problem for the book.
//
// n integers.  Queries:
//   "1 k x"  set a[k] := x
//   "2 a b"  gcd(a[a..b])
//
// Why this is here: GCD is associative and commutative, so a segment
// tree merges it fine — but it has NO inverse (there is no "remove an
// element from a gcd"), which is why the prefix/Fenwick tricks of the
// §13.1.2 merge table do NOT apply.  The table says it directly:
// operations with an inverse get prefix structures; operations without
// them get trees.  GCD is the cleanest example of a merge that is easy
// to compute and impossible to invert.
//
// Input:  n q; a_1..a_n; q lines "1 k x" or "2 a b"
// Output: gcd per "2" query, one per line.
#include <iostream>
#include <vector>
#include <numeric>
using namespace std;

struct SegTree {
    int n;
    vector<long long> t;
    vector<long long> a;
    SegTree(const vector<long long>& a_) : n((int)a_.size() - 1), t(4 * n + 4, 0), a(a_) {
        build(1, 1, n);
    }
    void build(int v, int l, int r) {
        if (l == r) {
            t[v] = a[l];
            return;
        }
        int m = (l + r) / 2;
        build(2 * v, l, m);
        build(2 * v + 1, m + 1, r);
        t[v] = gcd(t[2 * v], t[2 * v + 1]);
    }
    void update(int v, int l, int r, int pos, long long x) {
        if (l == r) {
            a[l] = x;
            t[v] = x;
            return;
        }
        int m = (l + r) / 2;
        if (pos <= m) update(2 * v, l, m, pos, x);
        else update(2 * v + 1, m + 1, r, pos, x);
        t[v] = gcd(t[2 * v], t[2 * v + 1]);
    }
    long long query(int v, int l, int r, int ql, int qr) const {
        if (ql <= l && r <= qr) return t[v];
        int m = (l + r) / 2;
        if (qr <= m) return query(2 * v, l, m, ql, qr);
        if (ql > m) return query(2 * v + 1, m + 1, r, ql, qr);
        return gcd(query(2 * v, l, m, ql, qr), query(2 * v + 1, m + 1, r, ql, qr));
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