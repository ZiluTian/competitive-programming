// P7.4 — solution to CSES 1193 "Labyrinth".
//
// Reasoning: same BFS as P7.3, but on a grid (§7.2: cells = vertices,
// 4-adjacent floor cells = edges) and the "edge label" is a MOVE CHARACTER
// (U/D/L/R). Store for each cell the move used to ENTER it (mv[][]), walk
// the chain backwards from B to A, and reverse.
//
// Output format: "YES", the number of moves (edges, not cells!), then the
// move string — or just "NO". Any shortest path is accepted; the official
// example's 9-move path is unique (verified by hand in the chapter), so the
// fixture is an exact diff.
//
// BFS queue, not recursion: 10^6 cells would overflow a recursive DFS stack.
//
// Complexity: O(n*m).
//
// Input:  n m, then n lines of m characters ('.', '#', one 'A', one 'B').
// Output: YES + length + moves, or NO.
// Build: g++ -std=c++20 -O2 p7_4_labyrinth.cpp
// Run:   ./a.out < tests/p7_4_labyrinth.in    -> YES / 9 / LDDRRRRRU
#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, m;
    cin >> n >> m;
    vector<string> g(n);
    for (auto &row : g) cin >> row;

    int sr = -1, sc = -1, tr = -1, tc = -1;
    for (int i = 0; i < n; i++)
        for (int j = 0; j < m; j++) {
            if (g[i][j] == 'A') { sr = i; sc = j; }
            if (g[i][j] == 'B') { tr = i; tc = j; }
        }

    const int dr[] = {-1, 1, 0, 0};      // U D L R
    const int dc[] = {0, 0, -1, 1};
    const char mc[] = {'U', 'D', 'L', 'R'};

    vector<vector<int>> dist(n, vector<int>(m, -1));
    vector<vector<char>> mv(n, vector<char>(m, 0));   // move used to enter
    queue<pair<int, int>> dq;
    dist[sr][sc] = 0;
    dq.push({sr, sc});
    while (!dq.empty()) {
        auto [r, c] = dq.front();
        dq.pop();
        for (int d = 0; d < 4; d++) {
            int nr = r + dr[d], nc = c + dc[d];
            if (nr < 0 || nr >= n || nc < 0 || nc >= m) continue;
            if (g[nr][nc] == '#' || dist[nr][nc] != -1) continue;
            dist[nr][nc] = dist[r][c] + 1;
            mv[nr][nc] = mc[d];
            dq.push({nr, nc});
        }
    }

    if (dist[tr][tc] == -1) {
        cout << "NO\n";
        return 0;
    }

    string path;
    int r = tr, c = tc;
    while (!(r == sr && c == sc)) {
        char ch = mv[r][c];
        path += ch;
        // mv[v] = the move used to ENTER v, so step BACKWARDS to its
        // predecessor: invert each direction.
        if (ch == 'U') r++;
        else if (ch == 'D') r--;
        else if (ch == 'L') c++;
        else c--;                          // 'R'
    }
    reverse(path.begin(), path.end());     // we walked it backwards

    cout << "YES\n" << dist[tr][tc] << '\n' << path << '\n';
    return 0;
}