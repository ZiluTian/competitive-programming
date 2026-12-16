// OP 15.7 — Binary search on the reals: paint the fence (original
// problem). Input: n (1 <= n <= 2e5), k (0 <= k <= 1e9, INTEGER units
// of paint), then n integers h_i (1 <= h_i <= 1e9): the current plank
// heights. One unit of paint raises any plank by exactly 1; paint may
// be split fractionally across planks in the sense that the FINAL
// heights are real numbers and the total added is at most k. Output
// the maximum achievable MINIMUM height, rounded to six decimal
// places.
//
// Solution: the answer is a REAL number, so binary search runs on the
// reals. Predicate: cost(t) = sum_i max(0, t - h_i) <= k is monotone
// (decreasing feasibility in t); t* = max{ t : cost(t) <= k }. Bisect
// [0, max_h + k] for 100 iterations — the interval halves 2^100 times,
// far below the 1e-6 output precision; no epsilon-tuned loop. The sum
// accumulates in long double (n * 2e9 = 4e14 exceeds int32; double
// would carry ~0.04 absolute error on the cost, long double ~1e-5).
// (The exact optimum is a rational with denominator <= n: t* solves
// j*t - (sum of the j smallest heights) = k for the j planks that end
// up below t* — the stress oracle enumerates those candidates exactly
// with Fractions.)
#include <cstdint>
#include <cstdio>
#include <vector>

int main() {
    int n;
    long long k;
    if (std::scanf("%d %lld", &n, &k) != 2) return 0;
    std::vector<long long> h(n);
    long long max_h = 0;
    for (int i = 0; i < n; i++) {
        std::scanf("%lld", &h[i]);
        if (h[i] > max_h) max_h = h[i];
    }
    double lo = 0.0, hi = (double)max_h + (double)k;  // t* <= max_h + k
    for (int it = 0; it < 100; it++) {
        double mid = lo + (hi - lo) / 2.0;
        long double cost = 0.0L;
        for (int i = 0; i < n; i++)
            if ((long double)mid > (long double)h[i])
                cost += (long double)mid - (long double)h[i];
        if (cost <= (long double)k)
            lo = mid;
        else
            hi = mid;
    }
    std::printf("%.6f\n", lo);
    return 0;
}
