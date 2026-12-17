// P4.10 — CSES 1722 "Fibonacci Numbers": F_n mod 1e9+7 for n up to
// 10^18.  A linear DP is O(n) — 10^18 iterations is a lifetime.  The
// fix is MATRIX EXPONENTIATION:
//     [F_n   ]   [1 1]^n   [F_1]   [1]
//     [F_{n-1}] = [1 0]   * [F_0] = [0]
// so F_n is the [0][1] entry of [[1,1],[1,0]]^n.  Binary exponentiation
// of the matrix: O(log n) = 60 matrix squarings, each 8 multiplications.
// n = 0 is handled directly (the identity power would give F_0 = 0 via
// entry [0][1] anyway, but the explicit case documents the intent).
#include <iostream>
using namespace std;

const long long MOD = 1000000007LL;

struct Mat {
    long long a[2][2];
};

Mat mul(const Mat& A, const Mat& B) {
    Mat C;
    for (int i = 0; i < 2; i++)
        for (int j = 0; j < 2; j++) {
            long long s = 0;
            for (int k = 0; k < 2; k++)
                s = (s + A.a[i][k] * B.a[k][j]) % MOD;
            C.a[i][j] = s;
        }
    return C;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    long long n;
    if (!(cin >> n)) return 0;
    if (n == 0) {
        cout << 0 << '\n';
        return 0;
    }
    Mat R = {{{1, 0}, {0, 1}}};    // identity
    Mat M = {{{1, 1}, {1, 0}}};
    while (n > 0) {
        if (n & 1) R = mul(R, M);
        M = mul(M, M);
        n >>= 1;
    }
    cout << R.a[0][1] << '\n';     // F_n
}