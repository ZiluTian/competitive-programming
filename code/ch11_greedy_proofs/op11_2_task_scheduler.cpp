// OP 11.2 — Task Scheduler with Cooldown (counting / frame argument)
// Tasks labeled by characters; two tasks with the same label must be
// separated by at least k slots of other work (k = cooldown, which may be
// idle slots); each slot runs one task or is idle; no task may follow the
// last slot. Minimum total time.
//
// Greedy/closed form (§11.4): let F = highest task frequency, c = number
// of labels achieving it, T = total tasks. Answer = max(T, (F-1)(k+1) + c).
//
// Proof (frame argument, two bounds):
//  - Lower bound 1: T slots are needed (every task runs once).
//  - Lower bound 2 (the frame): the F copies of the most frequent label
//    need F-1 gaps of >= k slots between consecutive copies, so they span
//    at least (F-1)(k+1) slots; the c-1 other max-frequency labels each
//    add one more slot at the end (they cannot all hide in the gaps —
//    every gap already carries k slots of something, and a second
//    max-frequency copy would need its own frame). Total >= (F-1)(k+1) + c.
//  - Upper bound (construction): lay out the frame A _^k A _^k ... A, and
//    fill every gap and the tail with the remaining tasks (T - F of them,
//    none of which is the max-frequency label... they fit iff T >= frame;
//    when T < frame the gaps simply stay idle and the frame length is
//    achieved exactly). So max(T, frame) is achievable.
// Both bounds meet => the formula is exact.
#include <iostream>
#include <map>
#include <string>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int k;
    cin >> k;
    map<char, int> freq;
    char c;
    while (cin >> c) ++freq[c];              // labels separated by whitespace

    long long total = 0, F = 0, cnt_max = 0;
    for (auto [lab, f] : freq) {
        total += f;
        if (f > F) { F = f; cnt_max = 1; }
        else if (f == F) ++cnt_max;
    }

    long long frame = (F - 1) * (k + 1) + cnt_max;
    cout << max(total, frame) << "\n";
    return 0;
}
