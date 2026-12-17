// OP 19.1 — The overflow audit 🟢 (original problem for this book;
// Ch. 19 §19.4, the chapter's arithmetic anchor).
//
// Given n pairs (a_i, b_i), print the EXACT sum of a_i*b_i.  The
// constraint set is the lesson: 0 <= n <= 10^6 and 0 <= a_i, b_i <=
// 3*10^6, so the worst-case sum is 10^6 * 3*10^6 * 3*10^6 = 9*10^18,
// which fits in a 64-bit signed accumulator with under 2.5% headroom
// (LLONG_MAX = 9,223,372,036,854,775,807) — Ch. 3 §3.6's TIGHT band,
// applied to types.  Meanwhile the largest single product, 9*10^12,
// is more than four thousand times int32's max (2,147,483,647): an
// int32 accumulator is dead on arrival, and even the per-product
// intermediate overflows it.  This program is the defensive answer to
// that: named constants straight from the statement, a __int128 bound
// self-check that runs BEFORE any data is read (the check uses a wider
// type than the thing it checks, so the check itself cannot overflow),
// per-value range asserts that catch a misread constraint at the first
// violating line, a streaming O(1)-memory sum, and fast I/O for the
// 10^6-line input (Ch. 19 §19.6's TLE-from-I/O killer, avoided).
//
// The oracle (tests/oracles.py) is a Python big-integer sum: Python's
// ints cannot overflow, so the oracle is correct by construction and
// ANY C++ type mistake — int32 accumulator, int32 intermediate, even
// a truncated read — shows up as a mismatch.  That is the chapter's
// point made executable: overflow is the one bug class a foreign-
// precision oracle catches for free.
//
// Sizes: 0 <= n <= 1,000,000; 0 <= a_i, b_i <= 3,000,000.  Bound check:
// worst sum 9*10^18 <= LLONG_MAX ≈ 9.22*10^18 (under 2.5% headroom);
// the accumulator is long long, decided by that arithmetic, not by
// reflex (Ch. 1 §1.6.3 — same rule as OP 1.1's 19,999,900,000 forcing
// long long and OP 17.1's 6,280 licensing int).
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

// Named constants — every one straight from the statement (Ch. 19
// §19.2: no magic numbers; the constraint set IS the program's type
// system, so it gets names too).
constexpr int  N_MAX  = 1000000;
constexpr ll   MAX_AB = 3000000;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    // Self-check #1 (runs before any data): the worst-case sum must fit
    // the accumulator.  Computed in __int128 — a wider type than the
    // thing being checked — so the check itself cannot overflow.  This
    // is the bound arithmetic of the header comment, asserted instead
    // of merely believed (Ch. 19 §19.3).
    assert((__int128)N_MAX * MAX_AB * MAX_AB <= (ll)LLONG_MAX);

    int n;
    cin >> n;
    assert(0 <= n && n <= N_MAX);   // self-check #2: the input obeys the
                                    // statement — a misread constraint
                                    // dies at the first violation, on
                                    // our input, not as a WA on the judge's

    ll sum = 0;                     // streaming: O(1) memory, no vector
    for (int i = 0; i < n; i++) {
        ll a, b;
        cin >> a >> b;
        assert(0 <= a && a <= MAX_AB && 0 <= b && b <= MAX_AB);
        sum += a * b;               // a*b <= 9*10^12: fits ll with room;
                                    // the SUM is the tight one (9*10^18)
    }
    cout << sum << '\n';
    return 0;
}
