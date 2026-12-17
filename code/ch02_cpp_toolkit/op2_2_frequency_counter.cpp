// OP 2.2 — The frequency counter 🟢
// n integers; print the most frequent value (ties -> SMALLEST value) and
// its count.  The three contest implementations — sort, map,
// unordered_map — all answer this; this program uses unordered_map (the
// fastest average case) with reserve() to avoid rehashing while filling.
// The tie rule is resolved by scanning every distinct value and comparing
// (count desc, value asc) — NEVER by iteration order, which is
// UNSPECIFIED for unordered containers (§2.3): a solution that "wins ties
// by first seen" is a solution that changes answer between runs.
// Scale: 1 <= n <= 2·10^5; 1 <= v <= 10^9.
#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    if (!(cin >> n)) return 0;
    unordered_map<long long, long long> freq;
    freq.reserve(n * 2);  // one allocation instead of ~log2(n) rehashes
    for (int i = 0; i < n; ++i) {
        long long v;
        cin >> v;
        ++freq[v];
    }
    long long best_v = 0, best_c = 0;
    for (auto& [v, c] : freq) {
        if (c > best_c || (c == best_c && v < best_v)) {
            best_c = c;
            best_v = v;
        }
    }
    cout << best_v << ' ' << best_c << '\n';
    return 0;
}