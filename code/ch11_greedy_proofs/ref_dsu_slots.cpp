#include <algorithm>
#include <iostream>
#include <vector>
using namespace std;

// Disjoint-set over slots 0..n. parent[s] = s while slot s is free; once
// slot s is taken we set parent[s] = s - 1, so find() walks down to the
// next free slot. Path halving flattens the structure as we go.
struct SlotDSU {
    vector<int> par;

    void init(int n) {
        par.resize(n + 1);
        for (int s = 0; s <= n; ++s) par[s] = s;
    }

    // Latest free slot <= s, or 0 if every slot in [1..s] is taken.
    int find(int s) {
        while (par[s] != s) {
            par[s] = par[par[s]];   // path halving: point to grandparent
            s = par[s];
        }
        return s;
    }

    void take(int s) { par[s] = s - 1; }
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    cin >> n;
    vector<pair<int, long long>> jobs(n);   // (deadline, profit)
    for (int i = 0; i < n; ++i) cin >> jobs[i].first >> jobs[i].second;

    // Profit descending: richest jobs claim slots first.
    sort(jobs.begin(), jobs.end(),
         [](const auto& a, const auto& b) { return a.second > b.second; });

    SlotDSU dsu;
    dsu.init(n);

    long long profit = 0;
    for (auto [d, p] : jobs) {
        int slot = dsu.find(min(d, n));   // cap: n slots can never be exceeded
        if (slot >= 1) {
            dsu.take(slot);
            profit += p;
        }
        // slot == 0: no free slot <= d; this job is simply skipped.
    }
    cout << profit << "\n";
    return 0;
}