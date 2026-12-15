// P6.6 — solution to LeetCode 239 "Sliding Window Maximum" (monotonic deque).
//
// Console format (LeetCode's list-in/list-out API does not exist here):
//   input:  n k, then n integers
//   output: n-k+1 window maxima, space-separated on one line
//
// LeetCode rates this "Hard"; after §6.3.2 it is a direct transcription of
// monotonic_stack.cpp — same deque, same two cleanup rules. It is also
// exactly original problem OP 6.5 (Tide Windows) in §6.9.
//
// Build: g++ -std=c++20 -O2 p6_6_sliding_window_max.cpp
// Run:   ./a.out < tests/p6_6_sliding_window_max.in
#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, k;
    cin >> n >> k;
    vector<int> a(n);
    for (int &x : a) cin >> x;

    deque<int> dq;  // indices; values strictly decreasing front->back
    vector<int> ans;
    for (int i = 0; i < n; i++) {
        // 1. Expire: drop indices that slid out of window [i-k+1, i].
        while (!dq.empty() && dq.front() < i - k + 1) dq.pop_front();
        // 2. Dominate: drop anything <= a[i] from the back.
        while (!dq.empty() && a[dq.back()] <= a[i]) dq.pop_back();
        dq.push_back(i);

        if (i >= k - 1) ans.push_back(a[dq.front()]);  // front = window max
    }

    for (int i = 0; i < (int)ans.size(); i++)
        cout << ans[i] << (i + 1 == (int)ans.size() ? '\n' : ' ');
    return 0;
}
