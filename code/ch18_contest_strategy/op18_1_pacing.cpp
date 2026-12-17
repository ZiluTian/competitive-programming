// OP 18.1 — The pacing plan 🟢 (original problem for this book;
// Ch. 18 §18.4, the chapter's arithmetic anchor).
//
// The checkpoint arithmetic: given n unsolved problems with estimated
// solve costs (minutes) and the remaining time T, decide the attempt
// order and which problems fit.  ICPC scoring is binary per problem
// (solved or not — Ch. 17 §17.1), so the objective is to maximize the
// NUMBER of problems attempted within T, and the greedy answer is
// provably optimal: sort by cost ascending and take the prefix whose
// cumulative cost <= T.  Proof (exchange argument, Ch. 11): any k
// problems cost at least the sum of the k cheapest, so if the k
// cheapest exceed T, no k-set fits — the greedy prefix is maximum.
//
// Ties in cost are broken by input order (pair (cost, index) sort), so
// the plan is deterministic.  O(n log n) for the sort.
//
// Sizes: 1 <= n <= 26 (the problems of one contest, ids = distinct
// letters A-Z); 1 <= cost <= 300; 0 <= T <= 300 (the five-hour clock).
// Bound check (Ch. 1 §1.6.3 — the type follows from the arithmetic):
// the largest cumulative cost is 26*300 = 7,800 and T <= 300, so every
// quantity here lives in int with three orders of magnitude of margin —
// unlike OP 1.1 (19,999,900,000, long long required) and OP 17.1 (bound
// says int, widened anyway for reuse), this program stays in int, and
// the rule cuts both ways.
#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, T;
    cin >> n >> T;
    vector<string> id(n);
    vector<pair<int, int>> order(n);  // (cost, input index)
    for (int i = 0; i < n; i++) {
        int c;
        cin >> id[i] >> c;
        order[i] = {c, i};
    }
    // sort by cost; ties by input index — the pair makes it automatic
    sort(order.begin(), order.end());
    int cum = 0, last = 0, plan = 0;  // max cum = 7,800 (header bound)
    for (int i = 0; i < n; i++) {
        int c = order[i].first;
        cum += c;
        bool attempt = (cum <= T);    // equality counts (Ch. 3 §3.2 habit)
        if (attempt) {
            plan++;
            last = cum;
        }
        cout << id[order[i].second] << ' ' << c << ' ' << cum
             << (attempt ? " ATTEMPT" : " SKIP") << '\n';
    }
    cout << "plan: " << plan << '\n';
    cout << "slack: " << T - last << '\n';
    return 0;
}
