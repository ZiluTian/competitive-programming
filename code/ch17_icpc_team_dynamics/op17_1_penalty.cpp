// OP 17.1 — The penalty budget 🟢 (original problem for this book;
// Ch. 17 §17.5, the chapter's arithmetic anchor).
//
// The ICPC penalty rule, as a program: given the contest's submission log
// (chronological: each line is "PROBLEM MINUTE VERDICT", minutes strictly
// increasing), compute per solved problem the penalty time
//     p = t + 20·w
// where t is the minute of the problem's FIRST accepted submission and w
// is the number of WA submissions for that problem strictly before t —
// then the team's score line: problems solved, and the sum of the
// per-problem penalties.  This is the standard ICPC rule: rank by problems
// solved, ties broken by penalty; WAs after the first AC do not count, and
// problems never solved contribute nothing (their cost is the team's time,
// which the score does not see — Ch. 17 §17.5.4).
//
// Method: one chronological pass.  Per problem, remember the minute of the
// first AC (0 = none yet; minutes are >= 1, so 0 is a safe sentinel) and
// count WAs only while no AC has arrived.  Output is alphabetical by
// problem letter, which the single 0..25 sweep produces for free.
// O(k) time, O(1) extra memory (26 slots).
//
// Sizes: 0 <= k <= 300 submissions; minutes 1..300 strictly increasing;
// problems 'A'..'Z'; verdicts AC or WA.  The worst-case penalty is pinned
// by the max fixture: one AC at minute 300 preceded by 299 WAs =
// 300 + 20*299 = 6,280 — three orders of magnitude inside int32's range,
// so the bound arithmetic licenses a 32-bit accumulator here (contrast
// OP 1.1's 19,999,900,000).  The program accumulates in long long anyway:
// know the bound, widen cheaply — the accumulator should outlive its
// constraint set when the same calculator is reused on a bigger practice
// log (Ch. 17 §17.5.3).
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int k;
    cin >> k;
    ll first_ac[26] = {};   // minute of the first AC per problem; 0 = none
    int wa_before[26] = {}; // WAs strictly before that first AC
    for (int i = 0; i < k; i++) {
        char x;
        int m;
        string v;
        cin >> x >> m >> v;
        int p = x - 'A';
        if (v == "AC") {
            // only the FIRST AC counts: later ACs of a solved problem are
            // ignored (the score already banked t)
            if (first_ac[p] == 0) first_ac[p] = m;
        } else { // WA
            // only WAs BEFORE the first AC cost 20 minutes each
            if (first_ac[p] == 0) wa_before[p]++;
        }
    }
    ll solved = 0, penalty = 0;
    for (int p = 0; p < 26; p++) {
        if (first_ac[p] == 0) continue;   // never solved: invisible to the score
        ll t = first_ac[p], w = wa_before[p];
        ll pen = t + 20 * w;
        cout << char('A' + p) << ' ' << t << ' ' << w << ' ' << pen << '\n';
        solved++;
        penalty += pen;
    }
    cout << "solved: " << solved << '\n';
    cout << "penalty: " << penalty << '\n';
    return 0;
}
