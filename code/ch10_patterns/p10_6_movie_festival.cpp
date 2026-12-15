// CSES 1629 "Movie Festival" — https://cses.fi/problemset/task/1629
//
// Maximum number of mutually non-overlapping intervals (movies) you can
// watch entirely.  n <= 2*10^5, 1 <= a < b <= 10^9.
//
// Pattern (greedy — activity selection): sort by END time and take every
// movie that starts at or after the last chosen end.  Why ending soonest
// is optimal (exchange argument): in any optimal solution, the first
// movie can be replaced by the one ending earliest without losing
// feasibility — it frees the timeline at the earliest possible moment.
// Repeating, the greedy picks are a subset of some optimal solution, so
// greedy is optimal.  O(n log n).  Chapter 11 formalizes this argument.
#include <algorithm>
#include <iostream>
#include <vector>

using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    cin >> n;
    vector<pair<long long, long long>> movies(n);  // (start, end)
    for (int i = 0; i < n; ++i) cin >> movies[i].first >> movies[i].second;

    // sort by end time (second key), then start
    sort(movies.begin(), movies.end(), [](const auto& u, const auto& v) {
        if (u.second != v.second) return u.second < v.second;
        return u.first < v.first;
    });

    int count = 0;
    long long last_end = -1;             // times are >= 1, so -1 is safe
    for (auto [s, e] : movies) {
        if (s >= last_end) {             // fits after everything chosen so far
            ++count;
            last_end = e;
        }
    }
    cout << count << '\n';
    return 0;
}