#!/usr/bin/env python3
"""Build the web-book data (docs/assets/volume1.json) from chapters/*.md.

The web book (docs/index.html + assets/book.js, served by GitHub Pages)
renders lessons from a JSON block schema:

    heading   {type, text, level, id}      # level 2/3/4 from ##/###/####
    paragraph {type, text}
    code      {type, language, text}       # language: cpp / bash / text
    table     {type, rows}                 # rows[0] is the header
    list      {type, ordered, items}
    quote     {type, paras}                # blockquote paragraphs
    rule      {type}                       # --- separators

Each lesson also carries `toc`: [{id, text, level}] for its h2 sections —
the anchors behind the sidebar chapter expansion and the in-chapter menu.

Run from the repo root:  python3 tools/build_book.py
Output:                  docs/assets/volume1.json  (compact, UTF-8)
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "assets" / "volume1.json"

# Chapter file -> (chapter number, short title, summary, takeaway).
# Order here is the reading order of the web book.
CHAPTERS = [
    ("ch01_landscape.md", 1, "The Landscape of Competitive Programming",
     "The book's opening chapter and its compass — what competitive "
     "programming is and how it differs from software engineering, the ICPC "
     "format read as a coordination problem (three people, one machine, five "
     "hours, one submission stream, a penalty for every wrong submission), "
     "the other circuits for context and why ICPC is its own sport, the "
     "anatomy of a problem (statement, constraints as setter intent, "
     "examples as format contract, judging and its verdicts), and a full "
     "start-to-finish tour of an original problem — statement, brute force "
     "as oracle, the sort-plus-two-pointer idea traced step by step, the "
     "overflow trap the maximum input springs, and the fixture-and-stress "
     "harness that closes the loop; the modeling mindset gets its first "
     "operational pass on a second original problem, and the team chapters "
     "get their first taste of the pen-and-keyboard division of labor.",
     "Competitive programming is translation — story to model, model to "
     "algorithm, algorithm to bytes a judge accepts — and the teams that win "
     "do each translation on paper before they pay for it in keystrokes."),
    ("ch02_cpp_toolkit.md", 2, "C++ for Competitive Programming",
     "The language and workflow layer — the one compile command and the "
     "warnings that matter, the essential STL with its two traps (unordered "
     "iteration order is unspecified; bitsets are compile-time sized), fast "
     "I/O and the EOF idiom, overflow discipline up to __int128, five "
     "undefined-behavior bug classes with their real sanitizer diagnostics, "
     "a personal template, and a two-pass test harness — every quoted output "
     "line is captured output of committed code.",
     "C++ buys speed by delegating responsibility: every container, operator, "
     "and optimization is a contract — and the harness is how you notice when "
     "you break one."),
    ("ch03_complexity_constraints.md", 3, "Complexity & Constraints",
     "The budget model and the constraint-reading skill — the 10⁸-ops/s "
     "planning rule with its measured 50× spectrum behind it, the nine-tier "
     "complexity ladder with the exact maximum n each tier supports (n log n "
     "dies at 4,347,826; n² at 10,000; n³ at 464; 2ⁿ at 26), time and memory "
     "limits read as statements about algorithms, the FITS/TIGHT/OVER verdict "
     "bands in integer nanoseconds, the aggregate method of amortized analysis "
     "counted on a doubling buffer and a monotone stack, and the "
     "commit-or-abandon decision under the contest clock — every quoted number "
     "a captured output of committed code.",
     "Constraints are statements about algorithms: every n, every time limit, "
     "every memory ceiling is the setter telling you which tier of the ladder "
     "the intended solution lives on — and thirty seconds of fits arithmetic "
     "before you code is the cheapest hour-saving device in the sport."),
    ("ch04_mathematics.md", 4, "Mathematics for Competitive Programming",
     "The number-theory and combinatorics toolkit — divisor-count sieves and "
     "divisor-block sums, SPF factorization of 10⁷ queries, modular "
     "exponentiation and Fermat's little theorem (including the exponentiation "
     "tower), factorial-table binomials, inclusion–exclusion over subset "
     "lattices, matrix exponentiation for linear recurrences at 10¹⁸, and "
     "expectation by state differences — every technique chosen by the "
     "constraint compass, every answer checked against oracles that share no "
     "code with it.",
     "The constraint tells you which structure the problem has — a sieve, a "
     "block, a subset lattice, a matrix power — and every technique here is a "
     "way of trading loop length for structure; once you name the structure, "
     "the loop disappears."),
    ("ch05_sorting_searching.md", 5, "Sorting, Searching & Binary Search",
     "The workhorse technique layer — comparators as legal total orders, the "
     "bounds family (lower_bound/upper_bound, hand-rolled and STL), the "
     "half-open binary-search loop with its two shapes and rounding rule, "
     "binary search on the answer with provable range endpoints, structure "
     "recognition in rotated arrays, searches inside ordered sets and heaps "
     "while they update, and order statistics by Fenwick binary lifting — "
     "every predicate monotone, every range endpoint a proof, every answer "
     "cross-checked against oracles that share no code with it.",
     "Every technique here is a way of asking less: sorting asks \"are these "
     "equal?\" once per neighbour instead of once per pair, binary search "
     "asks \"which side?\" log n times instead of scanning, and binary search "
     "on the answer turns \"find the best value\" into \"find the boundary of "
     "a yes/no question that never flips back\" — the whole craft is knowing "
     "which monotone question your problem is hiding."),
    ("ch06_data_structures.md", 6, "Data Structures",
     "Six workhorses for array problems — prefix sums, difference arrays, monotonic "
     "stacks and deques, union–find, Fenwick trees, sparse tables — chosen by a "
     "decision table, not by the story.",
     "Ask three questions in order — what is asked, does the data change, how many "
     "operations — and the structure chooses itself."),
    ("ch07_graph_algorithms.md", 7, "Graph Algorithms",
     "The graph toolkit — traversals, shortest paths, topological order, union–find, "
     "minimum spanning trees — plus the two disguises graphs love most: grids are "
     "graphs, and state spaces are graphs.",
     "Half of competitive programming is recognizing the disguise; the other half is "
     "knowing which fifty-line algorithm to pull out."),
    ("ch08_dynamic_programming.md", 8, "Dynamic Programming",
     "Derive DPs yourself — state, transition, order, base cases — across the families "
     "that cover most ICPC problems: 1D, knapsack, 2D/grid, interval, tree, bitmask.",
     "A DP is a proof that the future depends on the past only through a small "
     "summary — the state."),
    ("ch09_modeling.md", 9, "The Art of Modeling",
     "Take a problem that reads like a story and name the structure hidden inside it: "
     "the modeling loop as a team ritual, constraints as clues, three full case "
     "studies from statement to proven solution.",
     "The algorithm is the easy part; the model is the problem."),
    ("ch10_patterns.md", 10, "Common Problem-Solving Patterns",
     "The recurring solution shapes of contest problems — two pointers, sliding "
     "windows, prefix sums, event sweeps, greedy, meet in the middle, XOR tries, "
     "subset enumeration — each as a compressed theorem with the precondition "
     "that licenses it.",
     "Pattern recognition is not magic; it is constraint-reading plus "
     "precondition-checking, and it can be drilled."),
    ("ch11_greedy_proofs.md", 11, "Greedy Algorithms & Proofs",
     "Greedy algorithms you can prove — exchange arguments, loop invariants "
     "with contradiction, induction where the greedy stays ahead — plus the "
     "counterexample hunter that breaks your own greedy before the judge "
     "does, and the scheduling family where the word deadline means three "
     "different things.",
     "A greedy algorithm is a claim; a proof is what converts the claim into "
     "an algorithm you can trust under a hidden test."),
    ("ch12_string_algorithms.md", 12, "String Algorithms",
     "The string toolkit — polynomial hashing with a collision-safety ladder, "
     "KMP and the Z-function, tries, Aho–Corasick, two-cursor rotation, and "
     "Manacher's algorithm — every tool chosen by the constraint budget, and "
     "every fingerprint backed by a verification story.",
     "Strings are where verification meets probability: a wrong hash collides "
     "silently, so every fingerprint ships with an oracle or a bound."),
    ("ch13_advanced_data_structures.md", 13, "Advanced Data Structures",
     "Dynamic range queries and updates at scale — segment trees in both "
     "forms, lazy propagation with its composition laws, sqrt decomposition, "
     "queries over values (compressed Fenwick, merge-sort trees), Euler "
     "tours, heavy-light decomposition, persistent segment trees, and "
     "suffix arrays with LCP — every structure chosen by the merge table and "
     "verified against oracles that share no code with it.",
     "The question is never 'which data structure?' but 'what must a "
     "structure store to answer this query?'"),
    ("ch14_advanced_graph_algorithms.md", 14, "Advanced Graph Algorithms",
     "The graph's hard machinery — strongly connected components by Kosaraju "
     "and Tarjan, bridges and articulation points, binary-lifting and "
     "Euler-tour LCA, state-augmented Dijkstra, Dinic max-flow with min-cut "
     "extraction, node splitting, Kuhn and Hopcroft–Karp matching, and "
     "Hierholzer's Euler circuits — every construction built from the input "
     "graph, every algorithm checked against an oracle that shares no code "
     "with it.",
     "Most 'hard' graph problems are ordinary graph problems wearing a "
     "modeling costume: name the object before you write the loop."),
    ("ch15_advanced_techniques.md", 15, "Advanced Techniques",
     "The specialized tools that win hard problems — Sprague–Grundy for "
     "impartial games (Nim, staircase games, subtraction games, Wythoff), "
     "digit DP up to 10¹⁸, expectation via linearity and tail sums instead of "
     "outcome enumeration, Mahonian counting by inversions, CDQ divide & "
     "conquer for 3D dominance, binary search on the reals with a "
     "fixed-iteration discipline — plus the chapter's meta-skill: knowing "
     "WHEN a hard topic is actually needed.",
     "Every tool here is the same idea wearing a costume: put the right "
     "object into a state — a Grundy number, a digit prefix, an "
     "expectation, a rank, an interval — and the hard part collapses into "
     "a standard computation."),
    ("ch16_computational_geometry.md", 16, "Computational Geometry",
     "Exact primitives — signed area, orientation test, monotone chain, calipers — "
     "with an arithmetic plan that cannot overflow and cannot lie.",
     "Make every comparison exact whenever the inputs are integers."),
    ("ch17_icpc_team_dynamics.md", 17, "ICPC Team Dynamics",
     "Part V opens with the team half of the answer — the format's "
     "arithmetic turned into procedure: why three individuals lose (the "
     "single-keyboard bottleneck splits all work into serial keyboard work "
     "and parallel paper work), the three explicit roles (primary "
     "keyboarder, algorithm lead, verifier/researcher) with one-sentence "
     "handoffs and rotation, communication under pressure (problem names, "
     "the four-item note sheet, one voice), the two-lane machine strategy "
     "(paper first, keyboard only for what paper has proven), the "
     "chapter's arithmetic anchor — an original problem computing the ICPC "
     "penalty budget (first acceptance + 20 minutes per prior WA) from a "
     "submission log, with the strategic point that the score never prices "
     "time spent — plus the five-hour emotional arc, momentum and morale "
     "management, and four team drills.",
     "With one keyboard per team the bottleneck is never the code — it is "
     "the share of attention; the team wins by keeping every mind on a "
     "different problem while the hands execute what the paper has already "
     "proven."),
    ("ch18_contest_strategy.md", 18, "Contest Strategy & Time Management",
     "The clock half of Part V: the opening scan and difficulty ranking, "
     "the two-minute smell test that prices problems, the pacing plan — "
     "cheapest-first prefix selection with a proof of optimality (the "
     "exchange bound, verified exhaustively in the harness), the stuck "
     "protocol (2×-estimate trigger, verifier calls the pivot, one-line "
     "park), binary-search debugging and minimal reproducers, and the "
     "checkpoint schedule that keeps the plan honest for five hours.",
     "The clock is the only resource the score cannot see you spend — so "
     "budget it in minutes, checkpoint it hourly, and let the arithmetic "
     "of cheap-first decide what you attempt."),
    ("ch19_implementation_under_pressure.md", 19, "Implementation Under Pressure",
     "The keyboard half of Part V: named constants and the four-zone "
     "solution shape, the assert taxonomy (bound / constraint / "
     "invariant, with the __int128 self-check rule), the chapter's "
     "arithmetic anchor — an original overflow audit whose constraint "
     "set makes the worst-case sum 9*10^18, inside int64 with only "
     "2.48% headroom (Chapter 3's TIGHT band applied to types) — "
     "systematic testing (samples, then the five-slot derived edge "
     "list), the common-killer catalog (WA from overflow, TLE from I/O "
     "with a measured 0.048 s vs 0.220 s A/B, RE from bounds), and the "
     "endgame discipline that protects a working AC.",
     "The keyboarder's job is not to write code fast — it is to write "
     "code once; robustness is not caution, it is throughput."),
    ("ch20_practice_habit.md", 20, "Building a Practice Habit",
     "Part VI opens with the between-contest machinery: the durability "
     "argument (what is scheduled survives, what depends on feeling does "
     "not), the band-and-growth-zone choice rule (solve-rate bands, the "
     "edge is the curriculum), the four-step practice loop (attempt → "
     "struggle → editorial → reimplement from scratch, with thresholds), "
     "the chapter's arithmetic anchor — an original review scheduler "
     "implementing the book's spaced-repetition schedule (intervals 1, "
     "3, 7, 15, 31 days; a miss demotes; five successes graduate; the "
     "computed review queue is the day's practice plan) — the notebook's "
     "four sections, upsolving as the growth metric, and the structural "
     "view of the rating climb.",
     "Skill is not accumulated by solving problems — it is accumulated "
     "by repeating what you struggled with, on a schedule, until the "
     "struggle disappears."),
    ("ch21_mock_contests.md", 21, "Mock Contests & Training Plans",
     "Part VI's calendar chapter: the transfer argument (solving builds "
     "skill, mocks build a team), the anatomy of an effective mock "
     "(format, environment, roles run not assumed, public clock, freeze), "
     "the chapter's arithmetic anchor — an original standings table "
     "composing every team's score line (Ch. 17's penalty rule at league "
     "scale: first AC + 20 per prior same-problem WA) and ranking it "
     "through the full tie-break chain (solved desc, penalty asc, subs "
     "asc, letter) with dense ranks that never skip — the mock-running "
     "procedure, the post-mortem as procedure (standings read honestly, "
     "verdict history walked, stuck moments dated, upsolve list "
     "assigned), the weekly/monthly training plan, and the contest "
     "progression path from finishing contests to contending at world "
     "finals.",
     "Solving problems builds skill; sitting mocks builds a team — the "
     "difference is the clock, the machine, and the two people beside "
     "you."),
    ("ch22_resources.md", 22, "Resources & Going Beyond",
     "The book's final chapter and handoff: why the book ends where it "
     "begins (the craft is procedures, and the routine outlasts the book "
     "only if it is kept), the archives where the practice continues "
     "(Codeforces, AtCoder, USACO, past ICPC regionals and world "
     "finals), the canonical references that stand behind it "
     "(CP-Algorithms, the USACO Guide, the Competitive Programmer's "
     "Handbook, cppreference, the editorial culture), the chapter's "
     "arithmetic anchor — an original sustainable-routine greedy (make "
     "every week of a practice season sustainable under a weekly "
     "threshold by resting the largest days first, with an "
     "exchange-argument optimality proof) — the community that keeps a "
     "team current and un-alone, the routine that outlasts the book "
     "(daily queue, weekly plan, monthly mock, per-technique schedule), "
     "and the final word pointing to the appendices the team carries "
     "forward.",
     "A book is a starting hand, not a finish line — the team that keeps "
     "the routine after the last page is the team the book was written "
     "for."),
]

# Appendix file -> (letter, title, summary, takeaway).  Appendices are
# reference artifacts, not chapters: they carry a letter label (A–E), get
# ids after the 22 chapters (23–27), and form their own web-book group.
APPENDICES = [
    ("appendix_a_template.md", "A", "The C++ Contest Template",
     "The team's paste-ready starter (code/template.cpp): fast I/O, the "
     "book's typedefs, and the small shared library — floordiv/ceildiv, "
     "print128, modpow — quoted verbatim, with the minute-0 contest "
     "ritual and the smoke test that exercises the exact pasted bytes.",
     "The template is pasted at minute 0, before the first problem is "
     "read — a skeleton that is never a surprise is one you can extend "
     "at 4:30 AM."),
    ("appendix_b_complexity.md", "B", "The Complexity Cheat Sheet",
     "Chapter 3's budget model condensed to one table: constraint size "
     "in, viable algorithm out — the ladder's exact fixture-verified "
     "boundaries (n log n dies at 4,347,827; n² at 10,001; n³ at 465; "
     "2ⁿ at 27; n! at 12), the two-parameter rule, the read-the-"
     "constraint-backwards scan, and a common-technique complexity "
     "quick reference cross-referenced to the chapters that teach it.",
     "Read the constraint, not the problem — the maximum n already told "
     "you which complexities fit, and the intended algorithm is the "
     "fastest one that fits with margin."),
    ("appendix_c_formulas.md", "C", "The Formula & Identity Reference",
     "The book's standing formula reference: number theory and "
     "combinatorics (Ch. 4) and geometry (Ch. 16) as one-liners, each "
     "cross-referenced to the chapter that derives it — and every "
     "identity checked by appendices/verify_formulas.py (63 exact-"
     "arithmetic checks) so the reference cannot carry a formula that "
     "does not hold.",
     "Every formula here is a one-liner you should be able to derive, "
     "not just recall — a formula you cannot re-derive is one you will "
     "misapply at minute 200."),
    ("appendix_d_glossary.md", "D", "The Glossary",
     "The book's shared vocabulary in one place: the notation the book "
     "establishes (OP, P, drill, fixture, oracle, stress test, harness, "
     "colophon, growth band, practice loop, roles, the six-stage loop), "
     "the contest verdicts and scoreboard jargon (AC, WA, TLE, RE, MLE, "
     "penalty, freeze), and one-line algorithm/data-structure and math "
     "definitions — each book-specific term cross-referenced to the "
     "chapter that establishes it.",
     "A term defined once here is a term the book never has to "
     "re-explain — the glossary is the shared vocabulary the whole book "
     "is written in."),
    ("appendix_e_problems.md", "E", "Selected Problems with Full Solutions",
     "The book's curated study set: eight problems spanning the technical "
     "core (exponentiation, binary search on the answer, edit distance, "
     "the exchange argument, KMP, the convex hull) and the strategy "
     "chapters' own arithmetic anchors (the standings table, the "
     "sustainable routine) — each mapped to the chapter section that "
     "teaches it and the committed, tested program that proves its "
     "solution, with the six cited CSES links re-verified at write time.",
     "A curated problem is worth ten random ones — each entry below is "
     "mapped to the chapter that teaches its technique and to the tested "
     "program that proves its solution."),
]

GROUPS = [
    {"name": "Foundations", "label": "PART I", "ids": [1, 2, 3],
     "description": "Chapter 1 — the landscape: what a contest is, how a "
                     "team plays one, and a start-to-finish tour of a solved "
                     "problem; Chapter 2 — the C++ toolkit and the test "
                     "harness every later chapter assumes; Chapter 3 — the "
                     "budget model and the constraint-reading skill (the "
                     "complexity ladder, the fits verdict, commit-or-abandon) "
                     "that turns every constraint pair into a complexity "
                     "verdict."},
    {"name": "Core Algorithms & Data Structures", "label": "PART II",
     "ids": [4, 5, 6, 7, 8],
     "description": "Chapters 4–8 — the mathematics toolkit a third of every "
                    "problem set draws on (divisor sieves, factorization, "
                    "modular arithmetic, combinatorics, matrix exponentiation), "
                    "and the structures and algorithms every regional assumes "
                    "you know: sorting, searching, and binary search (the "
                    "bounds family, monotone predicates, order statistics), "
                    "data structures, graph algorithms, dynamic programming."},
    {"name": "Problem-Solving Technique", "label": "PART III", "ids": [9, 10, 11, 12],
     "description": "Chapters 9–12 — deciding what to reach for: modeling story problems "
                    "into structures you already know, the recurring solution patterns "
                    "with the preconditions that license them, the greedy proofs "
                    "that turn pattern recognition into certainty, and the string "
                    "algorithms where hashing meets verification."},
    {"name": "Advanced Topics", "label": "PART IV", "ids": [13, 14, 15, 16],
     "description": "Chapters 13, 14, 15, and 16 — the data-structure "
                     "toolkit that answers dynamic range queries at scale, the "
                     "advanced graph algorithms where components and flow "
                     "answer the hard questions, the specialized tools (game "
                     "values, digit DP, expectation, CDQ, numerical search) "
                     "that win hard problems, and computational geometry with "
                     "integer-first, exact arithmetic."},
     {"name": "Contest Strategy & Teamwork", "label": "PART V", "ids": [17, 18, 19],
      "description": "Chapters 17, 18, and 19 — the team, the clock, and "
                     "the keyboard: explicit roles with one-sentence "
                     "handoffs, names and notes, the two-lane machine "
                     "strategy, the penalty budget that prices every "
                     "submission decision, and the drills that make the "
                     "procedure instinct (Ch. 17); the opening scan, the "
                     "smell test, the pacing plan with its optimality "
                     "proof, the stuck protocol, and the checkpoint "
                     "schedule (Ch. 18); named constants, the assert "
                     "taxonomy, the overflow audit with its 2.48%-headroom "
                     "bound argument, the derived edge list, the "
                     "common-killer catalog, and the endgame discipline "
                     "that protects an AC (Ch. 19). Part V complete."},
     {"name": "Practice & Training", "label": "PART VI", "ids": [20, 21, 22],
      "description": "Chapters 20, 21, and 22 — the habit, the calendar, "
                     "and the handoff: the between-contest machinery (the "
                     "durability argument, the band-and-growth-zone choice "
                     "rule, the four-step practice loop, the review "
                     "scheduler that turns the notebook into a computed "
                     "plan, upsolving as the growth metric, and the "
                     "structural view of the rating climb) (Ch. 20); the "
                     "transfer argument, the anatomy of an effective mock, "
                     "the standings table that scores the submission log "
                     "through the full tie-break chain with dense ranks, "
                     "the post-mortem as procedure, the weekly/monthly "
                     "training plan, and the contest progression path "
                     "(Ch. 21); the handoff past the book — the archives, "
                     "the canonical references, the community, and the "
                     "sustainable routine that outlasts the last page, "
                     "anchored by the sustainable-routine greedy (Ch. 22). "
                     "Part VI complete; all 22 chapters delivered."},
]

HOME = {
    "headline": "From fundamentals to contest-ready.",
    "intro": "A comprehensive, C++-first handbook for ICPC-style team competitive "
             "programming — the concepts, the technique, and the teamwork that wins "
             "five-hour contests.",
    "coverFoot": "Concepts → Technique →<br>Strategy.",
    "aside": {"label": "Book status",
              "text": "Complete — all 22 chapters (1–22) and appendices A–E, every "
                      "worked example fixture-tested against runnable code, and the "
                      "full plan lives in outline.md."},
}

FENCE = re.compile(r"^```(\w*)\s*$")
HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*$")
LIST_ITEM = re.compile(r"^(\s*)([-*]|\d+[.)])\s+(.*)$")
TABLE_SEP_CELL = re.compile(r"^:?-{2,}:?$")
INLINE_MARK = re.compile(r"\*\*([^*]+)\*\*|\*([^*\n]+)\*|`([^`]+)`")
LINK_MARK = re.compile(r"\[([^\]]+)\]\([^)]+\)")


def plain_text(text):
    """Strip inline markdown (bold/italics/code/links) down to plain text."""
    text = INLINE_MARK.sub(lambda m: m.group(1) or m.group(2) or m.group(3), text)
    return LINK_MARK.sub(r"\1", text).strip()


def slugify(text):
    """URL-safe heading id: lowercase alphanumerics, spaces -> hyphens."""
    text = plain_text(text)
    text = text.replace("–", "-").replace("—", "-")
    text = re.sub(r"(?<=\d)\.(?=\d)", "-", text)  # 6.1 -> 6-1
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"[\s_]+", "-", text.strip().lower())
    text = re.sub(r"-+", "-", text).strip("-")
    return text or "section"


def split_table_row(line):
    """Split a markdown table row on unescaped pipes that are OUTSIDE inline
    code spans — cells like `|2A|` contain literal pipes."""
    raw = line.strip()
    if raw.startswith("|"):
        raw = raw[1:]
    if raw.endswith("|") and not raw.endswith("\\|"):
        raw = raw[:-1]
    cells, buf, in_code = [], [], False
    for ch in raw:
        if ch == "`":
            in_code = not in_code
            buf.append(ch)
        elif ch == "|" and not in_code:
            cells.append("".join(buf).strip())
            buf = []
        else:
            buf.append(ch)
    cells.append("".join(buf).strip())
    return cells


def is_table_sep(line):
    if "|" not in line:
        return False
    cells = split_table_row(line)
    return bool(cells) and all(TABLE_SEP_CELL.match(c) for c in cells)


def starts_block(line):
    """True if this line begins a construct that must interrupt a paragraph."""
    s = line.strip()
    return (not s or s.startswith(("```", ">", "#"))
            or s.startswith("|") or s in ("---", "***", "___")
            or LIST_ITEM.match(line) is not None)


def is_rule(line, lines, i):
    s = line.strip()
    if s not in ("---", "***", "___"):
        return False
    prev_ok = i == 0 or not lines[i - 1].strip()
    next_ok = i + 1 >= len(lines) or not lines[i + 1].strip()
    return prev_ok and next_ok


def split_indented(lines, i):
    """Collect an indented run starting at lines[i] (a blank-preceded nested
    block inside a list item). Returns (kind, payload, next_i) where kind is
    'code' or 'text'."""
    indent = len(lines[i]) - len(lines[i].lstrip())
    m = FENCE.match(lines[i].strip())
    if lines[i].strip().startswith("```"):
        lang = m.group(1) if m else ""
        body = []
        i += 1
        while i < len(lines) and not lines[i].strip().startswith("```"):
            body.append(lines[i])
            i += 1
        i += 1  # closing fence
        ded = min((len(l) - len(l.lstrip()) for l in body if l.strip()), default=indent)
        text = "\n".join(l[ded:] if l.strip() else "" for l in body)
        return "code", {"language": lang or "text", "text": text}, i
    body = []
    while i < len(lines):
        cur = lines[i]
        if not cur.strip():
            # blank: continue only if more indented content follows
            j = i
            while j < len(lines) and not lines[j].strip():
                j += 1
            if j >= len(lines) or lines[j][:1] not in (" ", "\t"):
                break
            i = j
            continue
        if cur[:1] not in (" ", "\t"):
            break
        body.append(cur.strip())
        i += 1
    return "text", {"text": " ".join(body)}, i


def parse_item(lines, i):
    """Parse one list item. Returns (text, nested_blocks, next_i).

    nested_blocks is non-empty when the item contains indented fenced code or
    indented paragraphs after a blank line (composite items get flattened by
    the caller into paragraph + code/paragraph blocks)."""
    m = LIST_ITEM.match(lines[i])
    indent = len(m.group(1))
    text = [m.group(3)]
    i += 1
    nested = []
    while i < len(lines):
        cur = lines[i]
        if not cur.strip():
            j = i
            while j < len(lines) and not lines[j].strip():
                j += 1
            if j >= len(lines):
                i = j
                break
            nxt = lines[j]
            deeper = nxt[:1] in (" ", "\t")
            marker = LIST_ITEM.match(nxt)
            same_level = marker is not None and len(marker.group(1)) == indent
            if deeper and not same_level:
                kind, payload, i = split_indented(lines, j)
                nested.append((kind, payload))
                continue
            i = j if j > i else i + 1
            break
        if cur[:1] in (" ", "\t"):
            # indented continuation or nested construct
            lm = LIST_ITEM.match(cur)
            if lm is not None and len(lm.group(1)) != indent:
                # deeper nested marker: treat its text as continuation
                text.append(lm.group(3))
            else:
                text.append(cur.strip())
            i += 1
            continue
        # column-0 line: next marker continues the list, anything else ends it
        break
    return " ".join(text), nested, i


def parse_markdown(text):
    lines = text.split("\n")
    title = None
    blocks = []
    i, n = 0, len(lines)
    while i < n:
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        # fenced code
        if line.startswith("```"):
            m = FENCE.match(line)
            lang = (m.group(1) if m else "") or "text"
            body = []
            i += 1
            while i < n and not lines[i].strip().startswith("```"):
                body.append(lines[i])
                i += 1
            i += 1
            blocks.append({"type": "code", "language": lang, "text": "\n".join(body)})
            continue
        # headings
        m = HEADING.match(line)
        if m and not line.lstrip().startswith("```"):
            level = min(len(m.group(1)), 4)
            if level == 1:
                if title is None:
                    title = m.group(2)
                i += 1
                continue
            blocks.append({"type": "heading", "text": m.group(2), "level": level})
            i += 1
            continue
        # horizontal rule
        if is_rule(line, lines, i):
            blocks.append({"type": "rule"})
            i += 1
            continue
        # blockquote
        if line.startswith(">"):
            paras, cur = [], []
            while i < n and lines[i].startswith(">"):
                content = lines[i][1:].lstrip()
                if not content:
                    if cur:
                        paras.append(" ".join(cur))
                        cur = []
                else:
                    if content.startswith("Source:") and cur:
                        paras.append(" ".join(cur))
                        cur = [content]
                    else:
                        cur.append(content)
                i += 1
            if cur:
                paras.append(" ".join(cur))
            blocks.append({"type": "quote", "paras": paras})
            continue
        # table
        if line.lstrip().startswith("|"):
            rows = []
            while i < n and lines[i].lstrip().startswith("|"):
                if is_table_sep(lines[i]):
                    i += 1
                    continue
                rows.append(split_table_row(lines[i]))
                i += 1
            if rows:
                blocks.append({"type": "table", "rows": rows})
            continue
        # list
        m = LIST_ITEM.match(line)
        if m:
            ordered = m.group(2)[0].isdigit()
            pending = []  # flat items for the current list block
            while i < n:
                lm = LIST_ITEM.match(lines[i])
                if not lm or len(lm.group(1)) != len(m.group(1)) \
                        or (lm.group(2)[0].isdigit() != ordered):
                    break
                item_text, nested, i = parse_item(lines, i)
                if nested:
                    if pending:
                        blocks.append({"type": "list", "ordered": ordered,
                                       "items": pending})
                        pending = []
                    blocks.append({"type": "paragraph", "text": item_text})
                    for kind, payload in nested:
                        if kind == "code":
                            blocks.append({"type": "code", **payload})
                        else:
                            blocks.append({"type": "paragraph", "text": payload["text"]})
                else:
                    pending.append(item_text)
            if pending:
                blocks.append({"type": "list", "ordered": ordered, "items": pending})
            continue
        # paragraph
        para = [line.strip()]
        i += 1
        while i < n and lines[i].strip() and not starts_block(lines[i]):
            para.append(lines[i].strip())
            i += 1
        blocks.append({"type": "paragraph", "text": " ".join(para)})
    return title, blocks


def count_words(blocks):
    total = 0
    for b in blocks:
        if b["type"] == "table":
            total += sum(len(c.split()) for row in b["rows"] for c in row)
        elif b["type"] == "list":
            total += sum(len(it.split()) for it in b["items"])
        elif b["type"] == "quote":
            total += sum(len(p.split()) for p in b["paras"])
        elif "text" in b:
            total += len(b["text"].split())
    return total


def main():
    lessons = []
    for idx, (fname, number, title, summary, takeaway) in enumerate(CHAPTERS, start=1):
        path = ROOT / "chapters" / fname
        text = path.read_text(encoding="utf-8")
        h1, blocks = parse_markdown(text)
        if h1 is None:
            sys.exit(f"error: {fname}: no H1 title found")
        expected = f"Chapter {number} · {title}"
        if h1 != expected:
            print(f"warning: {fname}: H1 is {h1!r}, metadata expects {expected!r}",
                  file=sys.stderr)
        if not blocks:
            sys.exit(f"error: {fname}: parsed zero blocks")
        # Anchor ids on every heading; the chapter menu lists the h2 sections.
        toc, seen = [], set()
        for block in blocks:
            if block["type"] != "heading":
                continue
            slug = slugify(block["text"])
            variant = 2
            while slug in seen:
                slug = f"{slug}-{variant}"
                variant += 1
            seen.add(slug)
            block["id"] = slug
            if block["level"] == 2:
                toc.append({"id": slug, "text": plain_text(block["text"]),
                            "level": block["level"]})
        lessons.append({
            "id": idx, "day": 1, "number": number, "title": title,
            "originalTitle": h1, "summary": summary, "takeaway": takeaway,
            "source": f"chapters/{fname}", "blocks": blocks, "toc": toc,
            "words": count_words(blocks),
        })
        kinds = {}
        for b in blocks:
            kinds[b["type"]] = kinds.get(b["type"], 0) + 1
        print(f"{fname}: {len(blocks)} blocks {kinds} ({lessons[-1]['words']} words)")

    # ---- appendices: reference artifacts with letter labels (A–E) ----
    # ids run after the 22 chapters (23, 24, ...); each carries a `label`
    # the web book renders as "APPENDIX A" instead of "CHAPTER n".
    appendix_ids = []
    for pos, (fname, letter, title, summary, takeaway) in enumerate(APPENDICES, start=1):
        path = ROOT / "appendices" / fname
        text = path.read_text(encoding="utf-8")
        h1, blocks = parse_markdown(text)
        if h1 is None:
            sys.exit(f"error: {fname}: no H1 title found")
        expected = f"Appendix {letter} · {title}"
        if h1 != expected:
            print(f"warning: {fname}: H1 is {h1!r}, metadata expects {expected!r}",
                  file=sys.stderr)
        if not blocks:
            sys.exit(f"error: {fname}: parsed zero blocks")
        # Anchor ids on every heading; the menu lists the h2 sections.
        toc, seen = [], set()
        for block in blocks:
            if block["type"] != "heading":
                continue
            slug = slugify(block["text"])
            variant = 2
            while slug in seen:
                slug = f"{slug}-{variant}"
                variant += 1
            seen.add(slug)
            block["id"] = slug
            if block["level"] == 2:
                toc.append({"id": slug, "text": plain_text(block["text"]),
                            "level": block["level"]})
        aid = 22 + pos
        appendix_ids.append(aid)
        lessons.append({
            "id": aid, "day": 1, "number": 0, "label": letter,
            "title": title, "originalTitle": h1, "summary": summary,
            "takeaway": takeaway, "source": f"appendices/{fname}",
            "blocks": blocks, "toc": toc, "words": count_words(blocks),
        })
        kinds = {}
        for b in blocks:
            kinds[b["type"]] = kinds.get(b["type"], 0) + 1
        print(f"{fname}: {len(blocks)} blocks {kinds} ({lessons[-1]['words']} words)")

    if appendix_ids:
        GROUPS.append({
            "name": "Appendices", "label": "APPENDICES", "ids": appendix_ids,
            "appendix": True,
            "description": "The reference artifacts the team carries past "
                           "the last chapter: the paste-ready contest "
                           "template (A), the complexity cheat sheet (B), "
                           "the formula and identity reference (C), the "
                           "glossary (D), and the selected problems with "
                           "full solutions (E).",
        })


    volume = {"day": 1, "title": "Competitive Programming — A Team's Handbook",
              "status": "Complete — 22 chapters + appendices A–E",
              "home": HOME, "groups": GROUPS, "lessons": lessons}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(volume, ensure_ascii=False, separators=(",", ":")),
                   encoding="utf-8")
    print(f"wrote {OUT} ({OUT.stat().st_size / 1024:.0f} KiB)")


if __name__ == "__main__":
    main()
