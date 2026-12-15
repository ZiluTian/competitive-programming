// Ch6 §6.3.2 — Monotonic deque: sliding-window maximum in O(n).
// Build: g++ -std=c++20 -O2 monotonic_stack.cpp
// Run:   ./a.out < tests/monotonic_stack.in
#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, k;
    cin >> n >> k;
    vector<int> a(n);
    for (int &x : a) cin >> x;  // note the &: read into the element, not a copy

    deque<int> dq;  // indices; values strictly decreasing front->back
    vector<int> ans;
    for (int i = 0; i < n; i++) {
        // 1. Drop indices that slid out of window [i-k+1, i].
        while (!dq.empty() && dq.front() < i - k + 1) dq.pop_front();
        // 2. Drop anything <= a[i] from the back: it can never be max
        //    again while a[i] is in the window.
        while (!dq.empty() && a[dq.back()] <= a[i]) dq.pop_back();
        dq.push_back(i);

        if (i >= k - 1) ans.push_back(a[dq.front()]);
    }

    for (int i = 0; i < (int)ans.size(); i++)
        cout << ans[i] << (i + 1 == (int)ans.size() ? '\n' : ' ');
    return 0;
}