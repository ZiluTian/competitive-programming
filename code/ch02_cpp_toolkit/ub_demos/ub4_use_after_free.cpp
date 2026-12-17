// ub4_use_after_free.cpp — §2.6 demo 4: use-after-free.
//
// The pointer is still in scope and still holds the old address, so the
// code "looks fine" — but the memory was returned to the allocator.
// Reading through it is UB.  ASan's quarantine keeps freed blocks poisoned
// for a while, so the very next dereference is caught, and the report shows
// BOTH the free stack and the allocation stack — which is how you find out
// WHICH delete was premature.
//
// Build & run:
//   g++ -std=c++20 -g -fsanitize=address -o ub4 ub4_use_after_free.cpp && ./ub4
#include <bits/stdc++.h>
using namespace std;

int main() {
    int* p = new int(42);
    delete p;             // memory returned to the allocator
    cout << "stale read: " << *p << '\n';  // UB: p dangles
    return 0;
}