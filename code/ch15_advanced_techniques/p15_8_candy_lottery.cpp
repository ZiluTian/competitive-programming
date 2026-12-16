// P15.8 — CSES 1727 "Candy Lottery" (https://cses.fi/problemset/task/1727)
// Paraphrased: n children (1 <= n <= 100) independently receive a
// uniform random integer in [1, k] (1 <= k <= 100). What is the
// EXPECTED MAXIMUM? Print rounded to six decimal places.
//
// Solution: tail-sum formula for expectation. For a nonnegative
// integer-valued random variable M, E[M] = sum_{v>=1} P(M >= v).
// P(M < v) = ((v-1)/k)^n (all n children below v), so
//   E[M] = sum_{v=1}^{k} (1 - ((v-1)/k)^n) = k - sum_{j=0}^{k-1} (j/k)^n.
// O(k) pow calls. (The official example: n=2, k=3 gives
// 3 - (0 + 1/9 + 4/9) = 22/9 = 2.444444.)
#include <cmath>
#include <cstdio>

int main() {
    int n, k;
    if (std::scanf("%d %d", &n, &k) != 2) return 0;
    double ans = (double)k;
    for (int j = 0; j < k; j++) ans -= std::pow((double)j / (double)k, n);
    std::printf("%.6f\n", ans);
    return 0;
}
