// Reference implementation — rank displacement (Ch. 9 §9.7, Case Study III)
//
// The teaching twin of p9_9_bubble_rounds: reads an array, computes the
// STABLE target position f(i) of every element, prints the displacements
// i - f(i), and finally the bubble-sort answer max(0, max displacement).
// Run it on small arrays and watch the invariant: only elements that
// must travel LEFT contribute, and each round moves them exactly one
// place.
//
// Input:  n, then n integers.
// Output: line 1: the n displacements (space-separated);
//         line 2: the answer.
#include <algorithm>
#include <iostream>
#include <vector>

using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    cin >> n;
    vector<long long> x(n);
    for (int i = 0; i < n; ++i) cin >> x[i];

    // stable sort: equal values keep their original order (mirrors
    // bubble sort's strict > comparison, which never swaps equals)
    vector<int> order(n);
    for (int i = 0; i < n; ++i) order[i] = i;
    stable_sort(order.begin(), order.end(),
                [&](int a, int b) { return x[a] < x[b]; });

    vector<long long> target(n);
    for (int r = 0; r < n; ++r) target[order[r]] = r;

    long long ans = 0;
    for (int i = 0; i < n; ++i) {
        long long disp = i - target[i];
        cout << disp << " \n"[i == n - 1];
        ans = max(ans, disp);
    }
    cout << max(0LL, ans) << '\n';
    return 0;
}