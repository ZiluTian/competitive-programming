// ref_amortized — the aggregate method of amortized analysis, counted
// (§3.5).  This chapter's promise to Chapter 6 §6.3: the scary inner loop
// of a monotone stack is paid for by the pushes that came before it.
// Two blocks, both deterministic and fixture-pinned:
//
//   Block 1 — a doubling buffer (the vector push_back growth rule):
//     capacity starts at 1; after each push, if size == capacity the
//     buffer doubles and copies its (capacity) existing elements — that
//     copy is the "work" of the push.  For n = 1..17 the table shows the
//     per-n total work W(n), the largest single-push work, and the final
//     capacity.  The pattern: one push can cost O(n) (the 16th push
//     copies 16 elements when the buffer fills at size 16), yet the
//     TOTAL over n pushes is < 2n — the aggregate method: sum the whole
//     run, not the scariest step.
//
//   Block 2 — a monotone stack answering next-greater-to-the-right on
//     a = {5, 3, 2, 5, 1, 9, 4}, scanning right to left.  Counters:
//     pushes, pops, total work, max stack height, and the pop count of
//     the single worst step.  Total pops can never exceed total pushes
//     (each element is pushed once), so the whole run is <= 2n even
//     though one step popped two elements.
//
// Cross-checked against Python in tests/make_fixtures.py: W(n) is
// re-derived as the geometric sum 1+2+4+...+2^(m-1) = 2^m - 1 (m = the
// smallest power-of-two exponent with 2^m > n), and the stack counters
// are re-derived by an independent stripping-style replay.
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

int main() {
    // ---- Block 1: the doubling bill, n = 1..17 ----
    printf("doubling buffer: n  total_work  largest_single  final_cap\n");
    ll cap = 1, size = 0, work = 0, largest = 0;
    for (ll n = 1; n <= 17; ++n) {
        ++size;
        if (size == cap) {           // full: double and copy old contents
            work += cap;             // the copy IS the work
            largest = max(largest, cap);
            cap *= 2;
        }
        printf("%2lld          %6lld            %2lld           %2lld\n",
               n, work, largest, cap);
    }

    // ---- Block 2: monotone stack, next greater to the right ----
    vector<int> a = {5, 3, 2, 5, 1, 9, 4};
    int n = int(a.size());
    vector<int> ans(n);
    vector<int> st;                  // indices j > i; invariant: values
                                     // strictly increase from top downward
                                     // (the top is the nearest greater so
                                     // far — everything <= a[i] is popped)
    ll pushes = 0, pops = 0, worst_step_pops = 0;
    int max_height = 0;
    for (int i = n - 1; i >= 0; --i) {
        ll step_pops = 0;
        while (!st.empty() && a[st.back()] <= a[i]) {
            st.pop_back();
            ++pops;
            ++step_pops;
        }
        worst_step_pops = max(worst_step_pops, step_pops);
        ans[i] = st.empty() ? -1 : a[st.back()];
        st.push_back(i);
        ++pushes;
        max_height = max(max_height, int(st.size()));
    }
    printf("stack a = 5 3 2 5 1 9 4 (next greater to the right)\n");
    printf("ans  =");
    for (int x : ans) printf(" %d", x);
    printf("\n");
    printf("pushes=%lld pops=%lld total=%lld max_height=%d worst_step_pops=%lld\n",
           pushes, pops, pushes + pops, max_height, worst_step_pops);
    printf("aggregate: total pops <= total pushes (each element pushed once),"
           " so total <= 2n even though one step popped %lld\n",
           worst_step_pops);
    return 0;
}
