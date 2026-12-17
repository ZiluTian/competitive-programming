// ub1_out_of_bounds.cpp — §2.6 demo 1: out-of-bounds access via operator[].
//
// vector::operator[] does NO bounds checking (that is v.at()'s job) — the
// subscript is pure pointer arithmetic.  Writing one element past the end
// corrupts memory silently in a plain build; compiled with
// -fsanitize=address it is caught at the exact instruction.
//
// Build & run (see run_ub_demos.sh):
//   g++ -std=c++20 -g -fsanitize=address -o ub1 ub1_out_of_bounds.cpp && ./ub1
#include <bits/stdc++.h>
using namespace std;

int main() {
    vector<int> v(5);            // indices 0..4 are legal
    for (int i = 0; i <= 5; ++i) // THE BUG: <= where < is meant
        v[i] = i * i;
    cout << "no crash observed — v.size()=" << v.size() << '\n';
    return 0;
}