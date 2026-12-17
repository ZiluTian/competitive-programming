// OP 20.1 — The review scheduler 🟢 (original problem for this book;
// Ch. 20 §20.4, the chapter's arithmetic anchor).
//
// Spaced repetition, as a program: given the team's practice log
// (chronological: each line "LETTER DAY EVENT", days strictly
// increasing; LETTER is the technique's name A-Z, EVENT is LEARN,
// REVIEW_OK, or REVIEW_MISSED) and today's day number D, schedule the
// reviews.  The book's schedule (Ch. 20 §20.4.1): intervals
// 1, 3, 7, 15, 31 days after each SUCCESSFUL review (rolling: each
// success re-anchors the schedule at its own day); a MISSED review
// DEMOTES the technique (interval index resets to 0 — the schedule
// starts over at +1 day); five successful reviews GRADUATE a
// technique (it leaves the queue — the real system resurfaces
// graduated items quarterly; the book's program stops at graduation,
// and post-graduation events are ignored).  A technique is DUE today
// when next_due <= D; the output is the per-technique state
// (alphabetical) plus today's review queue (most overdue first, ties
// by letter).
//
// Method: one chronological pass, per-technique state (interval index,
// next-due day, graduated flag) — the same shape as Ch. 17's penalty
// log, because the shape is right for logs.  The oracle (tests/
// oracles.py) does it the other way: it groups the log by technique,
// TRUNCATES each technique's event list at its last reset event (the
// last LEARN or REVIEW_MISSED — everything before a reset is dead),
// and replays only the suffix with list-based bookkeeping (a list of
// review days, next-due read off its length and last element) — a
// different mechanism over the same rule.
//
// Sizes: 0 <= m <= 300 log entries; 0 <= D <= 1,000,000; 0 <= day <=
// 1,000,000, strictly increasing; letters A-Z; at most 26 techniques.
// Bound check (Ch. 1 §1.6.3 — the type follows from the arithmetic):
// next_due <= 1,000,000 + 31 and overdue <= D <= 1,000,000, so every
// quantity lives in int with ~2,000x margin to int32's max — Ch. 19's
// 2.48%-headroom case needed int64; this one's bound licenses int and
// the program stays in int (the rule cuts both ways, and the comment
// says which way this instance cuts).
#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int m, D;
    cin >> m >> D;
    // the book's schedule: 1, 3, 7, 15, 31 days (Ch. 20 §20.4.1)
    const int IV[5] = {1, 3, 7, 15, 31};
    int idx[26] = {};        // interval index = successful reviews done
    long long due[26] = {};  // next-due day (0 = never set; days >= 1
                             // after LEARN, so 0 is a safe sentinel)
    bool grad[26] = {};
    bool seen[26] = {};
    for (int e = 0; e < m; e++) {
        char x;
        int day;
        string ev;
        cin >> x >> day >> ev;
        int p = x - 'A';
        seen[p] = true;
        if (grad[p]) continue;   // post-graduation events are ignored
        if (ev == "LEARN") {
            idx[p] = 0;
            due[p] = day + IV[0];          // first review: +1 day
        } else if (ev == "REVIEW_OK") {
            idx[p]++;
            if (idx[p] >= 5) {
                grad[p] = true;            // five successes: graduated
            } else {
                due[p] = day + IV[idx[p]]; // rolling: re-anchor at this day
            }
        } else { // REVIEW_MISSED: demote — the schedule starts over
            idx[p] = 0;
            due[p] = day + IV[0];
        }
    }
    // per-technique state, alphabetical (the 0..25 sweep, as in Ch. 17)
    vector<pair<long long, int>> queue;  // (-overdue, letter): sorts by
                                         // overdue desc, ties by letter asc
    int k = 0;
    for (int p = 0; p < 26; p++) {
        if (!seen[p]) continue;
        if (grad[p]) {
            cout << char('A' + p) << " GRADUATED -\n";
            continue;
        }
        if (due[p] <= D) {
            long long over = D - due[p];
            cout << char('A' + p) << " next:" << due[p]
                 << " overdue:" << over << '\n';
            queue.push_back({-over, p});
            k++;
        } else {
            cout << char('A' + p) << " next:" << due[p] << " overdue:-\n";
        }
    }
    sort(queue.begin(), queue.end());
    cout << "queue: " << k << '\n';
    for (auto [neg, p] : queue) {
        cout << char('A' + p) << ' ' << -neg << '\n';
    }
    return 0;
}
