#!/usr/bin/env bash
# Compile every solution and check its output against tests/.
# Two test modes:
#   exact   - diff stdout against tests/<name>*.out (unique-answer problems)
#   checker - if tests/<name>.check.py exists, pipe stdout to it:
#             python3 tests/<name>.check.py <input-file> -
#             exit 0 = valid.  Used for problems whose judge accepts ANY
#             valid solution (CSES "you can print any valid solution"),
#             mirroring the official special judge.
# Usage: ./run_tests.sh          (override compiler: CXX=clang++ ./run_tests.sh)
set -u
cd "$(dirname "$0")"

CXX=${CXX:-g++}
CXXFLAGS=${CXXFLAGS:--std=c++20 -O2 -Wall -Wextra}
BUILD=build
mkdir -p "$BUILD"

pass=0
fail=0

for src in *.cpp; do
    name="${src%.cpp}"
    if ! $CXX $CXXFLAGS -o "$BUILD/$name" "$src"; then
        echo "COMPILE FAIL: $src"
        fail=$((fail + 1))
        continue
    fi
    found=0
    checker=""
    [ -f "tests/$name.check.py" ] && checker="tests/$name.check.py"
    for tin in tests/"$name"*.in; do
        [ -e "$tin" ] || continue
        found=1
        tout="${tin%.in}.out"
        if got=$("$BUILD/$name" < "$tin" 2>/dev/null); then
            if [ -n "$checker" ]; then
                if printf '%s\n' "$got" | python3 "$checker" "$tin" - >/dev/null 2>&1; then
                    echo "PASS  $name  < $(basename "$tin")  (checker)"
                    pass=$((pass + 1))
                else
                    echo "FAIL  $name  < $(basename "$tin")  (checker rejected)"
                    echo "  got:"; printf '%s\n' "$got" | sed 's/^/    /'
                    fail=$((fail + 1))
                fi
            elif [ -f "$tout" ] && [ "$got" = "$(cat "$tout")" ]; then
                echo "PASS  $name  < $(basename "$tin")"
                pass=$((pass + 1))
            else
                echo "FAIL  $name  < $(basename "$tin")"
                if [ -f "$tout" ]; then
                    echo "  expected:"; sed 's/^/    /' "$tout"
                fi
                echo "  got:"; echo "$got" | sed 's/^/    /'
                fail=$((fail + 1))
            fi
        else
            echo "FAIL  $name  < $(basename "$tin")  (nonzero exit)"
            fail=$((fail + 1))
        fi
    done
    [ "$found" -eq 1 ] || echo "SKIP  $name (no tests)"
done

echo "----------------------------------------"
echo "fixture pass: $pass passed, $fail failed"

# ----------------------------------------
# Sanitizer pass: rebuild every solution with ASan+UBSan and re-run
# its fixtures.  Catches out-of-bounds and UB that -O2 hides.
# Same checker convention as the fixture pass above: the checker is
# keyed by SOLUTION name (tests/<sol>.check.py).
# ----------------------------------------
echo "--- sanitizer pass (ASan + UBSan) ---"
BUILD_ASAN=build_asan
mkdir -p "$BUILD_ASAN"
asan_pass=0
asan_fail=0
SANFLAGS="-std=c++20 -O1 -g -fsanitize=address,undefined -fno-sanitize-recover=all"

for src in *.cpp; do
    name="${src%.cpp}"
    if ! $CXX $SANFLAGS -o "$BUILD_ASAN/$name" "$src"; then
        echo "COMPILE FAIL (san): $src"
        asan_fail=$((asan_fail + 1))
        continue
    fi
    checker=""
    [ -f "tests/$name.check.py" ] && checker="tests/$name.check.py"
    san_found=0
    for tin in tests/"$name"*.in; do
        [ -e "$tin" ] || continue
        san_found=1
        base="${tin%.in}"
        err="$BUILD_ASAN/$(basename "$tin").err"
        got=$("$BUILD_ASAN/$name" < "$tin" 2>"$err")
        rc=$?
        if [ -n "$checker" ]; then
            if printf '%s\n' "$got" | python3 "$checker" "$tin" - >/dev/null 2>&1; then
                asan_pass=$((asan_pass + 1)); echo "PASS(san) $name  < $(basename "$tin")"
            else
                asan_fail=$((asan_fail + 1)); echo "FAIL(san) $name  < $(basename "$tin")"
            fi
        elif [ -f "$base.out" ]; then
            if [ "$got" = "$(cat "$base.out")" ]; then
                asan_pass=$((asan_pass + 1)); echo "PASS(san) $name  < $(basename "$tin")"
            else
                asan_fail=$((asan_fail + 1)); echo "FAIL(san) $name  < $(basename "$tin")"
            fi
        fi
        if [ -s "$err" ]; then
            asan_fail=$((asan_fail + 1))
            echo "SANITIZER DIAGNOSTIC: $name < $(basename "$tin")"; cat "$err"
        fi
    done
    [ "$san_found" -eq 1 ] || echo "SKIP(san) $name (no tests)"
done

echo "----------------------------------------"
echo "sanitizer pass: $asan_pass passed, $asan_fail failed"
echo "========================================"
echo "TOTAL: $((pass + asan_pass)) passed, $((fail + asan_fail)) failed"
[ "$fail" -eq 0 ] && [ "$asan_fail" -eq 0 ]