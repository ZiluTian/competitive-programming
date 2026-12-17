// OP 4.5 — k-term linear recurrence: a_i = c1*a_{i-1} + ... + ck*a_{i-k},
// given a_0..a_{k-1} and n (0 <= n <= 10^18), print a_n mod 1e9+7.
// Constraints: 1 <= k <= 10, 0 <= c_i, a_i <= 10^9.
//
// Companion-matrix exponentiation — the generalization of P4.10's
// 2x2 Fibonacci matrix to any order:
//     [a_i   ]   [c1 c2 ... ck]   [a_{i-1}]
//     [a_{i-1}] = [1  0  ...  0] * [a_{i-2}]  ...
//     [...]        ...               [...]
// so [a_n, ..., a_{n-k+1}]^T = M^{n-k+1} * [a_{k-1}, ..., a_0]^T.
// O(k^3 log n) = 10^3 * 60 ~ 6*10^4 operations for k = 10.  n < k is
// answered directly from the given initial values.
#include <iostream>
#include <vector>
using namespace std;

const long long MOD = 1000000007LL;
int K;

typedef vector<vector<long long>> Mat;

Mat mul(const Mat& A, const Mat& B) {
    Mat C(K, vector<long long>(K, 0));
    for (int i = 0; i < K; i++)
        for (int k = 0; k < K; k++)
            if (A[i][k])
                for (int j = 0; j < K; j++)
                    C[i][j] = (C[i][j] + A[i][k] * B[k][j]) % MOD;
    return C;
}

Mat matpow(Mat M, long long e) {
    Mat R(K, vector<long long>(K, 0));
    for (int i = 0; i < K; i++) R[i][i] = 1;
    while (e > 0) {
        if (e & 1) R = mul(R, M);
        M = mul(M, M);
        e >>= 1;
    }
    return R;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int k;
    if (!(cin >> k)) return 0;
    K = k;
    vector<long long> c(k), a(k);
    for (int i = 0; i < k; i++) cin >> c[i];
    for (int i = 0; i < k; i++) cin >> a[i];
    long long n;
    cin >> n;

    if (n < k) {                         // still in the given prefix
        cout << a[n] % MOD << '\n';
        return 0;
    }
    Mat M(k, vector<long long>(k, 0));
    for (int j = 0; j < k; j++) M[0][j] = c[j] % MOD;
    for (int i = 1; i < k; i++) M[i][i - 1] = 1;

    Mat R = matpow(M, n - k + 1);
    long long ans = 0;                   // R[0] dot [a_{k-1}, ..., a_0]
    for (int j = 0; j < k; j++)
        ans = (ans + R[0][j] * (a[k - 1 - j] % MOD)) % MOD;
    cout << ans << '\n';
}