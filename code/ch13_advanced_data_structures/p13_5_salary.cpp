// P13.5 — CSES 1144 "Salary Queries" (Chapter 13, §13.6).
// https://cses.fi/problemset/task/1144
//
// The query is over VALUES, not positions: "count employees whose
// salary lies in [a,b]".  Two tools fit (§13.6 compares them):
//   - sqrt decomposition over the value axis, or
//   - a Fenwick tree over COMPRESSED values.
// This solution takes the Fenwick route: every salary and every query
// endpoint is compressed to a rank; the BIT stores how many employees
// sit at each rank.  "! k x" moves one count from the old rank to the
// new; "? a b" is prefix(upper(b)) - prefix(first >= a).  O(log n)
// per operation after O((n+q) log(n+q)) compression.
//
// Input:  n q; salaries; q lines "! k x" or "? a b"
// Output: count per "? " query, one per line.
#include <iostream>
#include <vector>
#include <algorithm>
using namespace std;

struct BIT {
    int n;
    vector<long long> t;
    BIT(int n_) : n(n_), t(n_ + 1, 0) {}
    void add(int i, long long v) {
        for (; i <= n; i += i & -i) t[i] += v;
    }
    long long sum(int i) const {
        long long s = 0;
        for (; i > 0; i -= i & -i) s += t[i];
        return s;
    }
    long long range(int l, int r) const {  // [l, r], 1-based
        if (l > r) return 0;
        return sum(r) - sum(l - 1);
    }
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, q;
    if (!(cin >> n >> q)) return 0;
    vector<long long> sal(n + 1);
    vector<long long> vals;
    vals.reserve(2 * n + 2 * q);
    for (int i = 1; i <= n; i++) {
        cin >> sal[i];
        vals.push_back(sal[i]);
    }
    // query: type '!' -> (k, x); type '?' -> (a, b)
    vector<char> type(q);
    vector<int> qa(q), qb(q);
    vector<long long> qx(q);
    for (int i = 0; i < q; i++) {
        cin >> type[i] >> qa[i];
        if (type[i] == '!') {
            cin >> qx[i];
            vals.push_back(qx[i]);
        } else {
            cin >> qb[i];
            vals.push_back(qa[i]);
            vals.push_back(qb[i]);
        }
    }
    sort(vals.begin(), vals.end());
    vals.erase(unique(vals.begin(), vals.end()), vals.end());
    auto first_ge = [&](long long v) {  // 1-based rank of first val >= v
        return (int)(lower_bound(vals.begin(), vals.end(), v) - vals.begin()) + 1;
    };
    int V = (int)vals.size();
    BIT bit(V);
    vector<int> cur(n + 1, 0);
    for (int i = 1; i <= n; i++) {
        cur[i] = first_ge(sal[i]);  // salaries are in vals, so exact
        bit.add(cur[i], 1);
    }
    for (int i = 0; i < q; i++) {
        if (type[i] == '?') {
            int lo = first_ge(qa[i]);          // first rank with val >= a
            int hi = first_ge(qb[i] + 1) - 1;  // last rank with val <= b
            cout << bit.range(lo, hi) << '\n';
        } else {
            int nr = first_ge(qx[i]);
            bit.add(cur[qa[i]], -1);  // remove employee's old rank
            bit.add(nr, 1);           // insert new rank
            cur[qa[i]] = nr;
        }
    }
    return 0;
}
