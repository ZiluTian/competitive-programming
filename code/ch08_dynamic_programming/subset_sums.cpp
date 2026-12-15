// subset_sums.cpp — which sums are reachable? Bitset DP.
// Given coin values, list every sum in [1..X] representable as a subset
// sum of the coins (each coin used at most once).
//
// Input:  first line n and X (1 <= n <= 100, 1 <= X <= 10^6);
//         second line n integers (1 <= c <= 10^6; coins > X are ignored)
// Output: all reachable sums in [1..X], ascending, space-separated
//         (an empty line if none)
//
// The reachable-sums set is a bitset: start with {0}; each coin c shifts
// the whole set by c and ORs it in — "every old sum, plus c".
// std::bitset does the shifting 64 sums at a time: O(n * X / 64).
#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, X;
    cin >> n >> X;
    bitset<1000001> reach;
    reach[0] = 1;
    for (int i = 0; i < n; i++) {
        long long c;
        cin >> c;
        if (c >= 1 && c <= X) reach |= reach << c;
    }

    bool first = true;
    for (int s = 1; s <= X; s++) {
        if (reach[s]) {
            if (!first) cout << ' ';
            cout << s;
            first = false;
        }
    }
    cout << "\n";
}
