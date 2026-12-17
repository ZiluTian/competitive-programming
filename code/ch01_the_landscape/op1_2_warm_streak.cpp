// OP 1.2 — The warm streak 🟢 (original problem for this book;
// Ch. 1 §1.6).
//
// Given daily temperatures t[0..n-1], find the length of the longest
// run of consecutive days on which each day is STRICTLY warmer than
// the day before it.
//
// Two words in the statement decide the whole problem: "consecutive"
// (a run may not skip days) and "strictly" (equal temperatures break
// the run — 4, 4 is NOT an increase).  Modeling the statement into
// exactly this loop is the chapter's point; Ch. 9 is the full course.
//
// One pass: extend the current run while t[i] > t[i-1], reset to 1 at
// every plateau or drop.  O(n) time, O(1) extra memory.  The answer is
// at most n <= 2*10^5, so int suffices — in contrast to OP 1.1, whose
// answer reaches 19,999,900,000 (check the bound; do not reflexively
// widen — and do not reflexively stay narrow).
//
// Input:  n, then n integers (1 <= n <= 2*10^5, 1 <= t[i] <= 10^9).
// Output: one integer — the length of the longest strictly-increasing
//         consecutive run.
#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n;
    vector<int> t(n);
    for (int i = 0; i < n; i++) cin >> t[i];
    int best = 1, cur = 1;           // n >= 1: a single day is a run
    for (int i = 1; i < n; i++) {
        if (t[i] > t[i - 1]) cur++;  // strictly warmer: extend the run
        else cur = 1;                // plateau or drop: a new run starts here
        best = max(best, cur);
    }
    cout << best << "\n";
    return 0;
}
