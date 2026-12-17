// OP 2.4 — Top-k with a bounded heap 🟡
// n records (name, score); print the top k by (score DESC, name ASC), one
// per line, best first.  The idiom: a size-k heap of "the best kept so
// far" — the comparator is written so the WORST kept record sits on top,
// so every better record evicts it and every worse one is pushed and
// immediately evicted... no: worse records are pushed only while size < k,
// then evicted by the pop-below — the heap never holds more than k.
//
// The comparator direction is the whole problem (§5.1's comparator rules
// again): std::priority_queue puts the GREATEST element under its
// comparator on top, so to make the WORST kept record top, the comparator
// must rank "better" as "less": Comp(a, b) = "a is better than b".
//
// Scale: 1 <= k <= n <= 2·10^5; names <= 20 lowercase letters;
// 0 <= score <= 10^9.
#include <bits/stdc++.h>
using namespace std;

struct Rec {
    string name;
    long long score;
};

// Comp(a, b) = "a is BETTER than b" — priority_queue's convention then
// puts the worst kept record on top, ready to be evicted.
struct Better {
    bool operator()(const Rec& a, const Rec& b) const {
        if (a.score != b.score) return a.score > b.score;  // higher score wins
        return a.name < b.name;                            // ties: smaller name wins
    }
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, k;
    if (!(cin >> n >> k)) return 0;
    priority_queue<Rec, vector<Rec>, Better> keep;
    for (int i = 0; i < n; ++i) {
        Rec r;
        cin >> r.name >> r.score;
        keep.push(r);
        if ((int)keep.size() > k) keep.pop();  // evict the worst kept
    }
    vector<Rec> out;
    out.reserve(k);
    while (!keep.empty()) {
        out.push_back(keep.top());  // worst-first
        keep.pop();
    }
    reverse(out.begin(), out.end());  // best-first
    for (auto& r : out) cout << r.name << ' ' << r.score << '\n';
    return 0;
}