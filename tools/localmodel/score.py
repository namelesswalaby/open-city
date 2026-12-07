#!/usr/bin/env python3
"""Scoring for the local-model trial (item 203): no model in here, only the rules a helper's
answer is held to, so they can be checked on their own.

The log digest: what a builder must not miss in a test log is
  - the result lines (`NAME: PASS` / `NAME: FAIL...`, and each sub-check marked FAILED or FAIL),
  - every kind of ERROR (691 ERROR lines are a few dozen kinds; a kind is the line with its
    numbers, hashes and quoted names taken out),
  - the first failure, with the lines round it.
`truth(log)` finds them by rule; `score(log, digest)` says how many of them a digest kept, and
how many of its lines are not in the log at all (made up). `script_digest(log)` is the same job
done by a dozen lines of Python, the free baseline a model has to beat.

The typed change: `parse_blocks(text)` reads SEARCH/REPLACE blocks from a model's answer, and
`apply_blocks(src, blocks)` applies them, refusing one whose SEARCH is not found once.

  python3 tools/localmodel/score.py selftest     -> LOCALMODEL: PASS / FAIL
  python3 tools/localmodel/score.py digest LOG   -> the script's digest of a log, and its score
"""
from __future__ import annotations

import os
import re
import sys

RESULT = re.compile(r"^[A-Z][A-Z_]*: (PASS|FAIL)\b")
SUBFAIL = re.compile(r"\bFAILED\b|: FAIL\b|\bFAIL:")
ERROR = re.compile(r"^(SCRIPT )?ERROR\b|Parse Error")


def kind(line: str) -> str:
    """An ERROR line without what changes between two of the same kind."""
    s = line.strip()
    s = re.sub(r"'[^']*'|\"[^\"]*\"", "Q", s)
    s = re.sub(r"res://\S+", "P", s)
    s = re.sub(r"[0-9a-f]{16,}", "H", s)
    s = re.sub(r"\d+(\.\d+)?", "N", s)
    return s


def truth(log: str) -> dict:
    lines = log.splitlines()
    results = [l.strip() for l in lines if RESULT.match(l)]
    fails = [l.strip() for l in lines if SUBFAIL.search(l) and not ERROR.search(l)]
    kinds = {}
    for l in lines:
        if ERROR.search(l):
            kinds.setdefault(kind(l), l.strip())
    first = fails[0] if fails else ""
    return {"results": results, "fails": fails, "error_kinds": kinds, "first_fail": first}


def _norm(l: str) -> str:
    l = l.strip()
    l = re.sub(r"^([-*>•]|\d+[.)]|L?\d+:)\s*", "", l)     # a list mark or a line number in front
    return l.strip().strip("`").strip()


def score(log: str, digest: str) -> dict:
    t = truth(log)
    loglines = set(x.strip() for x in log.splitlines())
    logtext = log
    out = [_norm(l) for l in digest.splitlines()]
    out = [l for l in out if len(l) >= 12 and not l.startswith("#")]     # "# heading" lines are the digest's own
    outset = set(out)
    outkinds = set(kind(l) for l in out)

    def kept(line):        # whole, or the first 80 characters of a long one
        return line in outset or any(line[:80] in o for o in out)

    r = sum(1 for x in t["results"] if kept(x))
    f = sum(1 for x in t["fails"] if kept(x))
    e = sum(1 for k in t["error_kinds"] if k in outkinds)
    first = bool(t["first_fail"]) and kept(t["first_fail"])
    made_up = [l for l in out if l not in loglines and l[:60] not in logtext]
    return {
        "results": (r, len(t["results"])),
        "fails": (f, len(t["fails"])),
        "error_kinds": (e, len(t["error_kinds"])),
        "first_fail": first if t["first_fail"] else None,
        "made_up": len(made_up), "made_up_lines": made_up[:5],
        "digest_lines": len(out),
    }


def script_digest(log: str, context: int = 3) -> str:
    """The free baseline: result lines, failures, one line per kind of ERROR, the first failure's context."""
    lines = log.splitlines()
    t = truth(log)
    keep = []
    if t["first_fail"]:
        i = next(n for n, l in enumerate(lines) if l.strip() == t["first_fail"])
        keep.append("# First failure, with its context:")
        keep += [lines[j] for j in range(max(0, i - context), min(len(lines), i + context + 1))]
    keep.append("# Results and failures:")
    for l in t["results"] + t["fails"]:
        if l not in keep:
            keep.append(l)
    keep.append("# Each kind of ERROR (first of each; %d ERROR lines in all):" % sum(1 for l in lines if ERROR.search(l)))
    keep += list(t["error_kinds"].values())
    return "\n".join(keep)


