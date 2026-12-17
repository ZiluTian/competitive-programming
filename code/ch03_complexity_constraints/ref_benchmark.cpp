// ref_benchmark — the budget model's ground truth: measured rates on THIS
// machine for four loop shapes (§3.1, §3.8).  The chapter quotes these
// numbers with the machine caveat attached; the harness VALIDITY-CHECKS
// them (tests/ref_benchmark.check.py asserts line structure and that each
// rate lies in a plausible band) instead of exact-diffing, because timing
// output is not reproducible by nature.  Run it standalone to see fresh
// numbers on your machine — that is the §3.8 exercise: know YOUR rate.
//
// Design note: the four shapes span the machine's memory hierarchy on
// purpose.  Shapes 1-2 stay cache-resident; shapes 3-4 use a 64 MB array
// (larger than this machine's 32 MB L3 slice) with page-striding and
// random access, so their rates are DRAM/TLB-bound.  The SPREAD between
// fastest and slowest shape is the lesson — "an operation" is not a
// constant, and the budget rules of §3.1 are planning numbers, not
// measurements.
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

// Keep computed results live without dead-code elimination, warning-free:
// a volatile sink forces a real store the optimizer cannot drop.
static volatile ll g_sink;

// One timed run of fn over `work` iterations; prints and returns ops/s.
template <class F>
static double rate(const string& name, ll work, F fn) {
    auto t0 = chrono::steady_clock::now();
    fn(work);
    auto t1 = chrono::steady_clock::now();
    double secs = chrono::duration<double>(t1 - t0).count();
    double r = double(work) / secs;
    printf("%-30s %8.2e ops/s   (%.3f s for %.0e ops)\n",
           name.c_str(), r, secs, double(work));
    return r;
}

int main() {
    printf("benchmark: 4 loop shapes, THIS machine, -O2\n");

    // Shape 1: sequential add over a cache-resident array — the best case.
    // Note the rate: SEVERAL billion per second.  A "simple operation" in
    // an algorithm analysis is not this cheap (vectorization, L1 hits,
    // zero branch mispredicts) — which is why the budget rules count
    // algorithm-level steps, not CPU cycles (§3.1).
    {
        const int M = 1 << 18;                 // 1 MB: L2-resident
        vector<int> a(M, 1);
        rate("seq-add (cache-resident)", 200'000'000, [&](ll w) {
            ll s = 0;
            for (ll i = 0; i < w; ++i) s += a[i & (M - 1)];
            g_sink = s;
        });
    }

    // Shape 2: data-dependent branch over resident data — unpredictable
    // compares cost mispredicts (~15-20 cycles each), still fast.
    {
        const int M = 1 << 18;
        vector<int> a(M);
        mt19937 rng(12345);
        for (int& x : a) x = int(rng() >> 1);  // < 2^31, no sign games
        rate("branchy (unpredictable)", 200'000'000, [&](ll w) {
            ll c = 0;
            for (ll i = 0; i < w; ++i) c += (a[i & (M - 1)] > (1 << 30));
            g_sink = c;
        });
    }

    // Shape 3: DRAM-bound stride — 64 MB array (bigger than this machine's
    // 32 MB L3 slice), touched 8 KB apart: every access is a cache miss
    // AND a new TLB page.  This is the rate class real data structures
    // (pointer chases, big tables) actually pay.
    {
        const int SIZE = 16'000'000;           // 64 MB
        vector<int> a(SIZE, 7);
        rate("strided (8 KB stride, 64 MB)", 20'000'000, [&](ll w) {
            ll s = 0;
            for (ll i = 0; i < w; ++i) s += a[(i * 2048) % SIZE];
            g_sink = s;
        });
    }

    // Shape 4: random access into the same 64 MB — the hash-table /
    // pointer-chase pattern; worst locality of the four.
    {
        const int SIZE = 16'000'000;
        vector<int> a(SIZE, 7);
        rate("random (64 MB)", 20'000'000, [&](ll w) {
            ll s = 0;
            uint64_t x = 88172645463325252ull;
            for (ll i = 0; i < w; ++i) {
                x ^= x << 13; x ^= x >> 7; x ^= x << 17;   // splitmix64
                s += a[x % SIZE];
            }
            g_sink = s;
        });
    }

    printf("note: rates are THIS machine, THIS compiler (-O2), THIS run;\n");
    printf("judges run older, loaded hardware — see Chapter 3 section 3.8.\n");
    return 0;
}
