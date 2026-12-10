#!/usr/bin/env python3
"""Checks NOW.md's queues against the rules the watchers read (tools/watch.sh, the TOP line):
slot 1 takes an untagged item, slot 2 only `(alongside)`, slot N>=3 only `(slot N)`.
Run it before pushing any queue edit:  python3 tools/queue_lint.py [NOW.md] [--slots=6] [--expect=N ...]
Ends with QUEUE_LINT: PASS or FAIL, and says each fault (the item, what is wrong, the mend).
Faults: an item no slot can take ((slot 1), (slot 2), a slot above the number running, two tags);
an item named with --expect=N that is not at the start of a line in a queue (it was written into a report line: 2026-12-06, item 56);
two items with the same number in one queue; free slots with nothing they may take (a warning);
a queue or pool line tagged [bea high] or [ada high] (or xhigh, max) whose text gives no reason for the cost
(a warning, item 197: high-effort builders cost about twice medium; high is for a bug wrong only sometimes, or design);
an In hand line that is a pause or a hold (not a claim on an item) with no `until:` (item 394, plan step 4: every exception has an end);
a red's item below a new-work item that the same slot would take, or a red's item under "Waiting" (item 401, plan step 6: reds
first). A red is a line tagged `(red)` or one the manager queued for the sweep ("**The sweep: `x` went red**", "N checks went
red at once"); a `[vera]` check and a `(play fix)` are neither red nor new work.
Self-test:  python3 tools/queue_lint.py --self-test  (ends QUEUE_LINT_SELFTEST: PASS or FAIL)."""
import os, re, sys

# OC_QUEUE_LINT_BREAK=<rule> turns one rule off, so the self-test can show it fails (as OC_MANAGE_BREAK does)
BREAK = set(filter(None, os.environ.get("OC_QUEUE_LINT_BREAK", "").split(",")))
HOLD_LINE = re.compile(r"(?i)\b(paus\w*|hold|held)\b")   # the same words as tools/manage.py's exceptions_open

def sections(text):
    out, cur = {}, None
    for line in text.split("\n"):
        if line.startswith("## "):
            cur = line[3:].strip()
            out[cur] = []
        elif cur is not None:
            out[cur].append(line)
    return out

def takers(line):
    """The Mac slots whose watcher would take this queue line, read as tools/watch.sh's TOP line reads it
    (anywhere in the line): slot 1 a line with neither (alongside) nor any (slot N); slot 2 (alongside); N (slot N)."""
    out = set()
    if "(alongside)" in line:
        out.add(2)
    out |= {int(k) for k in re.findall(r"\(slot (\d+)\)", line) if int(k) >= 3}
    if "(alongside)" not in line and not re.search(r"\(slot \d+\)", line):
        out.add(1)
    return out

HIGH_TAG = re.compile(r"(P?\d+)\. \[(bea|ada) (high|xhigh|max)\]")
# Words that say why an item needs the costly effort: a fault seen only sometimes, or a design.
HIGH_REASON = re.compile(r"sometimes|intermittent|now and then|occasional|\bflak|\brace\b|\braces\b|race condition"
                         r"|\bhang|\bstall|wrong only|only some|design|architect", re.I)

def high_effort(secs):
    """Queue and pool lines tagged high (or above) whose text does not say why. Returns (section, item, role, effort)."""
    out = []
    for name, lines in secs.items():
        if not (name.startswith("Queue for") or name == "Pool"):
            continue
        for ln in lines:
            m = HIGH_TAG.match(ln)
            if m and not HIGH_REASON.search(ln[m.end():]):
                out.append((name, m.group(1), m.group(2), m.group(3)))
    return out

def holds_without_end(secs):
    """In hand lines that pause or hold something (not a claim on an item) and say no `until:`."""
    if "hold_until" in BREAK:
        return []
    return [ln for ln in secs.get("In hand", []) if ln.startswith("- ") and HOLD_LINE.search(ln)
            and not re.search(r"\bitem \d+", ln) and "until:" not in ln]

