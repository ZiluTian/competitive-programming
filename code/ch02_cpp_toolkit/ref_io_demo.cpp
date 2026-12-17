// ref_io_demo.cpp — Chapter 2 §2.4 reference component: the I/O patterns
// that matter in a contest.  Reads the small fixture from stdin (the demo
// data lives in tests/ref_io_demo.in, so the EOF behavior is real, not
// simulated); every output line is pinned by tests/ref_io_demo.out.
//
// Patterns demonstrated, in the order a contest program uses them:
//   1. Fast setup — sync_with_stdio(false) + cin.tie(nullptr), once, first.
//   2. Token reading — while (cin >> x): the "read until EOF" idiom.
//   3. The newline trap — getline() right after cin >> x returns the empty
//      rest of the extraction line; the demonstration shows the trap and
//      then reads the remaining lines correctly.
//
// NOTE: sync_with_stdio(false) is a ONE-WAY door — once false, it can never
// go back to true.  That is fine for a program that starts here and ends
// here, and it is why the setup belongs at the top of main, not in the
// middle of a program that mixes printf-style and C++-style output.
#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    // 1. Token reading: the workhorse "read until EOF" idiom.  The fixture
    //    is "5\n10 20\n30 40 50\n" — six integers, sum 155.
    long long x, count = 0, sum = 0;
    while (cin >> x) {
        ++count;
        sum += x;
    }
    cout << "tokens: read " << count << " integers, sum = " << sum << '\n';
    cout << "tokens: eof is set: " << (cin.eof() ? "yes" : "no")
         << " (the stream is spent; that is what EOF means)\n";

    // 2. The newline trap, demonstrated on a FRESH stream so the spent cin
    //    above cannot interfere.  Same data: "5\n10 20\n30 40 50\n".
    {
        istringstream fresh("5\n10 20\n30 40 50\n");
        int n;
        fresh >> n;      // reads 5, stops BEFORE the newline
        string line;
        getline(fresh, line);  // THE TRAP: returns the empty rest of line 1
        cout << "trap: getline right after >> returns '" << line
             << "' (length " << line.size() << ")\n";
        // The empty getline above IS the fix: it consumed the newline the
        // extraction left behind, so every LATER getline reads a real line.
        // (The classic alternative is
        // cin.ignore(numeric_limits<streamsize>::max(), '\n') — same effect,
        // more typing.)
        cout << "fix: subsequent getline calls read real lines:\n";
        while (getline(fresh, line)) cout << "fix:   " << line << '\n';
    }
    return 0;
}