# Stress tests

Extra assurance beyond the official-example fixtures in `tests/`, for the two
solutions whose logic is subtle:

- `stress_1735.py` — 400 random small instances of CSES 1735 (range add /
  range set / range sum), cross-checked against a naive Python simulator of
  the array. Result: 0 mismatches.
- `stress_46f.py` — 500 random small instances of CF 46F, cross-checked
  against an exhaustive BFS over the full state space (person positions × key
  holders × door open bits). The BFS oracle enforces the statement's exact move
  rules: a door is opened **and closed** only by its key holder standing in one
  of the two rooms it joins, and the day must **end with every door locked
  again** (Friday is observed locked). Getting those two clauses wrong makes the
  oracle too permissive and yields false mismatches against the correct DSU
  solution. Instance sizes are capped so the BFS state space
  `n^k · k^m · 2^m` stays ≤ 1000, keeping the run fast; logic bugs are
  size-independent, and the two official examples (incl. the tricky "NO" case)
  are covered by the fixtures in `../tests/`. Result: 0 mismatches.

Run from the parent directory (they expect `build/` to exist — run
`./run_tests.sh` first):

    cd .. && ./run_tests.sh >/dev/null && python3 stress_tests/stress_1735.py && python3 stress_tests/stress_46f.py
