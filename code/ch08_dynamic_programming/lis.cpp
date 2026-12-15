// lis.cpp — Longest (strictly) Increasing Subsequence length in O(n log n).
//
// Input:  first line n (1 <= n <= 2*10^5); second line n integers (|v| <= 10^9)
// Output: length of the longest strictly increasing subsequence
//
// Patience method: tails[k] = the smallest possible tail value of an
// increasing subsequence of length k+1. tails is always sorted, so each
// new value x is placed by binary search: it extends tails (if >= all)
// or replaces the first tail >= x (tightening that length's best tail).
// NOTE: tails itself is NOT a subsequence of the input — only its length
// is meaningful. For the subsequence itself, store parent pointers.
#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    cin >> n;
    vector<long long> v(n);
    for (auto& x : v) cin >> x;

    vector<long long> tails;
    for (long long x : v) {
        auto it = lower_bound(tails.begin(), tails.end(), x);
        if (it == tails.end()) tails.push_back(x);
        else *it = x;
    }

    cout << tails.size() << "\n";
}
