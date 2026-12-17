// ub3_null_deref.cpp — §2.6 demo 3: null pointer dereference.
//
// Writing through a null pointer is UB; in practice on Linux it touches
// page zero, which the OS does not map, so the process dies with SIGSEGV.
// ASan intercepts the fault and reports it as a SEGV on address zero with
// the faulting frame — far more readable than a bare "Segmentation fault".
//
// Build & run:
//   g++ -std=c++20 -g -fsanitize=address -o ub3 ub3_null_deref.cpp && ./ub3
#include <bits/stdc++.h>
using namespace std;

int main() {
    int* p = nullptr;   // not pointing anywhere
    *p = 42;            // UB: dereferencing null
    cout << "written: " << *p << '\n';  // never reached
    return 0;
}