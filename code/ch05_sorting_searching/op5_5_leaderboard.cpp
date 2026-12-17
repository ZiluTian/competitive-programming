// OP 5.5 — Leaderboard ordering: a total-order comparator 🟢
//
// §5.1's drill, as a problem: rank n contestants by (solves DESC, penalty
// ASC, time ASC, name ASC lexicographic) and print the ranking.  The lesson
// is the COMPARATOR:
//
//   - it must be a STRICT WEAK ORDER: comp(a, b) and comp(b, a) never both
//     true, and comp(a, a) is false.  A comparator that returns true for
//     equal elements (e.g. using <= where < is meant) is undefined behavior
//     inside std::sort — it can loop, crash, or reorder silently, and the
//     failure is input-dependent (see the chapter's drill 2).
//   - the LAST key (name) makes the order TOTAL: no two records compare
//     equal, so the ranking is unique and std::sort (unstable) is as safe
//     as std::stable_sort.  When a tie-break is missing, stability is the
//     only thing preserving input order — and then the choice matters.
//
// Input:  n, then n lines "name solves time penalty".
// Output: n lines — the names in rank order.
#include <bits/stdc++.h>
using namespace std;

struct Rec {
    string name;
    int solves, time, penalty;
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    cin >> n;
    vector<Rec> r(n);
    for (int i = 0; i < n; ++i)
        cin >> r[i].name >> r[i].solves >> r[i].time >> r[i].penalty;

    // Total order: more solves first; then lower penalty, lower time,
    // then name.  Every branch returns a strict <, never <=.
    sort(r.begin(), r.end(), [](const Rec &a, const Rec &b) {
        if (a.solves != b.solves) return a.solves > b.solves;
        if (a.penalty != b.penalty) return a.penalty < b.penalty;
        if (a.time != b.time) return a.time < b.time;
        return a.name < b.name;
    });

    for (const Rec &rec : r) cout << rec.name << "\n";
    return 0;
}
