// OP 15.5 — Expected flips until k consecutive heads (original problem).
// Input: k (1 <= k <= 60): a fair coin is flipped repeatedly; output
// the EXPECTED NUMBER of flips until k heads appear in a row, as an
// integer (the answer always is one).
//
// Solution: expectation DP over the run-length state. Let E[j] be the
// expected remaining flips when the current head-run has length j
// (0 <= j < k); E[k] = 0 (done). From state j: one flip, then
//   E[j] = 1 + (1/2) E[j+1] + (1/2) E[0]      (heads extends, tails resets)
// E[0] appears on both sides, so solve the linear system by the
// affine-coefficient trick: write E[j] = c_j + d_j * E[0] with
// c_k = d_k = 0 and
//   c_j = 1 + (1/2) c_{j+1},   d_j = (1/2)(1 + d_{j+1}).
// Unrolling gives exact power-of-two integers; back at j = 0,
// E[0] = c_0 / (1 - d_0). With integer numerators scaled by 2^(k-j)
// (C_j, D_j below) everything is exact in int64 for k <= 60:
//   C_j = 2^(k-j) + C_{j+1},  D_j = 2^(k-j-1) + D_{j+1}.
// The closed form E[0] = 2^(k+1) - 2 is the ORACLE, never coded here:
// k=1 -> 2, k=2 -> 6, k=3 -> 14, k=20 -> 2097150.
#include <iostream>

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    long long k;
    if (!(std::cin >> k)) return 0;
    long long C = 0, D = 0;  // c_k = d_k = 0; iterate j = k-1 .. 0
    for (long long j = k - 1; j >= 0; j--) {
        C += 1LL << (k - j);       // C_j = 2^(k-j) + C_{j+1}
        D += 1LL << (k - j - 1);   // D_j = 2^(k-j-1) + D_{j+1}
    }
    // E[0] = c_0 / (1 - d_0) = C_0 / (2^k - D_0), exact integer division
    std::cout << C / ((1LL << k) - D) << '\n';
    return 0;
}
