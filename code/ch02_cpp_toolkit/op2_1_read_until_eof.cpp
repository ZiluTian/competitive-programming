// OP 2.1 — Read until EOF 🟢
// Read all integers until end of input; print count, sum, max, min.
// The "read until EOF" idiom: while (cin >> x) — the extraction returns
// the stream, which converts to false at EOF (or on malformed input).
// Fast I/O is set up first because this problem's whole job is reading.
// Scale (by construction): at least one integer, at most 2·10^5 of them,
// each |v| <= 10^9 — so the sum reaches 2·10^14 and needs int64.
#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    long long x;
    long long count = 0, sum = 0;
    long long mx = LLONG_MIN, mn = LLONG_MAX;  // sentinels; input is never empty
    while (cin >> x) {
        ++count;
        sum += x;
        mx = max(mx, x);
        mn = min(mn, x);
    }
    cout << count << ' ' << sum << ' ' << mx << ' ' << mn << '\n';
    return 0;
}