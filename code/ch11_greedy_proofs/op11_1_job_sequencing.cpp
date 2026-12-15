// OP 11.1 — Job Sequencing with Deadlines (exchange argument, DSU slots)
// n jobs; job i has deadline d_i and profit p_i. Time is cut into unit
// slots 1, 2, 3, ...; each slot runs at most one job; a job run in slot s
// earns p_i only if s <= d_i (a late job earns nothing, so it is simply
// skipped). Maximize the total profit.
//
// Greedy (§11.5): process jobs by profit descending; assign each to the
// LATEST free slot <= its deadline (capped at n — never more slots than
// jobs). Latest-slot placement is the exchange: it leaves the early slots
// free for the jobs with tighter deadlines, which are exactly the jobs
// that will come later in the profit order and can use them.
//
// Proof sketch: take any optimal schedule agreeing with the greedy on the
// first j jobs; the (j+1)-th greedy job g goes to the latest free slot s.
// If the optimal omits g, adding g at s keeps feasibility (s is free and
// s <= d_g) and increases profit — contradiction with optimality unless
// s does not exist, in which case g conflicts with every slot <= d_g and
// no schedule (optimal or not) can include g after the first j. If the
// optimal runs some job x in slot s, swapping x out for g preserves the
// profit order's prefix and never hurts (g's profit >= x's). Induct.
//
// DSU "latest free slot" (see ref_dsu_slots.cpp): parent[s] = s while free;
// using slot s unions it to s-1; find(s) with path compression returns the
// latest free slot <= s in near-O(1) amortized.
#include <algorithm>
#include <iostream>
#include <vector>
using namespace std;

vector<int> par;

int find(int s) {
    while (par[s] != s) {
        par[s] = par[par[s]];      // path halving
        s = par[s];
    }
    return s;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    cin >> n;
    vector<pair<int, long long>> jobs(n);   // (deadline, profit)
    for (int i = 0; i < n; ++i) {
        int d;
        long long p;
        cin >> d >> p;
        jobs[i] = {d, p};
    }
    sort(jobs.begin(), jobs.end(), [](const auto& u, const auto& v) {
        return u.second > v.second;          // profit descending
    });

    par.assign(n + 1, 0);
    for (int s = 0; s <= n; ++s) par[s] = s;

    long long profit = 0;
    for (auto [d, p] : jobs) {
        int slot = find(min(d, n));          // cap: n slots suffice
        if (slot >= 1) {
            par[slot] = slot - 1;            // slot taken
            profit += p;
        }
    }
    cout << profit << "\n";
    return 0;
}
