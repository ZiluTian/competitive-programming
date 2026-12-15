// REFERENCE — Two pointers (Ch. 10 §10.2 template)
//
// The converging-two-pointers template, demonstrated on "Container With
// Most Water": given n heights, pick two vertical lines that together with
// the ground hold the most water; area = min(h[l], h[r]) * (r - l).
//
// Why two pointers is correct: the area is bounded by the SHORTER line, so
// moving the longer line inward can never increase the width-adjusted
// height — only moving the shorter line inward can possibly help.  So we
// always advance the shorter pointer; the optimum is never skipped.
// O(n).  The same skeleton solves Ferris Wheel (1090), Apartments (1084),
// and the pair-counting inside OP 10.8.
#include <algorithm>
#include <iostream>
#include <vector>

using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    cin >> n;
    vector<long long> h(n);
    for (int i = 0; i < n; ++i) cin >> h[i];

    int l = 0, r = n - 1;
    long long best = 0;
    while (l < r) {
        best = max(best, min(h[l], h[r]) * (long long)(r - l));
        if (h[l] < h[r]) ++l;      // the shorter wall bounds the area: move it
        else --r;
    }
    cout << best << '\n';
    return 0;
}