// OP 2.5 — Bitset set algebra 🟢
// m sets over the universe {0, ..., n-1}; answer q queries about them
// (count, intersection, union, difference, membership).  The point is
// bitset<N>: a fixed-size bit vector whose operations run whole-word —
// &, |, ^, ~, count(), test(), set(), reset(), flip().  bitset's size is
// a COMPILE-TIME constant: the program allocates bitset<100001> and simply
// never touches an index >= n.  That fixed-size requirement is the
// container's one real limitation (§2.3); vector<bool> is the
// runtime-size alternative, at the price of slower whole-word operations.
// Scale: 1 <= n <= 10^5; 1 <= m <= 1000; total elements <= 10^6;
// 1 <= q <= 10^5.
#include <bits/stdc++.h>
using namespace std;

const int N = 100001;  // universe bound — bitset is compile-time sized

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m, q;
    if (!(cin >> n >> m >> q)) return 0;
    vector<bitset<N>> sets(m);
    for (int i = 0; i < m; ++i) {
        int s;
        cin >> s;
        for (int j = 0; j < s; ++j) {
            int x;
            cin >> x;
            sets[i].set(x);
        }
    }
    while (q--) {
        string op;
        cin >> op;
        if (op == "cnt") {
            int i;
            cin >> i;
            cout << sets[i].count() << '\n';
        } else if (op == "inter") {
            int i, j;
            cin >> i >> j;
            cout << (sets[i] & sets[j]).count() << '\n';
        } else if (op == "uni") {
            int i, j;
            cin >> i >> j;
            cout << (sets[i] | sets[j]).count() << '\n';
        } else if (op == "diff") {
            int i, j;
            cin >> i >> j;
            cout << (sets[i] & ~sets[j]).count() << '\n';
        } else {  // "test"
            int i, x;
            cin >> i >> x;
            cout << sets[i].test(x) << '\n';
        }
    }
    return 0;
}