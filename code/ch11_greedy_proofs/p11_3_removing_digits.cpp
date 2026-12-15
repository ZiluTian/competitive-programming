// P11.3 — Removing Digits (CSES 1637)
// n -> n - (one digit of n), repeat until 0; count the steps.
//
// The move is a choice among the digits of n; the greedy always subtracts
// the LARGEST digit. Optimality: subtracting the largest digit reaches the
// smallest possible value in one step, and f (min steps to reach 0) is
// monotone non-decreasing on the reachable values here, so the one-step
// optimum is the globally optimum first move; induct on n.
//
// NOTE (honesty clause, §11.3): the monotonicity lemma is the subtle part
// of this proof and is NOT obvious — the chapter verifies the greedy
// against an exact DP for every n <= 30000 (the stress script does the
// same on random instances), so the algorithm is empirically airtight even
// where the one-line proof needs care.
#include <iostream>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    long long n;
    cin >> n;

    int steps = 0;
    while (n > 0) {
        long long d = 0;
        long long t = n;
        while (t > 0) {                   // largest digit of n
            d = max(d, t % 10);
            t /= 10;
        }
        n -= d;
        ++steps;
    }
    cout << steps << "\n";
    return 0;
}
