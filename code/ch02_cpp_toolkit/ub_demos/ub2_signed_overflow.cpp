// ub2_signed_overflow.cpp — §2.6 demo 2: signed integer overflow (UB).
//
// 2,000,000,000 + 2,000,000,000 = 4,000,000,000 does not fit in a signed
// 32-bit int (max 2,147,483,647).  In C++ that is UNDEFINED BEHAVIOR — not
// "wraps around", not "implementation-defined": UB.  A plain -O2 build may
// do anything, including optimizations that are only sound if the overflow
// never happens.  Compiled with -fsanitize=undefined, the runtime names
// the exact operation and operands; UBSan's default mode then RECOVERS and
// lets the program continue with a wrapped value, which is how you see
// both the diagnosis and the wrong answer in one run.
//
// Build & run:
//   g++ -std=c++20 -g -fsanitize=undefined -o ub2 ub2_signed_overflow.cpp && ./ub2
#include <bits/stdc++.h>
using namespace std;

int main() {
    int a = 2000000000;
    int b = a + a;  // UB: 4e9 cannot be represented in int
    cout << "a + a printed as int: " << b << '\n';
    long long fixed = (long long)a + a;  // the fix: widen BEFORE the add
    cout << "widened first: " << fixed << '\n';
    return 0;
}