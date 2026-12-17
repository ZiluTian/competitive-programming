#!/usr/bin/env python3
"""Scale + boundary stress: every OP at its stated maximum scale and on
exact integer boundaries — the rows the small random instances never
reach.  Each boundary here is a claim the chapter makes:

op3_1: exp2 cutoff at 26/27 (2^26 = 67108864 fits, 2^27 = 134217728
       does not); n3 budget boundary at 464/465 (464^3 = 99897344 fits,
       465^3 = 100544625 does not); n2 == 10^8 exactly at n = 10^4
       (equality counts as FITS); n3 cutoff boundary at 10^6/10^6+1;
       max scale n = 10^9 and n = 10^18.
op3_2: the 2x-band edges (2*est == tl -> FITS, est == tl -> TIGHT),
       L(1) = 0 (est 0 -> FITS), tier-5 cutoff just past 10^6.
op3_3: the exact 1 MB boundary (131072 * 8 = 1048576 -> FITS, one
       element more -> OVER), the one-byte plan, and the max plan
       (64 * 10^9 * 8 bytes vs a 4096 MB limit -> OVER).
op3_4: W(2^60) = 2^61 - 1 (the int64 ceiling of the stated range),
       2^59 / 2^59+1 sharing one bill, W(10^18), and — the point of
       this whole OP — the CLOSED FORM cross-checked against the
       LITERAL SIMULATION (doubling_sim) for every n in 1..300, every
       2^k +/- 1 for k <= 20, and random n up to 10^6.
op3_5: max constants (est past int64 -> NEITHER), the exact tie
       (equal est -> PICK A), each verdict combination, and the 2x-band
       edge on plan A.

Seed 313131 (scales stress).  Usage: python3 stress_scales.py [rounds]
(default 3)
"""
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "tests"))
from stress_lib import build, run, dump_failure  # noqa: E402
import oracles as orc  # noqa: E402

ROUNDS = int(sys.argv[1]) if len(sys.argv) > 1 else 3
rng = random.Random(313131)  # scales stress seed


def sp(*xs):
    return " ".join(str(x) for x in xs)


# ------------------------------------------------------------------
# Fixed boundary rows (identical every round; the oracle verifies them
# from first principles, the program must agree).
# ------------------------------------------------------------------
OP3_1_BOUNDARY_NS = [26, 27, 464, 465, 10**4, 10**4 + 1,
                     10**6, 10**6 + 1, 10**9, 10**18]

OP3_2_BOUNDARY_ROWS = [
    (10**6, 1, 1000, 2000),    # 2*est == tl exactly -> FITS
    (10**6, 1, 1000, 1000),    # est == tl exactly   -> TIGHT
    (1, 2, 1, 1),              # L(1) = 0 -> est 0   -> FITS
    (10**6 + 1, 5, 1, 10**4),  # tier-5 cutoff: (10^6+1)^3 -> OVER
    (10**9, 5, 1, 1),          # tier-5 cutoff: 10^27 -> OVER
    (10**9, 3, 10**4, 10**4),  # max est inside tier 3 -> OVER
]

OP3_3_BOUNDARY_CASES = [
    # (ml_mb, n, elems, count)
    (1, 131072, 8, 1),         # exactly 1 MB -> FITS
    (1, 131073, 8, 1),         # one element over -> OVER
    (1, 1, 1, 1),              # the one-byte plan -> FITS
    (4096, 10**9, 1, 4),       # 4*10^9 <= 4294967296 -> FITS
    (4096, 10**9, 1, 5),       # 5*10^9 > 4294967296  -> OVER
    (4096, 10**9, 8, 64),      # the max plan -> OVER
]

OP3_4_BOUNDARY_NS = [1, 2, 3, 4, 5, 8, 16, 17, 10**18,
                     2**59, 2**59 + 1, 2**60]

OP3_5_BOUNDARY_CASES = [
    # (n, a, b, c, q, cost, tl_ms)
    (10**9, 10**6, 10**6, 10**6, 10**9, 10**4, 1),   # max -> NEITHER
    (16, 2, 2, 1, 16, 1, 1000),                       # exact tie -> A
    (2 * 10**5, 1500, 1500, 150, 2 * 10**5, 1, 1000),  # both TIGHT, B smaller -> B
    (2 * 10**5, 10, 5, 100, 10**5, 10, 1000),         # A FITS, B OVER
    (10**9, 1, 1, 1, 10**9, 1, 10**4),                # A FITS, B OVER (huge tl)
]


def ladder_text(n):
    lines, fits = [], 0
    for name, ops, verd in orc.ladder_rows(n):
        if ops is None:
            lines.append(f"{name} OVER")
        else:
            if verd == "FITS":
                fits += 1
            lines.append(f"{name} {ops} {verd}")
    lines.append(f"fits: {fits}")
    return "\n".join(lines) + "\n"


def two_text(n, a, b, c, q, cost, tl_ms):
    lines, pick = orc.two_algos(n, a, b, c, q, cost, tl_ms)
    return "\n".join(lines) + f"\nPICK {pick}\n"


