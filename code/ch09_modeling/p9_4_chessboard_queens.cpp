// CSES 1624 "Chessboard and Queens" — https://cses.fi/problemset/task/1624
//
// Place 8 queens on an 8x8 board so none attacks another; only free
// ('.') squares may hold a queen.  Reserved ('*') squares do NOT block
// attacks — the statement's one real trap.
//
// Modeling move (simplify, then re-add the constraint): the clean version
// is the classic 8-queens count (92 on an empty board).  Eight non-
// attacking queens on 8 rows means exactly one per row and one per
// column — a permutation — so a backtracking search over rows with
// column/diagonal masks enumerates every candidate in 8! = 40320 worst
// case.  The reserved squares re-enter only as a feasibility mask: a
// queen may not be *placed* on '*', but her lines of attack still cross
// reserved squares freely.
#include <iostream>
#include <string>
#include <vector>

using namespace std;

int free_mask[8];  // per row: bitmask of columns that are free

int count_ways(int row, int cols, int ld, int rd) {
    if (row == 8) return 1;
    int total = 0;
    int avail = free_mask[row] & ~(cols | ld | rd);
    while (avail) {
        int bit = avail & -avail;
        avail ^= bit;
        total += count_ways(row + 1, cols | bit, (ld | bit) << 1, (rd | bit) >> 1);
    }
    return total;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    for (int r = 0; r < 8; ++r) {
        string line;
        cin >> line;
        int mask = 0;
        for (int c = 0; c < 8; ++c)
            if (line[c] == '.') mask |= 1 << c;
        free_mask[r] = mask;
    }

    cout << count_ways(0, 0, 0, 0) << '\n';
    return 0;
}