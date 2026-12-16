// OP 13.1 — Warehouse profits: max subarray sum with point updates
// (Chapter 13, §13.3).  Original problem for the book.
//
// n items each carry a profit p_i (possibly negative).  Queries:
//   "1 k x"  set profit of item k to x
//   "2 a b"  best (maximum) profit of a NON-EMPTY contiguous run of
//            items inside [a, b]
//
// Brute force per query is O((b-a)^2); with n, q <= 10^5 that is
// 10^15.  The segment-tree answer: a node stores the FOUR numbers a
// range needs to answer "best subarray inside me":
//   sum  — total profit
//   pref — best prefix (must start at the left edge)
//   suf  — best suffix
//   best — best subarray anywhere inside
// Merge (left L, right R), in order — this merge is NON-COMMUTATIVE:
//   sum  = L.sum + R.sum
//   pref = max(L.pref, L.sum + R.pref)
//   suf  = max(R.suf, R.sum + L.suf)
//   best = max(L.best, R.best, L.suf + R.pref)   <- the crossing run
// Point update recomputes the root path.  O(log n) per operation.
//
// The chapter's lesson in code: a range structure answers exactly
// the queries whose information fits in the merge.  "Best subarray"
// needs the crossing term L.suf + R.pref, so both halves must be
// stored — and the merge order is part of the data.
//
// Input:  n q; p_1..p_n; q lines "1 k x" or "2 a b"
// Output: best profit per "2" query, one per line.
#include <iostream>
#include <vector>
#include <algorithm>
using namespace std;

const long long NEGINF = -(1LL << 60);

struct Node {
    bool empty = true;
    long long sum = 0, pref = NEGINF, suf = NEGINF, best = NEGINF;
};

Node mergeNode(const Node& L, const Node& R) {
    if (L.empty) return R;
    if (R.empty) return L;
    Node m;
    m.empty = false;  // a merged node is never empty
    m.sum = L.sum + R.sum;
    m.pref = max(L.pref, L.sum + R.pref);
    m.suf = max(R.suf, R.sum + L.suf);
    m.best = max({L.best, R.best, L.suf + R.pref});
    return m;
}

struct SegTree {
    int n;
    vector<Node> t;
    vector<long long> p;
    SegTree(const vector<long long>& p_) : n((int)p_.size() - 1), t(4 * n + 4), p(p_) {
        build(1, 1, n);
    }
    static Node leaf(long long v) {
        Node nd;
        nd.empty = false;
        nd.sum = nd.pref = nd.suf = nd.best = v;
        return nd;
    }
    void build(int v, int l, int r) {
        if (l == r) {
            t[v] = leaf(p[l]);
            return;
        }
        int m = (l + r) / 2;
        build(2 * v, l, m);
        build(2 * v + 1, m + 1, r);
        t[v] = mergeNode(t[2 * v], t[2 * v + 1]);
    }
    void update(int v, int l, int r, int pos, long long x) {
        if (l == r) {
            p[l] = x;
            t[v] = leaf(x);
            return;
        }
        int m = (l + r) / 2;
        if (pos <= m) update(2 * v, l, m, pos, x);
        else update(2 * v + 1, m + 1, r, pos, x);
        t[v] = mergeNode(t[2 * v], t[2 * v + 1]);
    }
    Node query(int v, int l, int r, int ql, int qr) const {
        if (ql <= l && r <= qr) return t[v];
        int m = (l + r) / 2;
        if (qr <= m) return query(2 * v, l, m, ql, qr);
        if (ql > m) return query(2 * v + 1, m + 1, r, ql, qr);
        return mergeNode(query(2 * v, l, m, ql, qr),
                         query(2 * v + 1, m + 1, r, ql, qr));
    }
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, q;
    if (!(cin >> n >> q)) return 0;
    vector<long long> p(n + 1);
    for (int i = 1; i <= n; i++) cin >> p[i];
    SegTree st(p);
    while (q--) {
        int type;
        cin >> type;
        if (type == 1) {
            int k;
            long long x;
            cin >> k >> x;
            st.update(1, 1, n, k, x);
        } else {
            int a, b;
            cin >> a >> b;
            cout << st.query(1, 1, n, a, b).best << '\n';
        }
    }
    return 0;
}
