// CSES 1623 "Apple Division" — https://cses.fi/problemset/task/1623
//
// Split n apples (n <= 20) into two groups minimizing the weight
// difference.  1 <= p_i <= 10^9.
//
// Pattern (subset enumeration — the constraint IS the algorithm): n <= 20
// means 2^20 ~ 10^6 subsets, which the budget swallows.  Enumerate every
// subset by bitmask; a subset with sum s leaves total - s in the other
// group, so the difference is |total - 2s|.  Minimize over all masks.
// (This is the "tiny board -> enumerate the whole space" move from
// Chapter 9 applied to subsets; the meet-in-the-middle of CSES 1628 is
// the same idea scaled up when 2^n stops fitting.)
#include <iostream>
#include <vector>

using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    cin >> n;
    vector<long long> p(n);
    long long total = 0;
    for (int i = 0; i < n; ++i) {
        cin >> p[i];
        total += p[i];
    }

    long long best = total;          // empty subset: difference = total
    for (int mask = 1; mask < (1 << n); ++mask) {
        long long s = 0;
        for (int i = 0; i < n; ++i)
            if (mask & (1 << i)) s += p[i];
        long long diff = total - 2 * s;
        if (diff < 0) diff = -diff;
        if (diff < best) best = diff;
    }
    cout << best << '\n';
    return 0;
}