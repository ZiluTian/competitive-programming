// P6.2 — solution to Codeforces 313B "Ilya and Queries" (prefix sums on a string).
// Query (l, r): count positions i with l <= i < r and s[i] == s[i+1].
// Build: g++ -std=c++20 -O2 p6_2_ilya_queries.cpp
// Run:   ./a.out < tests/p6_2_ilya_queries.in
#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    string s;
    cin >> s;
    int n = (int)s.size();

    // pre[t] = number of adjacent-equal positions among s[0..t-1] pairs,
    // i.e. pre[t] = #{ j < t : s[j] == s[j+1] }.
    vector<int> pre(n, 0);
    for (int i = 0; i + 1 < n; i++)
        pre[i + 1] = pre[i] + (s[i] == s[i + 1]);

    int m;
    cin >> m;
    while (m--) {
        int l, r;
        cin >> l >> r;  // 1-based, l < r
        // 1-based i in [l, r-1]  <->  0-based pair index j in [l-1, r-2]
        cout << pre[r - 1] - pre[l - 1] << '\n';
    }
    return 0;
}