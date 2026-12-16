// P15.3 — CSES 1099 "Stair Game" (https://cses.fi/problemset/task/1099)
// Paraphrased: a staircase of n stairs (numbered 1..n), stair k holds
// p_k balls. A move picks a stair k != 1 with at least one ball and
// moves ANY number of balls from stair k to stair k-1. The player who
// moves last wins; if no move exists, the second player wins. t tests;
// sum of n <= 2e5, p_i <= 1e9.
//
// Solution: staircase Nim. Balls on stair 1 are dead (nothing can move
// them). The position is losing for the mover iff the XOR of the balls
// on the EVEN-numbered stairs (1-based: stair 2, 4, 6, ...) is 0.
//
// Why (mirror strategy): pair the stairs (1,2), (3,4), (5,6), ... —
// each pair is one "decisive" pile (the even stair) plus a tempo pile
// (the odd stair below it). A move from an even stair 2m to 2m-1 is a
// plain Nim move on the decisive pile. A move from an odd stair 2m+1
// to 2m ADDS balls to a decisive pile — but the opponent mirrors it
// immediately by pushing exactly those balls from stair 2m down to
// stair 2m-1, restoring every decisive pile. So the mover who faces
// XOR 0 on the decisive piles always has a restoring reply, and the
// player who runs out of moves first is the one who started from
// XOR != 0. (Indexing trap: CSES numbers stairs from 1 with stair 1
// dead, so the decisive stairs are the EVEN 1-based ones — the
// 0-based "odd stairs" rule of the classical statement.)
// O(n) per test.
#include <iostream>

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    int t;
    if (!(std::cin >> t)) return 0;
    while (t--) {
        int n;
        std::cin >> n;
        long long x = 0;
        for (int i = 1; i <= n; i++) {  // 1-based stair number
            long long v;
            std::cin >> v;
            if (i % 2 == 0) x ^= v;     // decisive: even stairs
        }
        std::cout << (x ? "first" : "second") << '\n';
    }
    return 0;
}
