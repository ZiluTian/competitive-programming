// OP 10.2 — Shortest Run (original, Ch. 10 §10.2)
//
// Sliding window on positive numbers.  Given n positive integers and a
// target s, find the length of the shortest contiguous subarray whose sum
// is at least s, or -1 if none exists.
//
// Pattern: with all a_i positive the window sum is monotone, so the
// "expand right, shrink left while still valid" window is correct: every
// time the window meets the target we record its length, then keep
// shrinking from the left to find a shorter valid window ending at r.
// O(n).
//
// Input:  n s   then n positive integers (a_i <= 1e9, s <= 1e9).
// Output: the shortest length, or -1.
#include <iostream>
#include <vector>

using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    long long s;
    cin >> n >> s;
    vector<long long> a(n);
    for (int i = 0; i < n; ++i) cin >> a[i];

    const int INF = 1 << 30;
    int best = INF;
    long long sum = 0;
    int l = 0;
    for (int r = 0; r < n; ++r) {
        sum += a[r];
        while (sum >= s) {          // window valid: record, then shrink more
            best = min(best, r - l + 1);
            sum -= a[l++];
        }
    }
    cout << (best == INF ? -1 : best) << '\n';
    return 0;
}