RED_LINE = re.compile(r"\(red\)|\*\*The sweep: (`[^`]+`|\d+ checks) went red")

def is_red(line):
    return bool(RED_LINE.search(line[:240]))

def reds_first(secs):
    """Faults: a red queue item below a new-work item a slot of the same machine would take first, and a red in Waiting."""
    if "reds_first" in BREAK:
        return []
    out = []
    for name, lines in secs.items():
        if name.startswith("Queue for"):
            work = []       # (item, the slots that take it) of the new-work lines met so far
            for ln in lines:
                m = re.match(r"(\d+)\. \[(\w+)", ln)
                if not m or m.group(2) == "vera" or "(play fix)" in ln[:240]:
                    continue
                who = takers(ln) if "Mac" in name else {1}
                if is_red(ln):
                    above = [n for n, w in work if w & who]
                    if above:
                        out.append("%s: red item %s sits below new work (item %s) (mend: move it above, plan step 6: reds first)"
                                   % (name, m.group(1), above[0]))
                else:
                    work.append((m.group(1), who))
        elif name.startswith("Waiting"):
            for ln in lines:
                if re.match(r"(\d+\.|-) ", ln) and is_red(ln):
                    out.append("Waiting: a red may not wait: %s (mend: queue it, retire it with a DEVLOG line, or mark it `flaky` in tools/sweep.json)" % ln[:90])
    return out

def lint(text, slots=6, expect=()):
    bad, warn = [], []
    secs = sections(text)
    for name, lines in secs.items():
        if not name.startswith("Queue for"):
            continue
        seen = {}
        takers = set()
        for ln in lines:
            m = re.match(r"(\d+)\. \[(\w+)[^\]]*\]\s*(.*)", ln)
            if not m:
                continue
            n, role, rest = m.group(1), m.group(2), ln
            if n != "0":
                key = (role == "vera", n)   # the manager numbers its checks on its own count: a check and a job may share a number
                if key in seen:
                    bad.append("%s: item %s appears twice (mend: renumber one)" % (name, n))
                seen[key] = 1
            head = rest[:160]
            tags = re.findall(r"\((alongside|slot \d+)\)", head)
            if len(tags) > 1:
                bad.append("%s: item %s has two tags %s (mend: keep one)" % (name, n, tags))
            if "Mac" not in name:
                continue
            if role == "vera":
                takers.add(1)
                continue
            if not tags:
                takers.add(1)
            elif tags[0] == "alongside":
                takers.add(2)
            else:
                k = int(tags[0].split()[1])
                if k < 3:
                    bad.append("%s: item %s is tagged (%s), which no slot reads: slot 1 takes untagged, slot 2 takes only (alongside) (mend: remove it, or write (alongside))" % (name, n, tags[0]))
                elif k > slots:
                    bad.append("%s: item %s is tagged (%s) but only %d slots run" % (name, n, tags[0], slots))
                else:
                    takers.add(k)
        if "Mac" in name:
            free = [s for s in range(1, slots + 1) if s not in takers]
            if free:
                warn.append("%s: nothing a builder may take for slot(s) %s" % (name, ", ".join(map(str, free))))
    for n in expect:
        found = any(re.match(r"%s\. \[" % re.escape(n), ln) for name, lines in secs.items() if name.startswith("Queue for") for ln in lines)
        if not found:
            bad.append("item %s is not at the start of a line in any queue (written into a report or a note?) (mend: move it into its queue)" % n)
    for ln in holds_without_end(secs):
        bad.append("In hand: a pause or hold with no end: %s (mend: add `until:` and what ends it, a time or an event)" % ln[2:90])
    bad += reds_first(secs)
    high = high_effort(secs)
    for name, n, role, eff in high:
        warn.append("%s: item %s is tagged [%s %s] but does not say why (high is for a bug wrong only sometimes, a race or hang, or a design; mend: say why, or drop to [%s])" % (name, n, role, eff, role))
    warn.append("high effort with no reason given: %d line(s)" % len(high))
    return bad, warn

