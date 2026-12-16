// P13.3 — CSES 1143 "Hotel Queries" (Chapter 13, §13.2).
// https://cses.fi/problemset/task/1143
//
// Segment-tree DESCENT: the tree stores the max free-rooms count per
// range; to place a group of r, walk from the root — if the left
// child's max >= r the first fit is in the left half, else in the
// right half.  O(log n) per group instead of O(n) linear scan.  After
// placing, the hotel's count drops by r (a point update on the way
// back up).  If the root's max < r, no hotel fits: print 0.
//
// This is the "find the first position satisfying a predicate"
// pattern — the descent is the segment tree's version of binary
// searching a monotone predicate (§12.2.4's binary search, but the
// predicate lives inside the tree).
//
// Input:  n m; h_1..h_n; r_1..r_m
// Output: assigned hotel per group (0 if none), one per line.
#include <iostream>
#include <vector>
using namespace std;

struct SegTree {
    int n;
    vector<long long> t;  // max over range; t[1] = root
    SegTree(const vector<long long>& a) {
        int m = (int)a.size();
        n = 1;
        while (n < m) n <<= 1;
        t.assign(2 * n, 0);
        for (int i = 0; i < m; i++) t[n + i] = a[i];
        for (int i = n - 1; i >= 1; i--) t[i] = max(t[2 * i], t[2 * i + 1]);
    }
    // point set: position i (0-based) becomes v
    void set(int i, long long v) {
        i += n;
        t[i] = v;
        for (i >>= 1; i >= 1; i >>= 1) t[i] = max(t[2 * i], t[2 * i + 1]);
    }
    // first index i with t-value >= r, or -1; iterative descent
    int first_ge(long long r) {
        if (t[1] < r) return -1;
        int i = 1;
        while (i < n) {
            i <<= 1;
            if (t[i] < r) i |= 1;  // go right
        }
        return i - n;
    }
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    if (!(cin >> n >> m)) return 0;
    vector<long long> h(n);
    for (int i = 0; i < n; i++) cin >> h[i];
    SegTree st(h);
    for (int g = 0; g < m; g++) {
        long long r;
        cin >> r;
        int pos = st.first_ge(r);
        if (pos < 0) {
            cout << 0 << '\n';
        } else {
            cout << pos + 1 << '\n';
            st.set(pos, h[pos] - r);
            h[pos] -= r;
        }
    }
    return 0;
}
