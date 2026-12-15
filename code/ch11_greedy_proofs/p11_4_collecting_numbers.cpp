// P11.4 — Collecting Numbers (CSES 2216)
// A permutation of 1..n; each round scans the array left to right and
// collects the next needed value whenever it appears (so one round
// collects a maximal consecutive increasing run). Count the rounds.
//
// Proof (forcing, §11.4): a descent in the position array — pos[v+1] < pos[v]
// — forces a round boundary: within one round, values are collected in
// increasing order as the scan moves left to right, so v must appear before
// v+1 (pos[v] < pos[v+1]). Every descent therefore starts a new round:
// rounds >= 1 + #descents. Cutting exactly at the descents achieves the
// bound (each segment between consecutive descents is consecutive and
// increasing in position order, so one pass collects it): rounds =
// 1 + #descents exactly. Lower bound + matching construction = proof.
#include <iostream>
#include <vector>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    cin >> n;
    vector<int> pos(n + 2);
    for (int i = 0; i < n; ++i) {
        int v;
        cin >> v;
        pos[v] = i;
    }

    int rounds = 1;
    for (int v = 1; v < n; ++v)
        if (pos[v + 1] < pos[v]) ++rounds;   // a descent forces a new round

    cout << rounds << "\n";
    return 0;
}
