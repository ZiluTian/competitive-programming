// CSES 1090 "Ferris Wheel" — https://cses.fi/problemset/task/1090
//
// n children, gondolas hold one or two, total weight <= x; minimize
// gondolas.  n <= 2*10^5.
//
// Pattern (two pointers): sort the weights.  The heaviest child rides
// either alone or with the lightest remaining child — pairing the two
// extremes is never worse (exchange argument: if the heaviest shares a
// gondola, it shares with someone; swapping that someone for the
// lightest keeps feasibility and cannot hurt).  So walk two pointers
// inward: each step the right pointer is consumed (it rides); the left
// pointer joins it iff the pair fits.  O(n log n) for the sort, O(n)
// for the walk.
#include <algorithm>
#include <iostream>
#include <vector>

using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    long long x;
    cin >> n >> x;
    vector<long long> p(n);
    for (int i = 0; i < n; ++i) cin >> p[i];
    sort(p.begin(), p.end());

    int l = 0, r = n - 1, gondolas = 0;
    while (l <= r) {
        ++gondolas;                 // the heaviest remaining child rides
        if (l < r && p[l] + p[r] <= x) ++l;  // ... and the lightest fits along
        --r;
    }
    cout << gondolas << '\n';
    return 0;
}