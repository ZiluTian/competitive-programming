#!/usr/bin/env python3
"""Generate and verify the Ch. 3 fixtures in tests/.

Every fixture's expected output below is HAND-DERIVED from the problem
statements (worked examples plus boundary cases), then the compiled C++
program is run on the input and must agree — the fixture is only written
if program == hand.  Each hand derivation is additionally cross-checked
against tests/oracles.py (independent Python mechanisms), so a typo in a
hand string is caught even before the programs run.

The reference components ref_budget / ref_amortized are fixed demos:
their expected outputs are derived line by line from the oracle ladder
and an independent stack replay.  ref_benchmark is TIMING output: it is
validity-checked by tests/ref_benchmark.check.py (structure + plausible
rate band), never exact-diffed.

Usage: python3 make_fixtures.py [--force]
  --force rewrites fixtures that already exist; without it, an existing
  fixture with DIFFERENT content aborts the run (fixtures are committed
  artifacts, not disposable output).
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from oracles import (BUDGET, ladder_rows, verdict, memory_verdict,   # noqa: E402
                     doubling, two_algos)
FORCE = "--force" in sys.argv

# ---------------------------------------------------------------------------
# (program, fixture-name, input-string, hand-derived expected output)
# ---------------------------------------------------------------------------
FIXTURES = [
    # ---- OP 3.1 reading the ladder ----
    # n=5: every tier small; ceil(log2 5)=3, floor(sqrt 5)=2, 5*3=15,
    # 5*2=10, 25, 125, 2^5=32.  All nine FIT the 10^8 budget.
    ("op3_1_ladder", "example",
     "1\n5\n",
     "c 1 FITS\nlogn 3 FITS\nsqrtn 2 FITS\nn 5 FITS\nnlogn 15 FITS\n"
     "nsqrtn 10 FITS\nn2 25 FITS\nn3 125 FITS\nexp2 32 FITS\nfits: 9\n"),
    # Boundaries, hand-checked:
    #   26: 2^26 = 67108864 FITS (all nine)
    #   27: exp2 cutoff (2^27 = 134217728 > 10^8) -> fits: 8
    #   464: 464^3 = 99897344 FITS; 465^3 = 100544625 OVER (count shown,
    #        465 <= 10^6 so the count is computed) -> fits: 7
    #   10000: n2 = 10^8 EXACTLY -> FITS (equality counts); n3 = 10^12 OVER
    #   10001: n2 = 100020001 OVER; 10001^3 = 1000300030001 OVER
    ("op3_1_ladder", "boundaries",
     "6\n26\n27\n464\n465\n10000\n10001\n",
     "c 1 FITS\nlogn 5 FITS\nsqrtn 5 FITS\nn 26 FITS\nnlogn 130 FITS\n"
     "nsqrtn 130 FITS\nn2 676 FITS\nn3 17576 FITS\nexp2 67108864 FITS\n"
     "fits: 9\n"
     "c 1 FITS\nlogn 5 FITS\nsqrtn 5 FITS\nn 27 FITS\nnlogn 135 FITS\n"
     "nsqrtn 135 FITS\nn2 729 FITS\nn3 19683 FITS\nexp2 OVER\n"
     "fits: 8\n"
     "c 1 FITS\nlogn 9 FITS\nsqrtn 21 FITS\nn 464 FITS\nnlogn 4176 FITS\n"
     "nsqrtn 9744 FITS\nn2 215296 FITS\nn3 99897344 FITS\nexp2 OVER\n"
     "fits: 8\n"
     "c 1 FITS\nlogn 9 FITS\nsqrtn 21 FITS\nn 465 FITS\nnlogn 4185 FITS\n"
     "nsqrtn 9765 FITS\nn2 216225 FITS\nn3 100544625 OVER\nexp2 OVER\n"
     "fits: 7\n"
     "c 1 FITS\nlogn 14 FITS\nsqrtn 100 FITS\nn 10000 FITS\n"
     "nlogn 140000 FITS\nnsqrtn 1000000 FITS\nn2 100000000 FITS\n"
     "n3 1000000000000 OVER\nexp2 OVER\nfits: 7\n"
     "c 1 FITS\nlogn 14 FITS\nsqrtn 100 FITS\nn 10001 FITS\n"
     "nlogn 140014 FITS\nnsqrtn 1000100 FITS\nn2 100020001 OVER\n"
     "n3 1000300030001 OVER\nexp2 OVER\nfits: 6\n"),
    # Past every linear-ish tier's reach:
    #   10^9: floor(sqrt 10^9) = 31622 (31622^2 = 999950884 <= 10^9 <
    #         31623^2 = 1000014129); n3/exp2 cutoff -> fits: 3 (c, logn, sqrtn)
    #   10^18: log2 = 60 FITS; sqrtn = 10^9 is itself OVER the 10^8 budget
    #         (first hand-derivation said FITS — the assert pipeline caught
    #         it); n3/exp2 cutoff -> fits: 2 (c, logn)
    ("op3_1_ladder", "huge",
     "2\n1000000000\n1000000000000000000\n",
     "c 1 FITS\nlogn 30 FITS\nsqrtn 31622 FITS\nn 1000000000 OVER\n"
     "nlogn 30000000000 OVER\nnsqrtn 31622000000000 OVER\n"
     "n2 1000000000000000000 OVER\nn3 OVER\nexp2 OVER\nfits: 3\n"
     "c 1 FITS\nlogn 60 FITS\nsqrtn 1000000000 OVER\nn 1000000000000000000 OVER\n"
     "nlogn 60000000000000000000 OVER\nnsqrtn 1000000000000000000000000000 OVER\n"
     "n2 1000000000000000000000000000000000000 OVER\nn3 OVER\nexp2 OVER\n"
     "fits: 2\n"),

    # ---- OP 3.2 the fit verdict ----
    # Rows, hand-computed (est_ns = ops*cost, tl_ns = tl_ms*10^6):
    #   1000 tier2: ops = 1000*10 = 10^4, est = 10^6, tl = 10^7:
    #               2*est <= tl -> FITS
    #   10^6 tier1 cost 1000: est = 10^9 = tl -> TIGHT (2*est > tl)
    #   same but tl 2000: 2*est == tl -> FITS (the 2x boundary)
    #   10^6 tier4 cost 10: est = 10^13 > tl = 10^7 -> OVER
    #   10^9 tier5: cutoff -> OVER
    ("op3_2_fit_verdict", "example",
     "5\n1000 2 100 10\n1000000 1 1000 1000\n1000000 1 1000 2000\n"
     "1000000 4 10 10\n1000000000 5 1 1\n",
     "FITS\nTIGHT\nFITS\nOVER\nOVER\n"),
    # Edges: L(1) = 0 makes ops 0 (est 0 <= tl -> FITS);
    # 10^9 tier3: ops = 10^9*31622, est = 3.1622*10^17 > tl = 10^10 -> OVER;
    # 464 tier5 cost 1 tl 100: est = 99897344 <= 10^8 but 2*est > -> TIGHT
    ("op3_2_fit_verdict", "edge",
     "3\n1 2 1 1\n1000000000 3 10000 10000\n464 5 1 100\n",
     "FITS\nOVER\nTIGHT\n"),

    # ---- OP 3.3 the memory budget ----
    # 256 MB = 268435456 bytes:
    #   10^7*8*1 = 80000000 FITS; *3 = 240000000 FITS; *4 = 320000000 OVER;
    #   2*10^6*1*64 = 128000000 FITS
    ("op3_3_memory_budget", "example",
     "256 4\n10000000 8 1\n10000000 8 3\n10000000 8 4\n2000000 1 64\n",
     "FITS\nFITS\nOVER\nFITS\n"),
    # 1 MB = 1048576 bytes: 131072*8 = 1048576 EXACTLY -> FITS (equality);
    # 131073*8 = 1048584 -> OVER
    ("op3_3_memory_budget", "boundary",
     "1 2\n131072 8 1\n131073 8 1\n",
     "FITS\nOVER\n"),
    # Max plan: 64*10^9*8 = 512000000000 vs 4096 MB = 4294967296 -> OVER
    ("op3_3_memory_budget", "max",
     "4096 1\n1000000000 8 64\n",
     "OVER\n"),

    # ---- OP 3.4 the doubling bill ----
    # W(n) = 2^m - 1, m = bit_length(n); L = 2^(m-1).  Hand-simulated:
    #   n=1: copy 1 -> W=1 L=1;  n=2: copies 1,2 -> W=3 L=2;
    #   n=3: W=3 L=2;  n=4: copies 1,2,4 -> W=7 L=4;  n=5..7: W=7 L=4;
    #   n=8: copies 1,2,4,8 -> W=15 L=8
    ("op3_4_doubling_bill", "example",
     "8\n1\n2\n3\n4\n5\n6\n7\n8\n",
     "1 1\n3 2\n3 2\n7 4\n7 4\n7 4\n7 4\n15 8\n"),
    # n=1 -> 1 1;  n=2^60 (bitlen 61) -> W = 2^61-1 = 2305843009213693951,
    # L = 2^60 = 1152921504606846976
    ("op3_4_doubling_bill", "edge",
     "2\n1\n1152921504606846976\n",
     "1 1\n2305843009213693951 1152921504606846976\n"),
    # Powers-of-two neighborhood: 2^59 and 2^59+1 share the bill
    # (the extra push lands below the doubled capacity); 2^60 forces one
    # more doubling.
    ("op3_4_doubling_bill", "powers",
     "3\n576460752303423488\n576460752303423489\n1152921504606846976\n",
     "1152921504606846975 576460752303423488\n"
     "1152921504606846975 576460752303423488\n"
     "2305843009213693951 1152921504606846976\n"),

    # ---- OP 3.5 two algorithms ----
    # n=2*10^5 (L=18): A = 10*2*10^5 + 5*10^5 = 2500000, est 2.5*10^7 ns
    # <= tl/2 -> FITS;  B = 100*10^5*18 = 180000000, est 1.8*10^9 > 10^9
    # -> OVER;  PICK A.
    ("op3_5_two_algorithms", "example",
     "200000 10 5 100 100000 10 1000\n",
     "A 2500000 FITS\nB 180000000 OVER\nPICK A\n"),
    # Both TIGHT (est in (tl/2, tl]): A = 2000*2*10^5 + 1000*2*10^5 =
    # 6*10^8; B = 250*2*10^5*18 = 9*10^8; tl = 10^9 ns, cost 1.
    # Equal rank -> smaller est wins -> PICK A.
    ("op3_5_two_algorithms", "tight",
     "200000 2000 1000 250 200000 1 1000\n",
     "A 600000000 TIGHT\nB 900000000 TIGHT\nPICK A\n"),
    # Max constants: A = 10^6*10^9 + 10^6*10^9 = 2*10^15; B = 10^6*10^9*30
    # = 3*10^16 (L(10^9) = 30); cost 10^4 -> est 2*10^19 / 3*10^20, both
    # OVER against 1 ms -> NEITHER.  (est past int64 — the __int128 row.)
    ("op3_5_two_algorithms", "neither",
     "1000000000 1000000 1000000 1000000 1000000000 10000 1\n",
     "A 2000000000000000 OVER\nB 30000000000000000 OVER\nPICK NEITHER\n"),
    # Exact tie: n=16 (L=4), A = 2*16+2*16 = 64, B = 1*16*4 = 64; both
    # FITS, equal est -> the stated tie-break picks A.
    ("op3_5_two_algorithms", "tie",
     "16 2 2 1 16 1 1000\n",
     "A 64 FITS\nB 64 FITS\nPICK A\n"),
]

# ---------------------------------------------------------------------------
# Fixed demos: (program, expected-output string).  Input files are EMPTY
# (the `<name>*.in` glob needs a file to match; the demos read nothing).
# ---------------------------------------------------------------------------
def _ladder_demo_text():
    """ref_budget_demo expected output, derived from the oracle ladder."""
    lines = []
    for n in (10, 1000, 200000, 1000000, 1000000000):
        lines.append(f"n = {n}, budget = 100000000")
        for name, ops, verd in ladder_rows(n):
            if ops is None:
                lines.append(f"{name:<7s} OVER")
            else:
                lines.append(f"{name:<7s} {ops}  {verd}")
    return "\n".join(lines) + "\n"


def _amortized_demo_text():
    """ref_amortized_demo expected output: doubling table (simulation) +
    stack block (independent replay, ans verified by hand: next-greater-
    right of {5,3,2,5,1,9,4} is {9,5,5,9,9,-1,-1})."""
    cap, size, work, largest = 1, 0, 0, 0
    rows = ["doubling buffer: n  total_work  largest_single  final_cap"]
    for n in range(1, 18):
        size += 1
        if size == cap:
            work += cap
            largest = max(largest, cap)
            cap *= 2
        rows.append(f"{n:2d}          {work:6d}            "
                    f"{largest:2d}           {cap:2d}")
    a = [5, 3, 2, 5, 1, 9, 4]
    stack, ans, pushes, pops, worst, maxh = [], [], 0, 0, 0, 0
    for i in range(len(a) - 1, -1, -1):
        sp = 0
        while stack and a[stack[-1]] <= a[i]:
            stack.pop()
            pops += 1
            sp += 1
        worst = max(worst, sp)
        ans.append(a[stack[-1]] if stack else -1)
        stack.append(i)
        pushes += 1
        maxh = max(maxh, len(stack))
    ans.reverse()
    rows.append("stack a = 5 3 2 5 1 9 4 (next greater to the right)")
    rows.append("ans  =" + "".join(f" {x}" for x in ans))
    rows.append(f"pushes={pushes} pops={pops} total={pushes + pops} "
                f"max_height={maxh} worst_step_pops={worst}")
    rows.append("aggregate: total pops <= total pushes (each element pushed "
                f"once), so total <= 2n even though one step popped {worst}")
    return "\n".join(rows) + "\n"


REF_DEMOS = [
    ("ref_budget", _ladder_demo_text()),
    ("ref_amortized", _amortized_demo_text()),
]

# Cross-checks that run BEFORE any program: hand strings vs oracles.
def cross_check():
    # OP 3.1 fixtures vs the oracle ladder
    rows5 = ladder_rows(5)
    assert [(nm, op) for nm, op, _ in rows5] == [
        ("c", 1), ("logn", 3), ("sqrtn", 2), ("n", 5), ("nlogn", 15),
        ("nsqrtn", 10), ("n2", 25), ("n3", 125), ("exp2", 32)], rows5
    # boundary arithmetic, re-derived here from first principles
    assert 464**3 == 99897344 and 465**3 == 100544625
    assert 10000**2 == BUDGET and 10001**2 == 100020001
    assert 10001**3 == 1000300030001
    assert 2**26 == 67108864 and 2**27 == 134217728
    from math import isqrt
    assert isqrt(10**9) == 31622 and 31623**2 > 10**9
    assert isqrt(10**18) == 10**9
    # OP 3.2 rows
    assert verdict(1000, 2, 100, 10) == "FITS"
    assert verdict(10**6, 1, 1000, 1000) == "TIGHT"
    assert verdict(10**6, 1, 1000, 2000) == "FITS"
    assert verdict(10**6, 4, 10, 10) == "OVER"
    assert verdict(10**9, 5, 1, 1) == "OVER"          # cutoff path agrees
    assert verdict(1, 2, 1, 1) == "FITS"               # L(1) = 0
    assert verdict(10**9, 3, 10**4, 10**4) == "OVER"
    assert verdict(464, 5, 1, 100) == "TIGHT"
    # OP 3.3 rows
    assert memory_verdict(10**7, 8, 1, 256) == "FITS"
    assert memory_verdict(10**7, 8, 3, 256) == "FITS"
    assert memory_verdict(10**7, 8, 4, 256) == "OVER"
    assert memory_verdict(2 * 10**6, 1, 64, 256) == "FITS"
    assert memory_verdict(131072, 8, 1, 1) == "FITS"   # exact 1 MB
    assert memory_verdict(131073, 8, 1, 1) == "OVER"
    assert memory_verdict(10**9, 8, 64, 4096) == "OVER"
    # OP 3.4 rows: closed form AND simulation must agree with the hand strings
    assert doubling(1) == (1, 1)
    assert doubling(2**60) == (2**61 - 1, 2**60)
    assert doubling(2**59) == (2**60 - 1, 2**59)
    assert doubling(2**59 + 1) == (2**60 - 1, 2**59)
    # OP 3.5 rows
    la, pa = two_algos(2 * 10**5, 10, 5, 100, 10**5, 10, 1000)
    assert la == ["A 2500000 FITS", "B 180000000 OVER"] and pa == "A"
    la, pa = two_algos(2 * 10**5, 2000, 1000, 250, 2 * 10**5, 1, 1000)
    assert la == ["A 600000000 TIGHT", "B 900000000 TIGHT"] and pa == "A"
    la, pa = two_algos(10**9, 10**6, 10**6, 10**6, 10**9, 10**4, 1)
    assert la == ["A 2000000000000000 OVER", "B 30000000000000000 OVER"]
    assert pa == "NEITHER"
    la, pa = two_algos(16, 2, 2, 1, 16, 1, 1000)
    assert la == ["A 64 FITS", "B 64 FITS"] and pa == "A"
    # the oracle's own simulation cross-check (small n)
    from oracles import doubling_sim
    for n in (1, 2, 3, 4, 5, 8, 16, 17, 100, 1000):
        assert doubling_sim(n) == doubling(n), n
    print("cross-checks OK (hand derivations agree with oracles)")


def build(prog):
    exe = os.path.join(ROOT, "build", prog)
    src = os.path.join(ROOT, prog + ".cpp")
    os.makedirs(os.path.join(ROOT, "build"), exist_ok=True)
    r = subprocess.run(["g++", "-std=c++20", "-O2", "-Wall", "-Wextra",
                        "-o", exe, src], capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"compile failed for {src}:\n{r.stderr}")
    return exe


def run(exe, inp):
    r = subprocess.run([exe], input=inp, capture_output=True, text=True,
                       timeout=120)
    if r.returncode != 0:
        sys.exit(f"{exe} exited {r.returncode}: {r.stderr}")
    return r.stdout


def main():
    cross_check()
    written = 0
    aborted = False

    # OP fixtures
    for prog, tag, inp, hand in FIXTURES:
        path = os.path.join(HERE, f"{prog}_{tag}.in")
        opath = path[:-3] + ".out"
        if os.path.exists(opath) and not FORCE:
            existing = open(opath).read()
            if existing != hand:
                print(f"ABORT: {prog}_{tag}.out exists with DIFFERENT "
                      f"content; fixture drift is a bug, not a rewrite")
                aborted = True
                continue
            continue
        got = run(build(prog), inp)
        if got != hand:
            print(f"MISMATCH {prog}_{tag}: program disagrees with hand "
                  f"derivation — the fixture is NOT written")
            print("--- hand ---")
            print(hand)
            print("--- program ---")
            print(got)
            aborted = True
            continue
        with open(path, "w") as f:
            f.write(inp)
        with open(opath, "w") as f:
            f.write(hand)
        written += 1
        print(f"wrote {prog}_{tag}.in/.out")

    # Fixed demos: empty .in + expected .out
    for prog, hand in REF_DEMOS:
        path = os.path.join(HERE, f"{prog}_demo.in")
        opath = os.path.join(HERE, f"{prog}_demo.out")
        if os.path.exists(opath) and not FORCE:
            if open(opath).read() != hand:
                print(f"ABORT: {prog}_demo.out drift")
                aborted = True
            continue
        got = run(build(prog), "")
        if got != hand:
            print(f"MISMATCH {prog}_demo: program disagrees with hand "
                  f"derivation")
            import difflib
            print("".join(difflib.unified_diff(hand.splitlines(1),
                                               got.splitlines(1),
                                               "hand", "program")))
            aborted = True
            continue
        open(path, "w").write("")
        with open(opath, "w") as f:
            f.write(hand)
        written += 1
        print(f"wrote {prog}_demo.in/.out")

    if aborted:
        sys.exit(1)
    print(f"done: {written} fixture(s) written/verified")


if __name__ == "__main__":
    main()
