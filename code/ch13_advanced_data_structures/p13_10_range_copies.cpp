// P13.10 — CSES 1737 "Range Queries and Copies" (Chapter 13, §13.9).
// https://cses.fi/problemset/task/1737
//
// A list of arrays, each either the initial one or a COPY of an
// earlier one, with point updates and range sums.  Copying naively
// costs O(n) per copy — O(n*q) total, 4*10^10 at the constraints.
// The persistent segment tree makes a copy FREE: a copy is just
// another root pointer; the old and new versions share every node
// they agree on.  Only the O(log n) nodes on an update's path are
// cloned (path copying).  Each of the q operations touches O(log n)
// nodes; total O(q log n) time, O(q log n) memory.
//
// Invariants that make it work:
//   - a version's root never changes; an update RETURNS a new root
//   - untouched children are shared pointers, not copies
//   - node 0 is the null node with sum 0
//
// Input:  n q; t_1..t_n; q lines "1 k a x" / "2 k a b" / "3 k"
// Output: sum per "2" query, one per line.
#include <iostream>
#include <vector>
using namespace std;

struct PersistSegTree {
    vector<int> left, right;
    vector<long long> sum;
    int cnt = 0;
    vector<long long> a;
    int n;

    PersistSegTree(const vector<long long>& a_) : a(a_), n((int)a_.size() - 1) {
        // reserve for build + q updates' worth of path clones
        int reserveNodes = 2 * n + 40 * 200000;
        left.reserve(reserveNodes);
        right.reserve(reserveNodes);
        sum.reserve(reserveNodes);
        left.push_back(0);
        right.push_back(0);
        sum.push_back(0);  // node 0: null, sum = 0
        roots.push_back(build(1, n));
    }
    vector<int> roots;

    int build(int l, int r) {
        int v = (int)sum.size();
        left.push_back(0);
        right.push_back(0);
        sum.push_back(0);
        if (l == r) {
            sum[v] = a[l];
            return v;
        }
        int m = (l + r) / 2;
        int L = build(l, m), R = build(m + 1, r);
        left[v] = L;
        right[v] = R;
        sum[v] = sum[L] + sum[R];
        return v;
    }
    // path-copying point set: returns the NEW root
    int upd(int v, int l, int r, int pos, long long x) {
        int node = (int)sum.size();
        left.push_back(0);
        right.push_back(0);
        sum.push_back(0);
        if (l == r) {
            sum[node] = x;
            return node;
        }
        int m = (l + r) / 2;
        if (pos <= m) {
            left[node] = upd(left[v], l, m, pos, x);
            right[node] = right[v];
        } else {
            left[node] = left[v];
            right[node] = upd(right[v], m + 1, r, pos, x);
        }
        sum[node] = sum[left[node]] + sum[right[node]];
        return node;
    }
    long long query(int v, int l, int r, int ql, int qr) const {
        if (ql <= l && r <= qr) return sum[v];
        int m = (l + r) / 2;
        long long res = 0;
        if (ql <= m) res += query(left[v], l, m, ql, qr);
        if (qr > m) res += query(right[v], m + 1, r, ql, qr);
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
    PersistSegTree pst(a);
    while (q--) {
        int type;
        cin >> type;
        if (type == 3) {
            int k;
            cin >> k;
            int src = pst.roots[k - 1];  // local copy: push_back may
            pst.roots.push_back(src);    // reallocate and dangle refs
        } else {
            int k, pos;
            cin >> k >> pos;
            if (type == 1) {
                long long x;
                cin >> x;
                pst.roots[k - 1] = pst.upd(pst.roots[k - 1], 1, n, pos, x);
            } else {
                int r;
                cin >> r;
                cout << pst.query(pst.roots[k - 1], 1, n, pos, r) << '\n';
            }
        }
    }
    return 0;
}
