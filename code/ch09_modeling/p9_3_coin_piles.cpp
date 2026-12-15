// CSES 1754 "Coin Piles" — https://cses.fi/problemset/task/1754
//
// Two piles (a, b); a move removes (1, 2) or (2, 1).  Can both piles be
// emptied?  t <= 10^5 queries, 0 <= a, b <= 10^9 — simulation is out.
//
// Modeling move (simplify, then prove): play small cases, guess the
// invariant, then prove it by solving the move-count equations.  If x
// moves of type (1, 2) and y of type (2, 1) empty the piles:
//     x + 2y = a,   2x + y = b
//     =>  x = (2b - a) / 3,   y = (2a - b) / 3.
// A solution exists iff both are non-negative integers, i.e.
//     (a + b) % 3 == 0   (integrality: 2b - a = 3b - (a + b))
//     a <= 2b  and  b <= 2a   (non-negativity).
// Verified against exhaustive BFS reachability on a 41x41 grid (Ch. 9
// harness: tests/make_fixtures.py oracle coin_bfs).
#include <iostream>

using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int t;
    cin >> t;
    while (t--) {
        long long a, b;
        cin >> a >> b;
        bool ok = (a + b) % 3 == 0 && a <= 2 * b && b <= 2 * a;
        cout << (ok ? "YES" : "NO") << '\n';
    }
    return 0;
}