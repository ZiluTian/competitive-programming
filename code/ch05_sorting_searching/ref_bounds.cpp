// REFERENCE COMPONENT — ref_bounds: the STL bounds family, pinned.
//
// Chapter 5 §5.2's reference: lower_bound, upper_bound, equal_range, and the
// count-in-range identity, demonstrated on ONE fixed sorted array with
// duplicates, with the answers pinned by a fixture.  A hand-rolled pair of
// boundary searches is run alongside and ASSERTED to agree with the STL on
// every query — the component's job is to make the library's exact contract
// (first >=, first >) concrete and to show the hand-rolled loop of OP 5.1
// is the same machine.
//
// The fixed array and every printed number are pinned by
// tests/ref_bounds_demo.out; tests/oracles.py recomputes them with
// Python's bisect module.
//
// Input:  (none — the demo data is built in).  Output: fixed lines.
#include <bits/stdc++.h>
using namespace std;

// Hand-rolled lower_bound / upper_bound (the OP 5.1 loops), used here only
// to cross-check the STL.
int hl_lower(const vector<long long> &a, long long key) {
    int lo = 0, hi = int(a.size());
    while (lo < hi) {
        int mid = lo + (hi - lo) / 2;
        if (a[mid] >= key) hi = mid; else lo = mid + 1;
    }
    return lo;
}
int hl_upper(const vector<long long> &a, long long key) {
    int lo = 0, hi = int(a.size());
    while (lo < hi) {
        int mid = lo + (hi - lo) / 2;
        if (a[mid] > key) hi = mid; else lo = mid + 1;
    }
    return lo;
}

int main() {
    // Sorted, with duplicates and gaps — the shape real inputs have.
    vector<long long> v = {1, 2, 2, 2, 3, 5, 5, 7};

    // (1) Point queries: lower/upper bounds and the == count.
    for (long long x : {2LL, 4LL, 7LL, 8LL}) {
        auto lo = lower_bound(v.begin(), v.end(), x);  // first >= x
        auto hi = upper_bound(v.begin(), v.end(), x);  // first > x
        cout << "x=" << x
             << " lo=" << (lo - v.begin())
             << " hi=" << (hi - v.begin())
             << " cnt=" << (hi - lo)
             << " present=" << (lo != hi) << "\n";
        // Hand-rolled agreement (the fixture would fail otherwise).
        assert(hl_lower(v, x) == int(lo - v.begin()));
        assert(hl_upper(v, x) == int(hi - v.begin()));
    }

    // (2) Range counts: upper_bound(R) - lower_bound(L).
    for (auto [L, R] : {pair<long long, long long>{2, 5}, {1, 1},
                        {6, 6}, {4, 6}}) {
        auto lo = lower_bound(v.begin(), v.end(), L);
        auto hi = upper_bound(v.begin(), v.end(), R);
        cout << "[" << L << "," << R << "] cnt=" << (hi - lo) << "\n";
        assert(hl_upper(v, R) - hl_lower(v, L) == int(hi - lo));
    }

    // (3) equal_range packages the same two iterators.
    auto [e_lo, e_hi] = equal_range(v.begin(), v.end(), 2LL);
    cout << "equal_range(2) = [" << (e_lo - v.begin()) << ","
         << (e_hi - v.begin()) << ")\n";

    cout << "hand-rolled agrees\n";
    return 0;
}
