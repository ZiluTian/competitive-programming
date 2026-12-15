// OP 9.1 — Binary Ladder (original, Ch. 9 §9.3)
//
// Start at 1.  Each step either doubles the current value or adds 1 to
// it.  Given n (1 <= n <= 10^18), find the minimum number of steps to
// reach exactly n.
//
// Modeling move (simplify: play with small n, then see the structure):
// n = 1 -> 0, 2 -> 1, 3 -> 2, 4 -> 2, 5 -> 3, ...  Writing n in binary,
// every step from the leading 1 is either a doubling (shift left) or a
// doubling plus a +1 (shift and set the bit).  So
//     answer = (bitlength(n) - 1) + (popcount(n) - 1).
#include <iostream>

using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    unsigned long long n;
    cin >> n;
    int bits = 64 - __builtin_clzll(n);          // bitlength, n >= 1
    int ones = __builtin_popcountll(n);
    cout << (bits - 1) + (ones - 1) << '\n';
    return 0;
}