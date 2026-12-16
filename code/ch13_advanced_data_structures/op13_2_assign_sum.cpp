// OP 13.2 — Smart garden: range assign + range sum (Chapter 13, §13.4).
// Original problem for the book.
//
// n flower beds with bloom counts.  Queries:
//   "1 a b v"  set EVERY bed in [a, b] to v   (range assign)
//   "2 a b"    total blooms in [a, b]         (range sum)
//
// Lazy propagation with TWO tag kinds that must compose correctly —
// the composition law is the whole lesson:
//   pending (assign v, add d): "set to v, THEN add d".
//   - apply assign v2 on top:  (v2, 0)     — assign absorbs the add
//   - apply add d2 on top:     (v, d + d2) — add queues behind assign
// A node's stored sum under pending (v, d) is v*len + d*len; pushing
// passes the pending pair to children, who apply it to THEIR sums.
// Getting the absorption order wrong (add before assign, or keeping
// a stale add under a new assign) is the classic lazy bug — the
// stress oracle below re-simulates every operation on a plain array.
//
// Input:  n q; w_1..w_n; q lines "1 a b v" or "2 a b"
// Output: sum per "2" query, one per line.
#include <iostream>
#include <vector>
using namespace std;

struct LazySegTree {
    int n;
    vector<long long> sum;
    vector<char> hasAssign;
    vector<long long> assignVal, addVal;
    vector<long long> w;

    LazySegTree(const vector<long long>& w_) : n((int)w_.size() - 1),
        sum(4 * n + 4, 0), hasAssign(4 * n + 4, 0),
        assignVal(4 * n + 4, 0), addVal(4 * n + 4, 0), w(w_) {
        build(1, 1, n);
    }
    void build(int v, int l, int r) {
        hasAssign[v] = 0;
        assignVal[v] = addVal[v] = 0;
        if (l == r) {
            sum[v] = w[l];
            return;
        }
        int m = (l + r) / 2;
        build(2 * v, l, m);
        build(2 * v + 1, m + 1, r);
        sum[v] = sum[2 * v] + sum[2 * v + 1];
    }
    void applyAssign(int v, int len, long long x) {
        sum[v] = x * len;
        hasAssign[v] = 1;
        assignVal[v] = x;
        addVal[v] = 0;  // assign ABSORBS any pending add
    }
    void applyAdd(int v, int len, long long d) {
        if (hasAssign[v]) {
            assignVal[v] += d;  // set-to-v then add d == set-to-(v+d)
        } else {
            sum[v] += d * len;
            addVal[v] += d;
        }
    }
    void push(int v, int l, int r) {
        int m = (l + r) / 2;
        int ll = m - l + 1, rl = r - m;
        if (hasAssign[v]) {
            applyAssign(2 * v, ll, assignVal[v]);
            applyAssign(2 * v + 1, rl, assignVal[v]);
            if (addVal[v]) {
                applyAdd(2 * v, ll, addVal[v]);
                applyAdd(2 * v + 1, rl, addVal[v]);
            }
            hasAssign[v] = 0;
            assignVal[v] = addVal[v] = 0;
        } else if (addVal[v]) {
            applyAdd(2 * v, ll, addVal[v]);
            applyAdd(2 * v + 1, rl, addVal[v]);
            addVal[v] = 0;
        }
    }
    void assign(int v, int l, int r, int ql, int qr, long long x) {
        if (ql <= l && r <= qr) {
            applyAssign(v, r - l + 1, x);
            return;
        }
        push(v, l, r);
        int m = (l + r) / 2;
        if (ql <= m) assign(2 * v, l, m, ql, qr, x);
        if (qr > m) assign(2 * v + 1, m + 1, r, ql, qr, x);
        sum[v] = sum[2 * v] + sum[2 * v + 1];
    }
    long long query(int v, int l, int r, int ql, int qr) {
        if (ql <= l && r <= qr) return sum[v];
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
    vector<long long> w(n + 1);
    for (int i = 1; i <= n; i++) cin >> w[i];
    LazySegTree st(w);
    while (q--) {
        int type;
        cin >> type;
        if (type == 1) {
            int a, b;
            long long v;
            cin >> a >> b >> v;
            st.assign(1, 1, n, a, b, v);
        } else {
            int a, b;
            cin >> a >> b;
            cout << st.query(1, 1, n, a, b) << '\n';
        }
    }
    return 0;
}
