// P6.8 — solution to Codeforces 46F "Hercule Poirot Problem" (chapter challenge).
//
// Reasoning (following the official tutorial, CF blog entry 917):
//  1. Every action is reversible (open/close a door, walk through an open
//     door, hand a key to someone in your room). So Thursday's arrangement
//     can produce Friday's iff both can be normalized to the SAME canonical
//     state.
//  2. Normalization = exhaustively open every door that can EVER be opened.
//     Door i can be opened iff the person holding key i can stand at one of
//     its endpoints — i.e., the DSU component of the key HOLDER's room
//     contains u_i or v_i. (People inside one component can gather in any of
//     its rooms, and keys ride with people, so "who exactly holds the key"
//     only matters through that component.)
//  3. The rule is monotone, so the fixpoint is order-independent (Kleene
//     iteration starting from "no doors open"): loop passes until a pass
//     opens nothing new.
//  4. Canonical signature of a night: for every connected cluster of rooms,
//     the cluster's room set, the people inside it, and the keys inside it.
//     Thursday and Friday are compatible iff the signatures are equal.
//
// Why the HOLDER's component and not "anyone's": in official example 2,
// Edvard holds keys 1 and 3 while locked in room 4. Doors 1 (1-3) and 3 (2-3)
// are the only ways out of his side, and opening them needs him (or a key
// he can reach) at rooms 1-3 — impossible. So Thursday's clusters stay
// {{1,2}, {3}, {4}}, while Friday's normalization merges everything into
// {1,2,3,4}. Different signatures -> NO.
//
// Complexity: n, m, k <= 1000. Each pass opens >= 1 door or we stop, and at
// most n-1 doors ever open -> O(n) passes * O(m) scan = O(n*m) ~ 1e6. Easy.
//
// Build: g++ -std=c++20 -O2 p6_8_hercule_poirot.cpp
// Run:   ./a.out < tests/p6_8_hercule_poirot.in     -> YES
//        ./a.out < tests/p6_8_hercule_poirot_b.in    -> NO
#include <bits/stdc++.h>
using namespace std;

struct DSU {
    vector<int> p;
    DSU(int n) : p(n + 1) { iota(p.begin(), p.end(), 0); }
    int find(int x) {
        while (p[x] != x) { p[x] = p[p[x]]; x = p[x]; }  // path halving
        return x;
    }
    void unite(int a, int b) {
        a = find(a); b = find(b);
        if (a != b) p[a] = b;
    }
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, m, k;
    cin >> n >> m >> k;
    vector<pair<int, int>> door(m + 1);
    for (int i = 1; i <= m; i++) cin >> door[i].first >> door[i].second;

    // The same k people appear on both nights; map names -> 0..k-1.
    map<string, int> id;
    vector<string> names;

    // Read one night into pos[person] (their room) and hold[key] (person).
    auto read_night = [&](vector<int> &pos, vector<int> &hold) {
        for (int t = 0; t < k; t++) {
            string name;
            int room, cnt;
            cin >> name >> room >> cnt;
            if (!id.count(name)) {
                id[name] = (int)names.size();
                names.push_back(name);
            }
            pos[id[name]] = room;
            for (int u = 0; u < cnt; u++) {
                int j;
                cin >> j;
                hold[j] = id[name];
            }
        }
    };
    vector<int> posT(k), posF(k), holdT(m + 1, -1), holdF(m + 1, -1);
    read_night(posT, holdT);
    read_night(posF, holdF);

    // Canonical signature: cluster room-set -> (people inside, keys inside).
    auto normalize = [&](const vector<int> &pos, const vector<int> &hold) {
        DSU dsu(n);
        vector<char> opened(m + 1, 0);
        bool changed = true;
        while (changed) {                        // fixpoint, order-independent
            changed = false;
            for (int i = 1; i <= m; i++) {
                if (opened[i]) continue;
                int c = dsu.find(pos[hold[i]]);  // key holder's component
                if (c == dsu.find(door[i].first) ||
                    c == dsu.find(door[i].second)) {
                    opened[i] = 1;
                    dsu.unite(door[i].first, door[i].second);
                    changed = true;
                }
            }
        }
        map<int, set<int>> rooms;                // cluster root -> its rooms
        for (int r = 1; r <= n; r++) rooms[dsu.find(r)].insert(r);

        map<set<int>, pair<set<string>, set<int>>> sig;
        for (auto &e : rooms) sig[e.second] = {};  // empty clusters count too
        for (int t = 0; t < k; t++)
            sig[rooms[dsu.find(pos[t])]].first.insert(names[t]);
        for (int j = 1; j <= m; j++)
            sig[rooms[dsu.find(pos[hold[j]])]].second.insert(j);
        return sig;
    };

    cout << (normalize(posT, holdT) == normalize(posF, holdF) ? "YES" : "NO")
         << '\n';
    return 0;
}
