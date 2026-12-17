// ub5_uninitialized.cpp — §2.6 demo 5: reading an uninitialized local.
//
// A local (stack) variable has INDETERMINATE value until assigned — C++
// does not zero it the way a global or a value-initializing `new T()`
// would.  Reading it is UB.  The pattern below is the classic contest bug:
// loop over data, assign inside a conditional, use the result AFTER the
// loop — with no guarantee the loop ever assigned.
//
// This is the ONE bug class of the five that no sanitizer here catches:
// AddressSanitizer tracks memory validity, not initialization, and
// UBSan's supported checks don't include indeterminate reads (that would
// be MemorySanitizer, which needs an instrumented libc++ and is
// impractical with system GCC — verified: this file compiled with
// -fsanitize=address,undefined runs silently on the bad path).  What
// catches it is the COMPILER: g++ 13.3 at -O2 with -Wall -Wextra emits
//   warning: 'best' may be used uninitialized [-Wmaybe-uninitialized]
// (run_ub_demos.sh builds it exactly that way and shows the warning).
// Two more traps it teaches, both verified against this toolchain:
//   - the warning needs a REAL compile: -fsyntax-only never runs the
//     optimization passes the analysis lives in, so it stays silent;
//   - at runtime the garbage is whatever the stack slot held from its last
//     use — here, five consecutive runs of the -O2 build printed -2, the
//     leftover of the input vector's last element reusing the slot.  The
//     value is a memory relic, not a computed one: a smoke test on inputs
//     WITH a positive element passes, the bug only shows when none exists.
//
// Build & run:
//   g++ -std=c++20 -O2 -Wall -Wextra -o ub5 ub5_uninitialized.cpp && ./ub5
#include <bits/stdc++.h>
using namespace std;

// Intended: return the first positive element.  Actual: UB when there is
// no positive element — `best` is read uninitialized on that path.
int first_positive(const vector<int>& a) {
    int best;                       // indeterminate: no initializer
    for (int x : a) {
        if (x > 0) {                // assigned ONLY on this path
            best = x;
            break;
        }
    }
    return best;                    // UB if the loop never assigned
}

int main() {
    cout << "with positive: " << first_positive({-3, 5, -1}) << '\n';  // 5, defined
    cout << "all negative:  " << first_positive({-3, -1, -2}) << '\n'; // UB: garbage
    return 0;
}