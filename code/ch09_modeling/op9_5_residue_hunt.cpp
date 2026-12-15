// OP 9.5 — Residue Hunt (original, Ch. 9 §9.2)
//
// Given a_1..a_n (n <= 2*10^5, 0 <= a_i <= 10^9) and m <= 1000, count
// the pairs 1 <= i < j <= n with (a_i + a_{i+1} + ... + a_j) % m == 0.
//
// Modeling move (constraints as clues): m <= 1000 is far too small to
// be an accident — it says "bucket by residue".  A segment sum is a
// prefix difference: sum(i..j) = P_j - P_{i-1}, so the segment is
// divisible by m iff P_j ≡ P_{i-1} (mod m).  Count equal residues
// among the n+1 prefix values (including P_0 = 0): each residue bucket
// of size c contributes C(c, 2) pairs.  O(n + m).
#include <iostream>
#include <vector>

using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, m;
    cin >> n >> m;
    vector<long long> cnt(m, 0);
    cnt[0] = 1;  // P_0 = 0
    long long prefix = 0, answer = 0;
    for (int i = 0; i < n; ++i) {
        long long a;
        cin >> a;
        prefix = (prefix + a) % m;
        answer += cnt[prefix];  // pair with every earlier equal residue
        ++cnt[prefix];
    }
    cout << answer << '\n';
    return 0;
}