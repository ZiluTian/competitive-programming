// P5.6 — CSES 2169 "Nested Ranges Count" (https://cses.fi/problemset/task/2169)
// For each of n ranges, COUNT how many other ranges it contains and how many
// other ranges contain it.  Same input shape as P5.5 (n <= 2*10^5, no
// duplicates); output is two lines of counts in input order.
//
// P5.5 asked a yes/no question that a prefix/suffix sweep could answer.
// Counting needs ORDER STATISTICS over the ends of the ranges already seen,
// so the sweep grows a Fenwick tree over compressed end-values (§5.3's
// binary-search walk taken INSIDE a structure; Chapter 6 §6.5's tree):
//
//   contains[i] = #{j : start_j >= start_i, end_j <= end_i, j != i}
//   contained[i] = #{j : start_j <= start_i, end_j >= end_i, j != i}
//
// Sort by (start asc, end desc) exactly as in P5.5.  Then:
//   - walking i from RIGHT to LEFT, the inserted set is {j : j > i}; among
//     equal starts the descending-end tiebreak guarantees j < i has end_j >
//     end_i, so contains[i] = #{inserted end <= end_i} — a Fenwick prefix
//     count.  Insert end_i after querying.
//   - walking i from LEFT to RIGHT, the inserted set is {j : j < i};
//     contained[i] = i - #{inserted end < end_i} — the complement prefix
//     count.  Insert end_i after querying.
// Two Fenwick passes, O(n log n).
//
// Input:  n, then n lines "x y".
// Output: line 1: counts of ranges contained BY each range.
//         line 2: counts of ranges CONTAINING each range.
#include <bits/stdc++.h>
using namespace std;

struct Fenwick {
    int n;
    vector<int> t;
    Fenwick(int n) : n(n), t(n + 1, 0) {}
    void add(int i, int v) { for (; i <= n; i += i & -i) t[i] += v; }
    int prefix(int i) const {  // sum of t[1..i]
        int s = 0;
        for (; i > 0; i -= i & -i) s += t[i];
        return s;
    }
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    cin >> n;
    struct Range { long long a, b; int id; };
    vector<Range> r(n);
    for (int i = 0; i < n; ++i) {
        cin >> r[i].a >> r[i].b;
        r[i].id = i;
    }
    sort(r.begin(), r.end(), [](const Range &p, const Range &q) {
        if (p.a != q.a) return p.a < q.a;
        return p.b > q.b;
    });

    // Coordinate-compress the end values.
    vector<long long> ends(n);
    for (int i = 0; i < n; ++i) ends[i] = r[i].b;
    sort(ends.begin(), ends.end());
    ends.erase(unique(ends.begin(), ends.end()), ends.end());
    auto rank_of = [&](long long b) {
        return int(lower_bound(ends.begin(), ends.end(), b) - ends.begin()) + 1;
    };

    vector<int> contains(n, 0), contained(n, 0);

    // Right-to-left pass: contains[i] = #{j > i : end_j <= end_i}.
    {
        Fenwick fw(n);
        for (int i = n - 1; i >= 0; --i) {
            contains[r[i].id] = fw.prefix(rank_of(r[i].b));
            fw.add(rank_of(r[i].b), 1);
        }
    }
    // Left-to-right pass: contained[i] = i - #{j < i : end_j < end_i}.
    {
        Fenwick fw(n);
        for (int i = 0; i < n; ++i) {
            contained[r[i].id] = i - fw.prefix(rank_of(r[i].b) - 1);
            fw.add(rank_of(r[i].b), 1);
        }
    }

    for (int i = 0; i < n; ++i) cout << contains[i] << " \n"[i == n - 1];
    for (int i = 0; i < n; ++i) cout << contained[i] << " \n"[i == n - 1];
    return 0;
}
