// P11.8 — Concert Tickets (CSES 1091)
// n tickets with prices; m customers arrive in order, each with a maximum
// price; each buys the most expensive ticket not exceeding their maximum
// (tickets are consumed). Print what each customer pays, or -1.
//
// The greedy is forced by the rules — "nearest possible price that does not
// exceed" IS the largest price <= budget — so the algorithmic content is
// the data structure: a multiset with O(log n) predecessor queries. This
// is the problem Ch. 10 §10.1.5 flagged as "not solved there": the pattern
// table sent it to a balanced structure, and this is the solution.
//
// Predecessor idiom: upper_bound(t) gives the first price > t; stepping one
// back (if not begin) gives the largest price <= t.
#include <iostream>
#include <set>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, m;
    cin >> n >> m;
    multiset<long long> tickets;
    for (int i = 0; i < n; ++i) {
        long long h;
        cin >> h;
        tickets.insert(h);
    }

    for (int i = 0; i < m; ++i) {
        long long t;
        cin >> t;
        auto it = tickets.upper_bound(t);     // first price strictly greater than t
        if (it == tickets.begin()) {
            cout << -1 << "\n";               // nothing <= t exists
        } else {
            --it;                             // largest price <= t
            cout << *it << "\n";
            tickets.erase(it);
        }
    }
    return 0;
}
