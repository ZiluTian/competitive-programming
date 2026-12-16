// OP 15.2 — CDQ divide & conquer: 3D partial-order counting (original
// problem). Input: n (1 <= n <= 2e5), then n lines "x y z" with
// 1 <= x, y, z <= 1e9 and ALL X COORDINATES DISTINCT. Output: the
// number of unordered pairs {i, j} such that one point dominates the
// other in all three coordinates (x_i <= x_j and y_i <= y_j and
// z_i <= z_j, or the reverse). With distinct x, a pair is counted iff
// the point with the smaller x has y and z <= the other's.
//
// Solution: CDQ (offline divide & conquer on the x-sorted order).
// solve(l, r): recurse on the left half, recurse on the right half,
// THEN count the cross pairs — left-half points that dominate
// right-half points in (y, z) — with a merge-sort-by-y pass feeding a
// Fenwick tree over z-ranks. Each pair is separated at exactly one
// recursion level, so it is counted exactly once. After the cross
// count the halves merge by y, maintaining the merge-sort invariant.
// O(n log^2 n). (The same "divide, solve both halves, count cross"
// shape powers CDQ-style DP optimizations — there the cross term is a
// DP transition instead of a count.)
#include <cstdint>
#include <algorithm>
#include <iostream>
#include <vector>

struct Pt {
    long long x, y, z;
    int zr;  // compressed z rank (1-based), travels with the point
};

int n;
std::vector<Pt> pts;          // sorted by x
std::vector<int> bit;         // Fenwick over z ranks
long long ans = 0;
std::vector<Pt> scratch;      // merge buffer (snapshot-safe)

void bit_add(int i, int v) {
    for (; i <= n; i += i & -i) bit[i] += v;
}
long long bit_query(int i) {
    long long s = 0;
    for (; i > 0; i -= i & -i) s += bit[i];
    return s;
}

void solve(int l, int r) {  // [l, r): x-sorted in, y-sorted out
    if (r - l <= 1) return;
    int mid = (l + r) / 2;
    solve(l, mid);
    solve(mid, r);
    // cross pairs: i in [l, mid), j in [mid, r), y_i <= y_j, z_i <= z_j
    std::vector<int> added;
    added.reserve(mid - l);
    int i = l;
    for (int j = mid; j < r; j++) {
        while (i < mid && pts[i].y <= pts[j].y) {
            bit_add(pts[i].zr, 1);
            added.push_back(pts[i].zr);
            i++;
        }
        ans += bit_query(pts[j].zr);
    }
    for (int v : added) bit_add(v, -1);  // undo — BIT must be clean per level
    // merge the two y-sorted halves through the scratch buffer, then
    // copy back (an in-place index permutation would alias)
    int a = l, b = mid, t = l;
    while (a < mid && b < r) scratch[t++] = (pts[a].y <= pts[b].y) ? pts[a++] : pts[b++];
    while (a < mid) scratch[t++] = pts[a++];
    while (b < r) scratch[t++] = pts[b++];
    for (int q = l; q < r; q++) pts[q] = scratch[q];
}

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    std::cin >> n;
    pts.resize(n);
    for (int i = 0; i < n; i++) std::cin >> pts[i].x >> pts[i].y >> pts[i].z;
    std::sort(pts.begin(), pts.end(),
              [](const Pt& a, const Pt& b) { return a.x < b.x; });
    std::vector<long long> zs(n);
    for (int i = 0; i < n; i++) zs[i] = pts[i].z;
    std::sort(zs.begin(), zs.end());
    zs.erase(std::unique(zs.begin(), zs.end()), zs.end());
    for (int i = 0; i < n; i++)
        pts[i].zr =
            (int)(std::lower_bound(zs.begin(), zs.end(), pts[i].z) - zs.begin()) + 1;
    bit.assign(n + 1, 0);
    scratch.assign(n, Pt{0, 0, 0, 0});
    solve(0, n);
    std::cout << ans << '\n';
    return 0;
}
