// P15.9 — CSES 1728 "Inversion Probability" (https://cses.fi/problemset/task/1728)
// Paraphrased: x_i is chosen uniformly at random from [1, r_i]
// independently (1 <= n <= 100, 1 <= r_i <= 100). An inversion is a
// pair a < b with x_a > x_b. What is the EXPECTED NUMBER of
// inversions? Print rounded to six decimal places.
//
// Solution: linearity of expectation over the C(n, 2) pairs — no
// independence between pairs needed (linearity holds unconditionally).
// For the pair (a, b): P(x_a > x_b) = #{(u, v) : u <= r_a, v <= r_b,
// u > v} / (r_a * r_b), and the numerator is sum_{u=1}^{r_a}
// min(u-1, r_b). O(n^2 * max_r) <= 1e6.
// (Official example: n=3, r = 5 2 7 gives 7/10 + 2/7 + 1/14 = 37/35
// = 1.057143.)
#include <cstdio>

int main() {
    int n;
    if (std::scanf("%d", &n) != 1) return 0;
    int r[105];
    for (int i = 0; i < n; i++) std::scanf("%d", &r[i]);
    double ans = 0.0;
    for (int a = 0; a < n; a++) {
        for (int b = a + 1; b < n; b++) {
            long long cnt = 0;  // pairs (u, v), u <= r[a], v <= r[b], u > v
            for (int u = 1; u <= r[a]; u++) cnt += (u - 1 < r[b] ? u - 1 : r[b]);
            ans += (double)cnt / ((double)r[a] * (double)r[b]);
        }
    }
    std::printf("%.6f\n", ans);
    return 0;
}
