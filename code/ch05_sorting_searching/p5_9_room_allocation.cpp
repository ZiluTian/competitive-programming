// P5.9 — CSES 1164 "Room Allocation" (https://cses.fi/problemset/task/1164)
// n customers with arrival/departure days [a, b]; a room can be reused by a
// later customer iff the first customer's departure is EARLIER than the
// second's arrival (b1 < a2, strict).  Print the minimum number of rooms k
// and any valid assignment (rooms 1..k, input order).  n <= 2*10^5,
// 1 <= a <= b <= 10^9.  Any valid assignment is accepted; the local harness
// checks with tests/p5_9_room_allocation.check.py (it recomputes k
// independently as the maximum closed-interval overlap).
//
// The chapter's move: SORT BY ARRIVAL, then search a structure of rooms.
// A min-heap keyed by each room's last departure holds the candidate rooms;
// the top is the room that freed up earliest.  For customer (a, b):
//   - if the earliest-free room's last departure < a, REUSE it (pop, push
//     (b, same room));
//   - otherwise open a NEW room.
// Reusing the earliest-free room never costs an extra room: the rooms
// occupied at any arrival moment form a clique in the interval graph, whose
// size is the maximum overlap = the optimum (interval graphs are perfect).
// The heap's comparison key IS the search structure — "is some room free
// before day a?" is answered by ONE peek, the ordered-set lookup of §5.2.
//
// Input:  n, then n lines "a b".
// Output: line 1: k.  line 2: the room of each customer (input order).
#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    cin >> n;
    struct Cust { long long a, b; int id; };
    vector<Cust> c(n);
    for (int i = 0; i < n; ++i) {
        cin >> c[i].a >> c[i].b;
        c[i].id = i;
    }
    // Arrival order; ties broken by departure (any total order works —
    // equal arrivals can reuse nothing from each other anyway).
    sort(c.begin(), c.end(), [](const Cust &p, const Cust &q) {
        if (p.a != q.a) return p.a < q.a;
        return p.b < q.b;
    });

    // (last_departure, room_id); min by last_departure.
    priority_queue<pair<long long, int>, vector<pair<long long, int>>,
                   greater<pair<long long, int>>>
        free_rooms;

    int next_room = 1;
    vector<int> ans(n);
    for (const Cust &cu : c) {
        if (!free_rooms.empty() && free_rooms.top().first < cu.a) {
            auto [dep, room] = free_rooms.top();
            free_rooms.pop();
            ans[cu.id] = room;
            free_rooms.push({cu.b, room});
        } else {
            ans[cu.id] = next_room;
            free_rooms.push({cu.b, next_room});
            ++next_room;
        }
    }
    cout << next_room - 1 << "\n";
    for (int i = 0; i < n; ++i) cout << ans[i] << " \n"[i == n - 1];
    return 0;
}