SELF_TEST = """## In hand
- Mac 2 · item 50: a claim on held items · since 2026-12-09 10:00
- PC · paused: walaby is playing · since 2026-12-09 18:49 · until: walaby says the PC is free
## Queue for the Mac (Claudia), in order
1. [bea] **plain job**
2. [bea high] (alongside) **the car's colour in the shop** (no reason given)
3. [bea high] (slot 3) **the guest hangs after respawn, only sometimes**
4. [ada high] (slot 4) **design of the save format**
5. [bea] (slot 5) **cheap**
6. [bea] (slot 6) **cheap**
## Pool
P1. [bea xhigh] **a bigger sign**
P2. [bea high] **the intermittent stall at the bridge**
P3. [bea] **plain**
"""

def self_test():
    fails = []
    bad, warn = lint(SELF_TEST)
    high = [w for w in warn if "does not say why" in w]
    got = sorted(w.split("item ")[1].split(" ")[0] for w in high)
    if got != ["2", "P1"]:
        fails.append("expected warnings for items 2 and P1, got %s" % got)
    if "high effort with no reason given: 2 line(s)" not in warn:
        fails.append("the count line is missing or wrong: %s" % [w for w in warn if "line(s)" in w])
    if bad:
        fails.append("a high tag, a claim on an item, or a pause with an end must not fail: %s" % bad)
    nohold = SELF_TEST.replace("## In hand\n", "## In hand\n- Mac 3 · held: the sweep is busy (Claudia) · since 2026-12-09 20:00\n")
    bad2 = lint(nohold)[0]
    if len(bad2) != 1 or "pause or hold with no end" not in bad2[0] or "the sweep is busy" not in bad2[0]:
        fails.append("an In hand hold with no until: must fail, alone: %s" % bad2)
    # item 401: reds first. A red under a new item the same slot takes fails; under another slot's item, or above, it does not.
    red = ("## Queue for the Mac (Claudia), in order\n1. [bea] **new work**\n2. [bea] **The sweep: `kerbs` went red** at x\n"
           "3. [bea] (alongside) (red) **swim**\n4. [vera] check\n## Queue for the PC (Claude), in order\n"
           "1. [bea] (red) **a red first**\n2. [bea] **then work**\n## Waiting\n")
    rb = [b for b in lint(red)[0] if "red" in b]
    if len(rb) != 1 or "red item 2 sits below new work (item 1)" not in rb[0]:
        fails.append("a red under new work the same slot takes must fail, alone: %s" % rb)
    wb = [b for b in lint(red.replace("## Waiting\n", "## Waiting\n- (red) **old red**, parked\n"))[0] if "Waiting" in b]
    if len(wb) != 1:
        fails.append("a red in Waiting must fail: %s" % wb)
    for f in fails:
        print("FAIL:", f)
    print("QUEUE_LINT_SELFTEST: " + ("FAIL (%d)" % len(fails) if fails else "PASS"))
    return 1 if fails else 0

if __name__ == "__main__":
    if "--self-test" in sys.argv:
        sys.exit(self_test())
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    slots = 6
    for a in sys.argv[1:]:
        if a.startswith("--slots="):
            slots = int(a.split("=")[1])
    text = open(args[0] if args else "NOW.md").read()
    expect = [a.split("=")[1] for a in sys.argv[1:] if a.startswith("--expect=")]
    bad, warn = lint(text, slots, expect)
    for w in warn:
        print("WARN:", w)
    for b in bad:
        print("FAULT:", b)
    print("QUEUE_LINT: " + ("FAIL (%d)" % len(bad) if bad else "PASS"))
    sys.exit(1 if bad else 0)
