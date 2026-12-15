// Ch6 §6.3.1 — Monotonic stack: next strictly greater element, O(n).
// Build: g++ -std=c++20 -O2 next_greater_element.cpp
// Run:   ./a.out < tests/next_greater_element.in
#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    cin >> n;
    vector<int> a(n);
    for (int &x : a) cin >> x;  // note the &: read into the element, not a copy

    vector<int> ans(n, -1);
    stack<int> st;  // indices; values strictly increasing bottom->top
    for (int i = n - 1; i >= 0; i--) {
        while (!st.empty() && a[st.top()] <= a[i]) st.pop();
        if (!st.empty()) ans[i] = a[st.top()];
        st.push(i);
    }

    for (int i = 0; i < n; i++)
        cout << ans[i] << (i + 1 == n ? '\n' : ' ');
    return 0;
}