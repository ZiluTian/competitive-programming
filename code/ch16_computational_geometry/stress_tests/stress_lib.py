#!/usr/bin/env python3
"""Shared helpers for the Ch. 16 stress tests: locate/compile binaries,
run them on generated inputs, and report mismatches."""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def build(name):
    """Return the path of the compiled binary for <name>.cpp, compiling
    it if missing or out of date."""
    exe = os.path.join(ROOT, "build", name)
    src = os.path.join(ROOT, name + ".cpp")
    if (not os.path.exists(exe)) or os.path.getmtime(src) > os.path.getmtime(exe):
        os.makedirs(os.path.join(ROOT, "build"), exist_ok=True)
        r = subprocess.run(["g++", "-std=c++20", "-O2", "-o", exe, src],
                           capture_output=True, text=True)
        if r.returncode != 0:
            sys.exit(f"compile failed for {src}:\n{r.stderr}")
    return exe


def run(exe, inp):
    """Run the binary on `inp` (string), return stdout; abort on error."""
    r = subprocess.run([exe], input=inp, capture_output=True, text=True,
                       timeout=60)
    if r.returncode != 0:
        sys.exit(f"{exe} exited {r.returncode}\nstderr: {r.stderr}\ninput:\n{inp}")
    return r.stdout


def dump_failure(tag, inp, got_a, got_b):
    path = os.path.join(HERE, f"FAIL_{tag}.in")
    with open(path, "w") as f:
        f.write(inp)
    print(f"MISMATCH ({tag}) — failing input saved to {path}")
    print("--- output A ---")
    print(got_a)
    print("--- output B ---")
    print(got_b)
    sys.exit(1)
