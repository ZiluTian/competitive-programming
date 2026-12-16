// P15.1 — CSES 1730 "Nim Game I" (https://cses.fi/problemset/task/1730)
// Paraphrased: n heaps of sticks; players alternate removing ANY number
// of sticks from ONE heap; the player who removes the last stick WINS.
// Decide the winner under optimal play. t tests; sum of n <= 2e5.
//
// Solution: normal-play Nim. A position is losing (for the player to
// move) iff the XOR of the heap sizes is 0 — Bouton's theorem. A heap
// of size x has Sprague-Grundy value x (moves: x -> any smaller), and
// the XOR of the component values decides the sum game.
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
        for (int i = 0; i < n; i++) {
            long long v;
            std::cin >> v;
            x ^= v;
        }
        std::cout << (x ? "first" : "second") << '\n';
    }
    return 0;
}
