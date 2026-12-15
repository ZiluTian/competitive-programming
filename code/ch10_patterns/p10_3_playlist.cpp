// CSES 1141 "Playlist" — https://cses.fi/problemset/task/1141
//
// Longest consecutive run of songs with all-distinct ids.
// n <= 2*10^5, 1 <= k_i <= 10^9.
//
// Pattern (sliding window): the canonical "expand right, shrink left
// while invalid" window.  The window is valid iff no id appears twice;
// a frequency counter tells us when a newly added id breaks validity,
// and we shrink from the left until it is whole again.  Each index is
// added and removed at most once -> O(n) with a hash map.  The window
// only ever grows at the front, so the maximal valid window ending at
// r is exactly [l..r] after the shrink loop.
#include <iostream>
#include <unordered_map>
#include <vector>

using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    cin >> n;
    vector<int> k(n);
    for (int i = 0; i < n; ++i) cin >> k[i];

    unordered_map<int, int> freq;   // id -> times seen in current window
    freq.reserve(n * 2);
    int l = 0, best = 0;
    for (int r = 0; r < n; ++r) {
        ++freq[k[r]];
        while (freq[k[r]] > 1) {    // duplicate inside: shrink from the left
            --freq[k[l]];
            ++l;
        }
        best = max(best, r - l + 1);
    }
    cout << best << '\n';
    return 0;
}