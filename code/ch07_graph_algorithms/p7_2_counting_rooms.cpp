// P7.2 — solution to CSES 1192 "Counting Rooms".
//
// Reasoning: rooms = connected components of the '.' cells under 4-adjacency
// — the grid IS a graph (§7.2: cells are vertices, adjacent floor cells are
// edges). Flood-fill each unvisited '.' cell, marking its whole room; count
// the fills.
//
// BFS with an explicit queue, NOT recursive DFS: a 1000x1000 grid can hold
// 10^6 floor cells, and recursive DFS would need up to 10^6 stack frames —
// the default stack (typically 8 MB) overflows and the judge reports a
// runtime error. Same components, zero recursion. (If you prefer DFS, use
// an explicit vector as the stack.)
//
// Complexity: O(n*m) time and memory — each cell is visited once.
//
// Input:  n m, then n lines of m characters ('.' floor, '#' wall).
// Output: number of rooms.
// Build: g++ -std=c++20 -O2 p7_2_counting_rooms.cpp
// Run:   ./a.out < tests/p7_2_counting_rooms.in     -> 3
#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, m;
    cin >> n >> m;
    vector<string> g(n);
    for (auto &row : g) cin >> row;    // reference: read INTO the strings

    const int dr[] = {-1, 1, 0, 0};
    const int dc[] = {0, 0, -1, 1};
    vector<vector<char>> vis(n, vector<char>(m, 0));

    int rooms = 0;
    for (int i = 0; i < n; i++) {
        for (int j = 0; j < m; j++) {
            if (g[i][j] != '.' || vis[i][j]) continue;
            rooms++;                              // a new room starts here
            queue<pair<int, int>> dq;
            dq.push({i, j});
            vis[i][j] = 1;
            while (!dq.empty()) {
                auto [r, c] = dq.front();
                dq.pop();
                for (int d = 0; d < 4; d++) {
                    int nr = r + dr[d], nc = c + dc[d];
                    if (nr < 0 || nr >= n || nc < 0 || nc >= m) continue;
                    if (g[nr][nc] != '.' || vis[nr][nc]) continue;
                    vis[nr][nc] = 1;             // mark ON ENQUEUE, not on dequeue
                    dq.push({nr, nc});
                }
            }
        }
    }

    cout << rooms << '\n';
    return 0;
}