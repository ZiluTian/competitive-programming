// OP 21.1 — The standings table 🟢 (original problem for this book;
// Ch. 21 §21.3, the chapter's arithmetic anchor).
//
// The mock contest's scoreboard.  Ch. 17 §17.5 computed ONE team's
// score line from its submission log (first acceptance + 20 minutes
// per prior WA).  A mock — or any ICPC field — needs the LEAGUE TABLE:
// every team's score line, composed and ranked.  This program does
// that composition: per team, the Ch. 17 rule (one chronological pass,
// first-AC minute + 20 per WA strictly before it; WAs after the first
// AC free; never-solved invisible); then the standard tie-break chain:
//     solved desc, then penalty asc, then TOTAL submissions asc,
//     then team letter asc
// with DENSE ranking (teams tied on the first three keys share a rank;
// the next distinct key gets rank+1, never a skip).  The
// total-submissions key is why the chain needs Ch. 17's "ignored"
// events: a second AC after a problem's first acceptance costs the
// score nothing but DOES count as a submission for the tie-break —
// the `example` fixture pins exactly that.
//
// Method: per-team pass (Ch. 17's mechanism), collect (solved,
// penalty, subs, letter) per team, sort by the chain's first three
// keys + letter, then walk the sorted order assigning dense ranks
// (rank increments exactly when the 3-key tuple changes).  The oracle
// (tests/oracles.py) ranks the other way: O(t^2) "count the strictly
// better teams" per team — no sort-then-walk, a different mechanism
// over the same dense-ranking rule.
//
// Sizes: 1 <= t <= 26 teams (distinct letters A-Z); 0 <= k <= 100
// submissions per team; minutes 1..300 strictly increasing per team.
// Bound check (Ch. 1 §1.6.3): worst per-team penalty = 300 + 20*99 =
// 2,280 (99 WAs on the AC's own problem, then an AC at minute 300),
// worst total submissions = 26*100 = 2,600 — every quantity in int
// with a ~940,000x margin to int32's max (cf. Ch. 19's 2.48%-headroom
// int64 case and Ch. 1's 19,999,900,000 long-long case: the type
// follows from the arithmetic, and this instance's arithmetic says
// int).
#include <bits/stdc++.h>
using namespace std;

struct Line {
    int solved;
    int penalty;
    int subs;
    char letter;
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int t;
    cin >> t;
    vector<Line> lines;
    for (int i = 0; i < t; i++) {
        char x;
        int k;
        cin >> x >> k;
        long long first_ac[26] = {};   // minute of the first AC; 0 = none
        int wa_before[26] = {};        // WAs strictly before that first AC
        int solved = 0;
        long long penalty = 0;
        for (int j = 0; j < k; j++) {
            char p;
            int m;
            string v;
            cin >> p >> m >> v;
            int pi = p - 'A';
            if (v == "AC") {
                if (first_ac[pi] == 0) {
                    first_ac[pi] = m;
                    solved++;
                    penalty += m;      // the AC's minute enters the penalty
                }
                // later ACs: score ignores them; subs counts them below
            } else { // WA
                if (first_ac[pi] == 0) wa_before[pi]++;
            }
        }
        // the Ch. 17 rule, completed: add the 20-minute WA charges
        for (int pi = 0; pi < 26; pi++) {
            if (first_ac[pi] != 0) penalty += 20 * wa_before[pi];
        }
        lines.push_back({solved, (int)penalty, k, x});
    }
    // the tie-break chain: solved desc, penalty asc, subs asc, letter
    sort(lines.begin(), lines.end(), [](const Line& a, const Line& b) {
        if (a.solved != b.solved) return a.solved > b.solved;
        if (a.penalty != b.penalty) return a.penalty < b.penalty;
        if (a.subs != b.subs) return a.subs < b.subs;
        return a.letter < b.letter;
    });
    // dense ranks: the counter increments exactly when the 3-key
    // tuple changes — rank = number of distinct tuples seen so far,
    // so tied teams share a rank and no rank is ever skipped (the
    // dense_rank fixture pins this: positions 3 and 4 must print as
    // ranks 2 and 3)
    int rank = 0;
    for (size_t i = 0; i < lines.size(); i++) {
        if (i == 0 || lines[i].solved != lines[i - 1].solved ||
            lines[i].penalty != lines[i - 1].penalty ||
            lines[i].subs != lines[i - 1].subs) {
            rank++;
        }
        cout << rank << ' ' << lines[i].letter << " solved:"
             << lines[i].solved << " penalty:" << lines[i].penalty
             << " subs:" << lines[i].subs << '\n';
    }
    return 0;
}