def scale_op3_1():
    exe = build("op3_1_ladder")
    for rd in range(ROUNDS):
        ns = list(OP3_1_BOUNDARY_NS)
        # random scale: n anywhere in [1, 10^18], biased to the cutoff
        # neighborhoods (10^6 +/- 2, 26/27 already covered above)
        ns += [rng.choice([10**6 - 2, 10**6 - 1, 10**6, 10**6 + 1,
                           10**6 + 2, 25, 26, 27, 28, 463, 464, 465, 466])
               for _ in range(6)]
        inp = f"{len(ns)}\n" + "\n".join(str(n) for n in ns) + "\n"
        want = "".join(ladder_text(n) for n in ns)
        got = run(exe, inp)
        if got != want:
            dump_failure(f"op3_1_rd{rd}", inp, got, want)
    print(f"op3_1 OK ({ROUNDS} rounds)")


def scale_op3_2():
    exe = build("op3_2_fit_verdict")
    for rd in range(ROUNDS):
        rows = list(OP3_2_BOUNDARY_ROWS)
        rows += [(rng.randint(1, 10**9), rng.randint(1, 5),
                  rng.randint(1, 10**4), rng.randint(1, 10**4))
                 for _ in range(8)]
        inp = f"{len(rows)}\n" + "\n".join(sp(*r) for r in rows) + "\n"
        want = "\n".join(orc.verdict(*r) for r in rows) + "\n"
        got = run(exe, inp)
        if got != want:
            dump_failure(f"op3_2_rd{rd}", inp, got, want)
    print(f"op3_2 OK ({ROUNDS} rounds)")


def scale_op3_3():
    """One invocation per case: the memory limit is a single per-file
    header value, so cases with different ml_mb cannot share a run."""
    exe = build("op3_3_memory_budget")
    for rd in range(ROUNDS):
        cases = list(OP3_3_BOUNDARY_CASES)
        cases += [(rng.randint(1, 4096), rng.randint(1, 10**9),
                   rng.randint(1, 8), rng.randint(1, 64)) for _ in range(8)]
        for ml_mb, n, elems, count in cases:
            inp = sp(ml_mb, 1) + "\n" + sp(n, elems, count) + "\n"
            want = orc.memory_verdict(n, elems, count, ml_mb) + "\n"
            got = run(exe, inp)
            if got != want:
                dump_failure(f"op3_3_rd{rd}", inp, got, want)
    print(f"op3_3 OK ({ROUNDS} rounds)")


def scale_op3_4():
    """The closed form vs the literal simulation — the two mechanisms
    must agree at every scale, and the program must match both."""
    exe = build("op3_4_doubling_bill")
    for rd in range(ROUNDS):
        ns = list(OP3_4_BOUNDARY_NS)
        # every n in 1..300 (small scale, simulation is cheap)
        ns += list(range(1, 301))
        # every 2^k +/- 1 for k <= 20 (the power-of-two neighborhood,
        # where an off-by-one in the closed form would show up first)
        for k in range(21):
            ns += [2**k - 1, 2**k, 2**k + 1]
        ns = sorted({n for n in ns if 1 <= n <= 2**60})
        # random n up to 10^6: simulation stays fast
        ns += [rng.randint(1, 10**6) for _ in range(20)]
        ns = sorted(set(ns))
        # 2^60 is the max; skip anything above it (none of the above is)
        inp = f"{len(ns)}\n" + "\n".join(str(n) for n in ns) + "\n"
        # three-way check where simulation is affordable: program ==
        # closed form == simulation for every n <= 10^6; above that the
        # simulation is O(n) Python and 2^60 steps would never finish,
        # so the big boundary values are checked against the closed form
        # only (the C++ and the Python closed forms are independent
        # mechanisms: __builtin_clzll vs bit_length)
        want_cf = "\n".join(sp(*orc.doubling(n)) for n in ns) + "\n"
        for n in ns:
            if n > 10**6:
                continue
            sim = orc.doubling_sim(n)
            cf = orc.doubling(n)
            if sim != cf:
                dump_failure(f"op3_4_oracle_rd{rd}",
                             f"oracle disagreement at n={n}\n",
                             str(sim), str(cf))
        got = run(exe, inp)
        if got != want_cf:
            dump_failure(f"op3_4_rd{rd}", inp, got, want_cf)
    print(f"op3_4 OK ({ROUNDS} rounds, closed form == simulation "
          f"== program)")


def scale_op3_5():
    """One invocation per case: the spec is a single instance per run."""
    exe = build("op3_5_two_algorithms")
    for rd in range(ROUNDS):
        cases = list(OP3_5_BOUNDARY_CASES)
        cases += [(rng.randint(1, 10**9), rng.randint(1, 10**6),
                   rng.randint(1, 10**6), rng.randint(1, 10**6),
                   rng.randint(1, 10**9), rng.randint(1, 10**4),
                   rng.randint(1, 10**4)) for _ in range(8)]
        for cs in cases:
            inp = sp(*cs) + "\n"
            want = two_text(*cs)
            got = run(exe, inp)
            if got != want:
                dump_failure(f"op3_5_rd{rd}", inp, got, want)
    print(f"op3_5 OK ({ROUNDS} rounds)")


def main():
    scale_op3_1()
    scale_op3_2()
    scale_op3_3()
    scale_op3_4()
    scale_op3_5()
    print(f"stress_scales: all five OPs OK, seed 313131, {ROUNDS} rounds each")


if __name__ == "__main__":
    main()
