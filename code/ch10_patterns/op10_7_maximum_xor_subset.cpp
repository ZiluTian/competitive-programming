// OP 10.7 — Maximum XOR Subset (original, Ch. 10 §10.6)
//
// Bit manipulation — the XOR linear basis.  Given n integers (< 2^30),
// choose any subset and maximize its XOR.
//
// Pattern: build a linear basis over GF(2) by Gaussian elimination — each
// value is reduced against the basis's leading bits; if it reduces to 0 it
// was redundant, otherwise it becomes a new basis vector.  The basis has
// at most 30 vectors and spans every subset XOR.  Then greedily maximize:
// take a basis vector whenever XORing it in increases the result (process
// from the highest bit down).  O(n log(max) + 30^2).  This is the "XOR
// game" tool; CSES 3191 is the same problem.
//
// Input:  n   then n integers (0 <= x_i < 2^30).
// Output: the maximum subset XOR.
#include <array>
#include <iostream>
#include <vector>

using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    cin >> n;
    const int BITS = 30;
    vector<int> basis(BITS, 0);        // basis[b]: vector with leading bit b

    for (int i = 0; i < n; ++i) {
        int v;
        cin >> v;
        for (int b = BITS - 1; b >= 0; --b) {
            if (!((v >> b) & 1)) continue;
            if (basis[b] == 0) {       // new independent leading bit
                basis[b] = v;
                v = 0;
                break;
            }
            v ^= basis[b];              // cancel the leading bit, keep reducing
        }
    }

    int result = 0;
    for (int b = BITS - 1; b >= 0; --b)
        if (basis[b] && ((result ^ basis[b]) > result))
            result ^= basis[b];         // taking it strictly increases result
    cout << result << '\n';
    return 0;
}