// P15.5 — CSES 2208 "Another Game" (https://cses.fi/problemset/task/2208)
// Paraphrased: n heaps of coins; a move selects SOME (nonempty) subset
// of the nonempty heaps and removes one coin from each selected heap.
// The player who removes the last coin WINS. t tests; sum of n <= 2e5.
//
// Solution (found by brute force, then proved): the position is losing
// for the mover iff EVERY heap is even.
// Proof (two directions):
//  - From an all-even position, every move removes one coin from at
//    least one heap, so the result has at least one odd heap.
//  - From a position with at least one odd heap, remove one coin from
//    EVERY odd heap (a legal nonempty subset) — the result is
//    all-even.
// The terminal position (all heaps empty) is all-even, so by induction
// all-even = losing, some-odd = winning. First wins iff any x_i is odd.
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
        bool any_odd = false;
        for (int i = 0; i < n; i++) {
            long long v;
            std::cin >> v;
            if (v & 1LL) any_odd = true;
        }
        std::cout << (any_odd ? "first" : "second") << '\n';
    }
    return 0;
}
