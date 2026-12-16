// P13.2 — CSES 2206 "Pizzeria Queries" (Chapter 13, §13.2).
// https://cses.fi/problemset/task/2206
//
// Query at building k:  min over j of ( p_j + |j - k| ).  The absolute
// value splits by side:
//   j <= k:  p_j + k - j  =  (p_j - j) + k
//   j >= k:  p_j + j - k  =  (p_j + j) - k
// So each segment-tree node stores TWO aggregates:
//   mnL = min (p_j - j) over its range   (for the left side)
//   mnR = min (p_j + j) over its range   (for the right side)
// and the answer is min( query_mnL(1..k) + k, query_mnR(k..n) - k ).
// Point update p_k := x recomputes both fields on the root path.
//
// This is §13.2's thesis in one problem: the tree must store MORE than
// the obvious aggregate ("min price") — it stores the two shifted
// forms so a distance-penalty query decomposes into two plain range
// minima.  "What must a structure store to answer the query?"
//
// Input:  n q; p_1..p_n; q lines "1 k x" or "2 k"
// Output: min price per "2" query, one per line.
#include <iostream>
#include <vector>
#include <climits>
using namespace std;

const long long INF = (long long)4e18;

struct Node {
    long long mnL, mnR;  // min(p_j - j), min(p_j + j)
};

struct SegTree {
    int n;
    vector<long long> p;  // 1-based prices
    vector<Node> t;

    static Node leaf(long long pj, int j) {
        return {pj - j, pj + j};
    }
    static Node merge(const Node& a, const Node& b) {
        return {min(a.mnL, b.mnL), min(a.mnR, b.mnR)};
    }
    SegTree(const vector<long long>& p_) : n((int)p_.size() - 1), p(p_), t(4 * n + 4) {
        build(1, 1, n);
    }
    void build(int v, int l, int r) {
        if (l == r) {
            t[v] = leaf(p[l], l);
            return;
        }
        int m = (l + r) / 2;
        build(2 * v, l, m);
        build(2 * v + 1, m + 1, r);
        t[v] = merge(t[2 * v], t[2 * v + 1]);
    }
    void update(int v, int l, int r, int pos, long long x) {
        if (l == r) {
            p[l] = x;
            t[v] = leaf(x, l);
            return;
        }
        int m = (l + r) / 2;
        if (pos <= m) update(2 * v, l, m, pos, x);
        else update(2 * v + 1, m + 1, r, pos, x);
        t[v] = merge(t[2 * v], t[2 * v + 1]);
    }
    // range query returning (min mnL, min mnR) over [ql, qr]
    Node query(int v, int l, int r, int ql, int qr) const {
        if (ql <= l && r <= qr) return t[v];
        int m = (l + r) / 2;
        Node res{INF, INF};
        if (ql <= m) res = merge(res, query(2 * v, l, m, ql, qr));
        if (qr > m) res = merge(res, query(2 * v + 1, m + 1, r, ql, qr));
        return res;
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
        int type, k;
        cin >> type >> k;
        if (type == 1) {
            long long x;
            cin >> x;
            st.update(1, 1, n, k, x);
        } else {
            Node left = st.query(1, 1, n, 1, k);   // j <= k
            Node right = st.query(1, 1, n, k, n);  // j >= k
            long long ans = min(left.mnL + k, right.mnR - k);
            cout << ans << '\n';
        }
    }
    return 0;
}
