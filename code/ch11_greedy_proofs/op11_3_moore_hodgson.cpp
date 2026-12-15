// OP 11.3 — Minimum Late Jobs (Moore-Hodgson, exchange + max-heap)
// n jobs; job i takes p_i time and must finish by deadline d_i to be
// on time. All jobs are scheduled back to back (from time 0, any order);
// minimize the number of LATE jobs.
//
// Greedy (§11.5): sort by deadline ascending; keep a max-heap of the
// processing times of the jobs currently marked on-time, with running
// finish time t. For each job: add it (t += p, push p); if t > d_i, the
// on-time set has overrun — remove the LONGEST job in the set (pop the
// max) and mark it late. The number of late jobs at the end is optimal.
//
// Proof (exchange): when the deadline is violated, the selected on-time
// set plus the new job cannot all be on time; the optimal on-time subset
// of the processed prefix has size < current + 1, and swapping the
// longest selected job for the new one (a) keeps the set feasible by the
// EDF feasibility criterion (sorted by deadline, prefix sums <= deadline —
// removing the longest maximizes slack for every prefix), and (b) does not
// decrease the on-time count. Induct over the deadline-sorted order.
//
// Note the contrast with P11.5 (CSES 1630), where deadlines were a red
// herring: here they bind, and the EDF feasibility check inside the
// argument is exactly what makes the exchange valid.
#include <algorithm>
#include <iostream>
#include <queue>
#include <vector>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    cin >> n;
    vector<pair<long long, long long>> jobs(n);   // (deadline, processing time)
    for (int i = 0; i < n; ++i) {
        long long p, d;
        cin >> p >> d;
        jobs[i] = {d, p};
    }
    sort(jobs.begin(), jobs.end());               // earliest deadline first

    priority_queue<long long> heap;               // max-heap of selected times
    long long t = 0;
    for (auto [d, p] : jobs) {
        heap.push(p);
        t += p;
        if (t > d) {                              // overrun: drop the longest
            t -= heap.top();
            heap.pop();
        }
    }
    cout << n - (long long)heap.size() << "\n";   // late = all - on-time
    return 0;
}
