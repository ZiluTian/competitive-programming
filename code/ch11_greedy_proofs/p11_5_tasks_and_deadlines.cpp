// P11.5 — Tasks and Deadlines (CSES 1630)
// n tasks, each (duration a_i, deadline d_i); process all of them back to
// back from time 0; reward = sum of (d_i - f_i) where f_i is the finishing
// time. Maximize the reward.
//
// Modeling twist (§11.5): the deadline is a red herring.
//     reward = sum(d_i) - sum(f_i)
// and sum(d_i) is fixed by the input, so the problem is: MINIMIZE the sum
// of finishing times — with no constraint linking order to deadlines
// (every task is processed regardless). For two adjacent tasks starting
// at time T with durations a (first) and b (second), their contribution
// to sum(f) is (T+a) + (T+a+b) = 2T + 2a + b; swapped it is 2T + a + 2b.
// The difference is exactly a - b: the shorter-first order wins whenever
// a < b. Adjacent-transposition exchange => sort by duration ascending
// (SPT) is optimal. Deadlines never enter the comparison.
#include <algorithm>
#include <iostream>
#include <vector>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    cin >> n;
    vector<pair<long long, long long>> tasks(n);   // (duration, deadline)
    for (int i = 0; i < n; ++i) cin >> tasks[i].first >> tasks[i].second;

    sort(tasks.begin(), tasks.end());              // by duration; deadlines ignored

    long long sum_d = 0, sum_f = 0, finish = 0;
    for (auto [a, d] : tasks) {
        sum_d += d;
        finish += a;
        sum_f += finish;
    }
    cout << sum_d - sum_f << "\n";
    return 0;
}
