// OP 22.1 — The sustainable routine 🟡 (original problem for this book;
// Ch. 22 §22.4, the chapter's arithmetic anchor).
//
// The book's last chapter is about keeping the routine alive after the
// book ends.  A routine is SUSTAINABLE only if no week of it burns the
// team out: given a practice season — n days, d[i] practice sessions on
// day i — and a weekly sustainability threshold L, a week is sustainable
// when its total sessions are <= L.  The team may insert REST days (a
// rest day zeroes that day's count, at a cost of one rest).  Weeks are
// consecutive blocks of at most 7 days (week k = days [7k, min(7k+7, n));
// the trailing partial week counts too — the whole season must be
// sustainable), and a rest day affects only its own week.  Find the
// MINIMUM total rest days that makes every week sustainable.
//
// Method: weeks are independent (a rest day touches only its own week's
// sum), so the answer is the sum of per-week minima.  Within a week, the
// greedy zeroes the LARGEST days first — each rest removes the most sum
// per rest used — stopping the moment the sum is <= L.  Optimality is an
// exchange argument in the style of Ch. 11 / Ch. 18 §18.4: any optimal
// plan that rests a smaller day while a larger day stays can be swapped
// (rest the larger instead) without increasing the count or raising the
// remaining sum above L, so the largest-first greedy is optimal.
//
// Sizes: 1 <= n <= 365 (a season of daily logs); 0 <= L <= 70 (the max
// week total is 7*10); 0 <= d[i] <= 10.  Bound check (Ch. 1 §1.6.3):
// at most ceil(365/7) = 53 weeks, at most n = 365 rests, every quantity
// in int with ~5.9 MILLIONx margin to int32's max — the type follows
// from the arithmetic, and this instance's arithmetic says int with no
// overflow interest at all (cf. Ch. 19's 2.48%-headroom int64 case):
// the boundary that matters here is the <= L comparison and the partial
// trailing week, not the range.
#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, L;
    cin >> n >> L;
    vector<int> d(n);
    for (int i = 0; i < n; i++) cin >> d[i];
    int total = 0;
    // weeks are consecutive blocks of at most 7 days; the trailing
    // partial week is a week too (the whole season must hold)
    for (int start = 0; start < n; start += 7) {
        int end = min(start + 7, n);
        vector<int> week(d.begin() + start, d.begin() + end);
        int sum = accumulate(week.begin(), week.end(), 0);
        if (sum <= L) continue;   // already sustainable: no rests here
        // exchange argument: rest the LARGEST days first — each rest
        // removes the most sum per rest — until the sum is <= L
        sort(week.begin(), week.end(), greater<int>());
        int rests = 0;
        for (int x : week) {
            if (sum <= L) break;
            sum -= x;             // rest this day (largest first)
            rests++;
        }
        total += rests;
    }
    cout << total << '\n';
    return 0;
}