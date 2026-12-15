// CSES 1084 "Apartments" — https://cses.fi/problemset/task/1084
//
// Match applicants to apartments: applicant with desire x accepts any
// apartment of size in [x-k, x+k]; maximize matched pairs.
// n, m <= 2*10^5, 0 <= k <= 10^9, 1 <= a_i, b_i <= 10^9.
//
// Pattern (greedy two pointers): sort BOTH lists.  Walk them together;
// at each step compare the current apartment b[j] with the current
// applicant's window [a[i]-k, a[i]+k]:
//   - b[j] too small  -> no later (larger) applicant can use it either: skip it
//   - b[j] too large  -> this applicant will never fit anything smaller: skip them
//   - b[j] in window  -> match, advance both
// Every skip is justified by an exchange/monotonicity argument, so the
// matching is maximum.  O(n log n + m log m).
#include <algorithm>
#include <iostream>
#include <vector>

using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, m;
    long long k;
    cin >> n >> m >> k;
    vector<long long> a(n), b(m);
    for (int i = 0; i < n; ++i) cin >> a[i];
    for (int j = 0; j < m; ++j) cin >> b[j];
    sort(a.begin(), a.end());
    sort(b.begin(), b.end());

    int i = 0, j = 0, matched = 0;
    while (i < n && j < m) {
        if (b[j] < a[i] - k) {
            ++j;                          // apartment too small for i (and all later)
        } else if (b[j] > a[i] + k) {
            ++i;                          // applicant wants bigger than any remaining
        } else {
            ++matched;                    // b[j] fits a[i]
            ++i;
            ++j;
        }
    }
    cout << matched << '\n';
    return 0;
}