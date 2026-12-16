// P14.4 — CSES 1750 "Planets Queries I" (Chapter 14, §14.4.2).
// https://cses.fi/problemset/task/1750
//
// A FUNCTIONAL graph: every planet has exactly one outgoing teleporter,
// so "walk k steps" is a walk along one unique path per start — into a
// cycle, around it, forever.  Binary lifting handles the whole thing
// with no cycle detection at all: up[j][v] = the planet 2^j steps
// ahead, built by the same recurrence as any tree (§14.4.1) — the
// "tree" here is a forest of in-trees hanging off cycles, but lifting
// does not care: the recurrence only needs "the next vertex", which
// every vertex has.  k up to 10^9 < 2^30, so 30 levels suffice.
//
// Input:  n q; then t_1..t_n (teleporter destinations); then q lines
//         "x k"
// Output: the planet reached, one per query
#include <iostream>
#include <vector>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, q;
    if (!(cin >> n >> q)) return 0;
    const int LOG = 30;  // k <= 10^9 < 2^30
    vector<vector<int>> up(LOG, vector<int>(n + 1, 0));
    for (int v = 1; v <= n; v++) {
        cin >> up[0][v];
    }
    for (int j = 1; j < LOG; j++)
        for (int v = 1; v <= n; v++)
            up[j][v] = up[j - 1][up[j - 1][v]];

    for (int i = 0; i < q; i++) {
        int x;
        long long k;
        cin >> x >> k;
        for (int j = 0; j < LOG; j++)
            if ((k >> j) & 1) x = up[j][x];
        cout << x << "\n";
    }
    return 0;
}