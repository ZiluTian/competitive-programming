// Counterexample hunter — the "counterexample-driven thinking" drill.
//
// Given a universe of intervals [l, r] over 1..K (all pairs l < r) and a
// budget s on instance size, this searches EVERY subset of 1..s intervals
// and reports, for each candidate greedy key (by-start, by-duration,
// by-end), the FIRST instance (smallest size, then lexicographic index
// order) on which that key's greedy is suboptimal — or OK if the key
// survives the whole space.
//
// Compatibility is strict non-overlap: intervals (a1,a2) and (b1,b2) are
// compatible iff a2 < b1 or b2 < a1 (touching endpoints = conflict).
//
// The search is exhaustive: for each instance it computes the true
// optimum by brute force over all 2^k subsets (k <= s), then runs each
// greedy key. "First counterexample" means: iterating instance size
// 1..s and, within a size, combinations in increasing index order — the
// smallest witness is the most instructive one (a 3-interval counter-
// example beats a 10-interval one for understanding WHY a key fails).
//
// Output format (one line per key, keys in the fixed order above):
//   <key>: COUNTEREXAMPLE [(l,r) (l,r) ...] greedy=<g> opt=<o>
//   <key>: OK (<n> instances)
#include <algorithm>
#include <iostream>
#include <vector>
using namespace std;

struct Interval {
    int l, r;
};

static bool compatible(const Interval& a, const Interval& b) {
    return a.r < b.l || b.r < a.l;   // strict non-overlap
}

// True optimum: largest pairwise-compatible subset of inst (brute force).
static int brute_opt(const vector<Interval>& inst) {
    int k = (int)inst.size();
    int best = 0;
    for (int mask = 0; mask < (1 << k); ++mask) {
        vector<Interval> sel;
        int cnt = 0;
        for (int i = 0; i < k; ++i)
            if (mask >> i & 1) { sel.push_back(inst[i]); ++cnt; }
        bool ok = true;
        for (int i = 0; i < (int)sel.size() && ok; ++i)
            for (int j = i + 1; j < (int)sel.size(); ++j)
                if (!compatible(sel[i], sel[j])) { ok = false; break; }
        if (ok) best = max(best, cnt);
    }
    return best;
}

// Greedy count for one key. Keys are total orders on distinct intervals,
// but stable_sort keeps the tie semantics identical to a stable merge.
static int greedy_by(vector<Interval> inst, int key) {
    stable_sort(inst.begin(), inst.end(), [key](const Interval& a,
                                                const Interval& b) {
        switch (key) {
        case 0:   // by-start: (l, r)
            return a.l != b.l ? a.l < b.l : a.r < b.r;
        case 1:   // by-duration: (r-l, l, r)
            return a.r - a.l != b.r - b.l ? a.r - a.l < b.r - b.l
                 : a.l != b.l ? a.l < b.l : a.r < b.r;
        default:  // by-end: (r, l)
            return a.r != b.r ? a.r < b.r : a.l < b.l;
        }
    });
    int sel = 0;
    bool have = false;
    Interval last{};
    for (const auto& iv : inst) {
        if (!have || compatible(last, iv)) {
            ++sel;
            last = iv;
            have = true;
        }
    }
    return sel;
}

static const char* KEY_NAMES[3] = {"by-start", "by-duration", "by-end"};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int K, s;
    cin >> K >> s;

    vector<Interval> ivs;
    for (int l = 1; l <= K; ++l)
        for (int r = l + 1; r <= K; ++r)
            ivs.push_back({l, r});

    // Number of instances = sum over sizes 1..s of C(|ivs|, size).
    long long n_inst = 0;
    for (int size = 1; size <= s; ++size) {
        long long c = 1;
        for (int i = 0; i < size; ++i)
            c = c * ((long long)ivs.size() - i) / (i + 1);
        n_inst += c;
    }

    bool found[3] = {false, false, false};
    int fg[3], fo[3];
    vector<Interval> fw[3];

    // Enumerate combinations of indices in increasing order (matches
    // itertools.combinations: lexicographic by position).
    vector<int> combo;
    combo.reserve(s);
    // recursive DFS over index choices
    auto dfs = [&](auto&& self, int start, int left) -> void {
        if (left == 0) {
            vector<Interval> inst;
            inst.reserve(combo.size());
            for (int i : combo) inst.push_back(ivs[i]);
            int opt = brute_opt(inst);
            for (int key = 0; key < 3; ++key) {
                if (found[key]) continue;
                int g = greedy_by(inst, key);
                if (g < opt) {
                    found[key] = true;
                    fg[key] = g;
                    fo[key] = opt;
                    fw[key] = inst;
                }
            }
            return;
        }
        for (int i = start; i <= (int)ivs.size() - left; ++i) {
            combo.push_back(i);
            self(self, i + 1, left - 1);
            combo.pop_back();
        }
    };
    for (int size = 1; size <= s; ++size) {
        combo.clear();
        dfs(dfs, 0, size);
    }

    cout << "space: " << ivs.size() << " intervals (1<=l<r<=" << K
         << "), subsets of size 1.." << s << ": " << n_inst
         << " instances\n";
    for (int key = 0; key < 3; ++key) {
        if (found[key]) {
            cout << KEY_NAMES[key] << ": COUNTEREXAMPLE [";
            for (size_t i = 0; i < fw[key].size(); ++i) {
                if (i) cout << ' ';
                cout << '(' << fw[key][i].l << ',' << fw[key][i].r << ')';
            }
            cout << "] greedy=" << fg[key] << " opt=" << fo[key] << '\n';
        } else {
            cout << KEY_NAMES[key] << ": OK (" << n_inst << " instances)\n";
        }
    }
    return 0;
}