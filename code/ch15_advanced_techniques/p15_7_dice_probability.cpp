// P15.7 — CSES 1725 "Dice Probability" (https://cses.fi/problemset/task/1725)
// Paraphrased: throw a fair six-sided dice n times (1 <= n <= 100);
// what is the probability that the SUM of the outcomes lies in [a, b]
// (1 <= a <= b <= 6n)? Print rounded to six decimal places.
//
// Solution: plain sum-DP over probabilities. p[s] = probability the
// running sum is s after i throws; each throw shifts every outcome by
// 1..6 with probability 1/6. Values stay in [0, 1] (no overflow — the
// counts 6^100 would overflow, the probabilities do not). Answer =
// sum of p[s] for s in [a, b]. O(n * 6n).
#include <cmath>
#include <cstdio>
#include <vector>

int main() {
    int n, a, b;
    if (std::scanf("%d %d %d", &n, &a, &b) != 3) return 0;
    int max_sum = 6 * n;
    std::vector<double> p(max_sum + 1, 0.0);
    p[0] = 1.0;
    for (int i = 0; i < n; i++) {
        std::vector<double> q(max_sum + 1, 0.0);
        for (int s = 0; s <= 6 * i; s++) {
            if (p[s] == 0.0) continue;
            for (int d = 1; d <= 6; d++) q[s + d] += p[s] / 6.0;
        }
        p.swap(q);
    }
    double ans = 0.0;
    for (int s = a; s <= b && s <= max_sum; s++) ans += p[s];
    std::printf("%.6f\n", ans);
    return 0;
}