def tokens(text: str) -> int:
    """About how many tokens a reader pays: four characters a token (Claude's own count differs a little)."""
    return (len(text) + 3) // 4


BLOCK = re.compile(r"<<<<<<< SEARCH\n(.*?)\n?=======\n(.*?)\n?>>>>>>> REPLACE", re.S)


def parse_blocks(text: str) -> list:
    return [(a, b) for a, b in BLOCK.findall(text)]


def apply_blocks(src: str, blocks: list):
    """(new source, None) or (None, why not)."""
    if not blocks:
        return None, "no SEARCH/REPLACE block in the answer"
    for a, b in blocks:
        n = src.count(a)
        if n != 1 and os.environ.get("OC_LOCALMODEL_BREAK") != "apply":
            return None, "SEARCH found %d times, not once: %r" % (n, a[:60])
        src = src.replace(a, b, 1)
    return src, None


def selftest() -> int:
    bad = []

    def ok(name, cond):
        print(("ok    " if cond else "FAIL  ") + name)
        if not cond:
            bad.append(name)

    log = "\n".join([
        "Godot Engine v4.7.2",
        "ERROR: Cannot open file 'res://a/b.scn'.",
        "   at: load (core/x.cpp:12)",
        "ERROR: Cannot open file 'res://c/d.scn'.",
        "ERROR: Failed loading resource: res://a/b.scn.",
        "WARNING: something",
        "THING the table: ok. 12 rows",
        "THING the ground: FAILED. 3 rays found nothing",
        "THING the end: ok.",
        "THING: FAIL: the ground",
    ])
    t = truth(log)
    ok("truth: one result line", t["results"] == ["THING: FAIL: the ground"])
    ok("truth: two ERROR kinds (two files of one kind are one)", len(t["error_kinds"]) == 2)
    ok("truth: the first failure is the FAILED sub-check", t["first_fail"].startswith("THING the ground: FAILED"))
    s = score(log, script_digest(log))
    ok("the script's digest keeps everything", s["results"] == (1, 1) and s["error_kinds"] == (2, 2) and s["first_fail"] and s["made_up"] == 0)
    s = score(log, "- THING: FAIL: the ground\n- ERROR: the disk caught fire at line 9")
    ok("a digest that drops the ERRORs and makes one up is caught", s["error_kinds"] == (0, 2) and s["made_up"] == 1 and s["first_fail"] is False)
    ok("a list mark in front of a kept line still counts", score(log, "1. THING: FAIL: the ground")["results"] == (1, 1))

    src = "a = 1\nb = 2\nc = 3\n"
    new, why = apply_blocks(src, parse_blocks("x\n<<<<<<< SEARCH\nb = 2\n=======\nb = 20\n>>>>>>> REPLACE\n"))
    ok("a block applies", new == "a = 1\nb = 20\nc = 3\n" and why is None)
    new, why = apply_blocks("x = 1\nx = 1\n", [("x = 1", "x = 2")])
    ok("a SEARCH found twice is refused", new is None and "2 times" in why)
    new, why = apply_blocks(src, [("q = 9", "q = 0")])
    ok("a SEARCH not found is refused", new is None and "0 times" in why)
    ok("an answer with no block is refused", apply_blocks(src, parse_blocks("just change b"))[0] is None)

    print("LOCALMODEL: %s" % ("PASS" if not bad else "FAIL (%s)" % "; ".join(bad)))
    return 0 if not bad else 1


if __name__ == "__main__":
    if sys.argv[1:2] == ["selftest"]:
        sys.exit(selftest())
    if sys.argv[1:2] == ["digest"] and len(sys.argv) > 2:
        log = open(sys.argv[2], encoding="utf-8", errors="replace").read()
        d = script_digest(log)
        print(d)
        print("\n# score:", score(log, d), "| log ~%d tokens, digest ~%d" % (tokens(log), tokens(d)))
        sys.exit(0)
    print(__doc__)
    sys.exit(2)
