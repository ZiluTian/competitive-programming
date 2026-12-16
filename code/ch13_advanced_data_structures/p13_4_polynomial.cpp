// P13.4 — CSES 1736 "Polynomial Queries" (Chapter 13, §13.4).
// https://cses.fi/problemset/task/1736
//
// Update: add 1, 2, 3, ... to positions a, a+1, b  (an arithmetic
// progression over a range).  Query: range sum.  O(n*q) brute force
// dies at 2*10^5 * 2*10^5 = 4*10^10; the fix is a lazy segment tree
// whose tag is an ABSOLUTE LINEAR function:
//
//   tag (alpha, beta): add alpha*i + beta to position i.
//
// Why absolute: two tags compose by componentwise addition
// (alpha1+alpha2, beta1+beta2), and pushing a tag to a child needs no
// coordinate correction — the child is in the same absolute frame.
// Applying a tag to node [l,r] updates its stored sum by
//   alpha * (l+r)*(r-l+1)/2  +  beta * (r-l+1).
// The update "add 1,2,3,... from a" is the single tag (alpha=1,
// beta=1-a) applied over [a,b]: position i receives i - a + 1.
//
// Overflow budget: values <= 10^6 + q*n ~ 4*10^10 per position;
// sums over n positions <= 8*10^15 — fits int64 (9.2*10^18).
//
// Input:  n q; t_1..t_n; q lines "1 a b" or "2 a b"
// Output: sum per "2" query, one per line.
#include <iostream>
#include <vector>
using namespace std;

struct LazySegTree {
    int n;
    vector<long long> sum;   // sum over node range (with tag applied)
    vector<long long> alpha, beta;  // pending absolute-linear tag
    vector<long long> a;     // 1-based values (for build)

    LazySegTree(const vector<long long>& a_) : n((int)a_.size() - 1),
        sum(4 * n + 4, 0), alpha(4 * n + 4, 0), beta(4 * n + 4, 0), a(a_) {
        build(1, 1, n);
    }
    void build(int v, int l, int r) {
        alpha[v] = beta[v] = 0;
        if (l == r) {
            sum[v] = a[l];
            return;
        }
        int m = (l + r) / 2;
        build(2 * v, l, m);
        build(2 * v + 1, m + 1, r);
        sum[v] = sum[2 * v] + sum[2 * v + 1];
    }
    // apply tag (al, be) to node v covering [l, r]
    void apply(int v, int l, int r, long long al, long long be) {
        long long len = r - l + 1;
        // sum of i over [l,r] = (l+r)*len/2
        sum[v] += al * ((long long)(l + r) * len / 2) + be * len;
        alpha[v] += al;
        beta[v] += be;
    }
    void push(int v, int l, int r) {
        if (alpha[v] == 0 && beta[v] == 0) return;
        int m = (l + r) / 2;
        apply(2 * v, l, m, alpha[v], beta[v]);
        apply(2 * v + 1, m + 1, r, alpha[v], beta[v]);
        alpha[v] = beta[v] = 0;
    }
    void update(int v, int l, int r, int ql, int qr, long long al, long long be) {
        if (ql <= l && r <= qr) {
            apply(v, l, r, al, be);
            return;
        }
        push(v, l, r);
        int m = (l + r) / 2;
        if (ql <= m) update(2 * v, l, m, ql, qr, al, be);
        if (qr > m) update(2 * v + 1, m + 1, r, ql, qr, al, be);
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
    vector<long long> a(n + 1);
    for (int i = 1; i <= n; i++) cin >> a[i];
    LazySegTree st(a);
    while (q--) {
        int type, l, r;
        cin >> type >> l >> r;
        if (type == 1) {
            // position i gets (i - l + 1) = 1*i + (1 - l)
            st.update(1, 1, n, l, r, 1, 1 - (long long)l);
        } else {
            cout << st.query(1, 1, n, l, r) << '\n';
        }
    }
    return 0;
}
