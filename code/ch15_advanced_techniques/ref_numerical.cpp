// REF — Numerical methods: binary search on reals + ternary search
// (reference component for Ch. 15 §15.7). Three demonstrations, each
// with a closed-form answer, so the output is a fixture that pins the
// precision discipline of the whole section:
//
//   1. MONOTONE root: x^3 + x = 100 on [0, 100]. Bisection on the
//      real line: f(mid) < 0 -> lo = mid else hi = mid. Fixed 200
//      iterations shrink any initial interval below double precision;
//      no epsilon-tuned loop, no while (hi - lo > eps) that can spin
//      forever on plateaus.
//   2. CONVEX minimum: x^2 - 4x + 7 on [0, 10] — ternary search (the
//      minimum is 3 at x = 2 exactly).
//   3. UNIMODAL maximum: x * e^{-x} on [0, 10] — ternary search (the
//      maximum is 1/e at x = 1 exactly).
//
// Ternary search needs STRICT unimodality on the interval: flat
// stretches (plateaus) break it — m1 and m2 compare equal and the
// interval shrinks toward the wrong end. The reference prints the
// found point AND the value; both are pinned.
#include <cmath>
#include <cstdio>

// (1) bisection on a strictly increasing f
double bisect_root(double lo, double hi) {
    for (int it = 0; it < 200; it++) {
        double mid = lo + (hi - lo) / 2.0;
        double f = mid * mid * mid + mid - 100.0;
        if (f < 0.0)
            lo = mid;
        else
            hi = mid;
    }
    return lo + (hi - lo) / 2.0;
}

// (2) ternary search for the minimum of a strictly convex f
double ternary_min(double lo, double hi) {
    for (int it = 0; it < 200; it++) {
        double m1 = lo + (hi - lo) / 3.0;
        double m2 = hi - (hi - lo) / 3.0;
        double f1 = m1 * m1 - 4.0 * m1 + 7.0;
        double f2 = m2 * m2 - 4.0 * m2 + 7.0;
        if (f1 < f2)
            hi = m2;
        else
            lo = m1;
    }
    return lo + (hi - lo) / 2.0;
}

// (3) ternary search for the maximum of a strictly unimodal f
double ternary_max(double lo, double hi) {
    for (int it = 0; it < 200; it++) {
        double m1 = lo + (hi - lo) / 3.0;
        double m2 = hi - (hi - lo) / 3.0;
        double f1 = m1 * std::exp(-m1);
        double f2 = m2 * std::exp(-m2);
        if (f1 > f2)
            hi = m2;  // peak cannot be right of m2
        else
            lo = m1;  // peak cannot be left of m1
    }
    return lo + (hi - lo) / 2.0;
}

int main() {
    double root = bisect_root(0.0, 100.0);
    std::printf("root %.6f\n", root);

    double xmin = ternary_min(0.0, 10.0);
    std::printf("min %.6f %.6f\n", xmin, xmin * xmin - 4.0 * xmin + 7.0);

    double xmax = ternary_max(0.0, 10.0);
    std::printf("max %.6f %.6f\n", xmax, xmax * std::exp(-xmax));
    return 0;
}
