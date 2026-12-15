import random, subprocess, sys
BIN = "build/p6_10_range_updates_sums"
random.seed(1735)
fails = 0
for trial in range(400):
    n = random.randint(1, 8); q = random.randint(1, 12)
    cur = [random.randint(1, 6) for _ in range(n)]
    lines = [f"{n} {q}", " ".join(map(str, cur))]
    expected = []
    for _ in range(q):
        t = random.choice([1, 2, 3])
        l = random.randint(1, n); r = random.randint(l, n)
        if t == 3:
            lines.append(f"3 {l} {r}")
            expected.append(str(sum(cur[l-1:r])))
        else:
            x = random.randint(1, 6)
            lines.append(f"{t} {l} {r} {x}")
            if t == 1:
                for i in range(l-1, r): cur[i] += x
            else:
                for i in range(l-1, r): cur[i] = x
    inp = "\n".join(lines) + "\n"
    got = subprocess.run([BIN], input=inp, capture_output=True, text=True).stdout
    exp = "\n".join(expected) + ("\n" if expected else "")
    if got != exp:
        fails += 1
        print(f"MISMATCH trial {trial}\ninput:\n{inp}\nexpected:\n{exp}\ngot:\n{got}")
        if fails > 2: sys.exit(1)
print(f"p6_10: 400 random trials, {fails} mismatches vs brute force")
