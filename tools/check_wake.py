#!/usr/bin/env python3
"""Wake from the Rounds (item 389, docs/org/plan.md section 5, row 3).

tools/claudia_wake.sh reads only the Rounds block at the top of STATUS.md (tools/manage.py writes it,
Iteration 538) and asks this file whether Claudia is woken:

  python3 tools/check_wake.py arm <status>            the baseline: one key a line, then STALE if stale
  python3 tools/check_wake.py decide <base> <status>  prints "WAKE: ..." (exit 0) or nothing (exit 1)
  python3 tools/check_wake.py [--break]               the self-test: CHECK_WAKE: PASS or FAIL

A line wakes when it needs judgment (its owner is "Claudia's") and its key was not in the baseline. The key
is the line with its numbers taken out of the bold part ("idle 37 min" and "idle 41 min" are one line, the
count of waits is not a new line), so the same line again does not wake. The Rounds' own time older than
STALE_MIN minutes wakes once (the manager is dead or cannot push), unless it was already stale when armed.
OC_WAKE_BREAK=1 (or --break on the self-test) turns waking off, to show the self-test can fail.
"""
import datetime as dt
import os
import re
import sys

STALE_MIN = 30          # the plan's number; tools/manage.py pushes the Rounds' time at least this often
HEAD = re.compile(r"^ROUNDS: (.*?) at (\d{4}-\d\d-\d\d \d\d:\d\d)\s*$")
FMT = "%Y-%m-%d %H:%M"


def block(text):
    """The Rounds' header and its '- ' lines, from STATUS.md's text. (None, []) when there is no block."""
    head, rows, on = None, [], False
    for l in text.splitlines():
        m = HEAD.match(l)
        if m:
            head, on = m, True
            continue
        if on:
            if l.startswith("- "):
                rows.append(l.rstrip())
            elif l.strip():
                break
    return head, rows


def judged(row):
    """True for a line that needs Claudia's judgment: its owner field is hers."""
    parts = [p.strip() for p in row.split(" · ")]
    return len(parts) >= 3 and "Claudia's" in parts[2:3] and not row.startswith("- and ")


def key(row):
    """The line without what changes while it is the same line: the numbers in its bold part."""
    m = re.match(r"^- \*\*(.*?)\*\*(.*)$", row)
    if not m:
        return row
    rest = re.sub(r" \(\d+ (h|min)\)", "", m.group(2))
    return "- **" + re.sub(r"\d+", "N", m.group(1)) + "**" + rest


def stale(head, now):
    if head is None:
        return True
    try:
        t = dt.datetime.strptime(head.group(2), FMT)
    except ValueError:
        return True
    return (now - t).total_seconds() > STALE_MIN * 60


def arm(text, now):
    head, rows = block(text)
    out = [key(r) for r in rows if judged(r)]
    if stale(head, now):
        out.append("STALE")
    return out


def decide(base, text, now):
    """The wake line, or None. base: what arm() gave."""
    if os.environ.get("OC_WAKE_BREAK"):
        return None
    head, rows = block(text)
    seen = set(base)
    for r in rows:
        if judged(r) and key(r) not in seen:
            return "WAKE: a new Rounds line: %s" % r[2:200]
    if stale(head, now) and "STALE" not in seen:
        return "WAKE: the Rounds are %s old (the manager dead or not pushing?): %s" % (
            "missing" if head is None else "over %d min" % STALE_MIN, head.group(0) if head else "no block")
    return None


def selftest():
    now = dt.datetime(2026, 12, 9, 19, 0)
    t = lambda m: (now - dt.timedelta(minutes=m)).strftime(FMT)
    idle = "- **Mac idle %d min with an item it may take** (Plan step 3) · since 18:13 · Claudia's · fallback: said to walaby · at 20:13"
    waits = "- **%d waits on Claudia over 2 h** (the oldest: item 200) · since 2026-12-07 16:52 · Claudia's · fallback: her wake script · at its next look"
    mine = "- **3 checks queued** (bus) · since Windows 210 · the manager's · fallback: none · at its next write"
    status = lambda age, rows: "Written by tools/manage.py.\n\n# The Rounds\n\nROUNDS: %s at %s\n%s\n\n**On your phone:** x\n\n- not a Rounds line · since 1 · Claudia's\n" % (
        "%d" % len(rows) if rows else "all clear", t(age), "\n".join(rows))
    fails = []

    def ok(name, cond):
        print("  %s: %s" % ("ok" if cond else "FAIL", name))
        cond or fails.append(name)

    calm = status(5, [waits % 15])
    base = arm(calm, now)
    ok("the same Rounds again does not wake", decide(base, calm, now) is None)
    ok("the same line with new numbers does not wake", decide(base, status(2, [waits % 16]), now) is None)
    w = decide(base, status(2, [waits % 15, idle % 37]), now)
    ok("a new line that needs judgment wakes", bool(w) and "Mac idle 37 min" in (w or ""))
    base2 = arm(status(2, [waits % 15, idle % 37]), now)
    ok("that line again, older, does not wake", decide(base2, status(1, [waits % 15, idle % 41]), now) is None)
    ok("a new line that is not Claudia's does not wake", decide(base, status(2, [waits % 15, mine]), now) is None)
    ok("lines below the Rounds are not read", decide(base, calm + "\n- **New idle 3 min** · since 1 · Claudia's · x\n", now) is None)
    clear = status(10, [])
    ok("all clear, fresh, does not wake", decide(arm(clear, now), clear, now) is None)
    ok("all clear older than %d min wakes" % STALE_MIN, (decide(arm(clear, now), status(31, []), now) or "").startswith("WAKE: the Rounds are over"))
    ok("already stale when armed does not wake again", decide(arm(status(31, []), now), status(40, []), now) is None)
    ok("no Rounds block at all wakes", bool(decide(base, "# Status\n", now)))
    print("CHECK_WAKE: %s" % ("FAIL (%s)" % "; ".join(fails) if fails else "PASS"))
    return 1 if fails else 0


def main(a):
    now = dt.datetime.now()
    if a[:1] == ["arm"]:
        print("\n".join(arm(open(a[1], encoding="utf-8").read(), now)))
        return 0
    if a[:1] == ["decide"]:
        base = open(a[1], encoding="utf-8").read().splitlines()
        w = decide(base, open(a[2], encoding="utf-8").read(), now)
        if w:
            print(w)
        return 0 if w else 1
    if "--break" in a:
        os.environ["OC_WAKE_BREAK"] = "1"
    return selftest()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
