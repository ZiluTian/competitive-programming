// REFERENCE — Sliding window (Ch. 10 §10.2 template)
//
// The expand-right / shrink-left window template, demonstrated on "longest
// subarray with at most K distinct values".
//
// The window [l..r] is maintained VALID at every step: extend r, and while
// the window is invalid, drop elements from the left.  Because validity is
// monotone (a shorter window of a valid one stays valid), the maximal valid
// window ending at r is exactly [l..r] after the shrink loop, so sweeping r
// over the array visits every candidate once.  O(n) with a frequency map.
// Playlist (1141) and OP 10.2 are the same skeleton with a different
// validity test.
#include <algorithm>
#include <iostream>
#include <unordered_map>
#include <vector>

using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, k;
    cin >> n >> k;
    vector<int> a(n);
    for (int i = 0; i < n; ++i) cin >> a[i];

    unordered_map<int, int> freq;   // value -> count inside [l..r]
    int distinct = 0, l = 0, best = 0;
    for (int r = 0; r < n; ++r) {
        if (freq[a[r]]++ == 0) ++distinct;
        while (distinct > k) {      // invalid: shrink from the left
            if (--freq[a[l]] == 0) --distinct;
            ++l;
        }
        best = max(best, r - l + 1);
    }
    cout << best << '\n';
    return 0;
}