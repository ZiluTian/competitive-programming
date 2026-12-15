// CSES 1619 "Restaurant Customers" — https://cses.fi/problemset/task/1619
//
// Maximum number of customers present at any time.  n <= 2*10^5,
// 1 <= a < b <= 10^9, all times distinct.
//
// Pattern (sweep / cumulative events): turn each stay into two events —
// +1 at arrival, -1 at leaving — sort all 2n events by time, and sweep
// a running counter, tracking its maximum.  The counter IS the number
// of customers inside at that moment.  O(n log n).  (Times are distinct
// per the statement; the sort key below still breaks ties arrival-first
// defensively, which is the harmless convention.)
#include <algorithm>
#include <iostream>
#include <vector>

using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    cin >> n;
    vector<pair<long long, int>> events;   // (time, delta)
    events.reserve(2 * n);
    for (int i = 0; i < n; ++i) {
        long long a, b;
        cin >> a >> b;
        events.push_back({a, +1});
        events.push_back({b, -1});
    }
    // sort by time; on equal times process arrivals (+1) before leaves (-1)
    sort(events.begin(), events.end(), [](const auto& u, const auto& v) {
        if (u.first != v.first) return u.first < v.first;
        return u.second > v.second;
    });

    int cur = 0, best = 0;
    for (auto [t, d] : events) {
        cur += d;
        best = max(best, cur);
    }
    cout << best << '\n';
    return 0;
}