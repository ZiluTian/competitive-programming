// P15.2 — CSES 1098 "Nim Game II" (https://cses.fi/problemset/task/1098)
// Paraphrased: n heaps; a move removes 1, 2, or 3 sticks from ONE heap;
// the player who removes the last stick WINS. t tests; sum of n <= 2e5.
//
// Solution: bounded subtraction game. A single heap of size x has Grundy
// value x mod 4 (mex over {g(x-1), g(x-2), g(x-3)} cycles 0,1,2,3). The
// sum game is decided by the XOR of the per-heap Grundy values: first
// wins iff XOR of (x_i mod 4) is nonzero. O(n) per test.
#include <iostream>

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    int t;
    if (!(std::cin >> t)) return 0;
    while (t--) {
        int n;
        std::cin >> n;
        int x = 0;
        for (int i = 0; i < n; i++) {
            long long v;
            std::cin >> v;
            x ^= int(v % 4);
        }
        std::cout << (x ? "first" : "second") << '\n';
    }
    return 0;
}
