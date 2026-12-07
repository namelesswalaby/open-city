#!/usr/bin/env python3
"""Checks NOW.md's queues against the rules the watchers read (tools/watch.sh, the TOP line):
slot 1 takes an untagged item, slot 2 only `(alongside)`, slot N>=3 only `(slot N)`.
Run it before pushing any queue edit:  python3 tools/queue_lint.py [NOW.md] [--slots=6] [--expect=N ...]
Ends with QUEUE_LINT: PASS or FAIL, and says each fault (the item, what is wrong, the mend).
Faults: an item no slot can take ((slot 1), (slot 2), a slot above the number running, two tags);
an item named with --expect=N that is not at the start of a line in a queue (it was written into a report line: 2026-12-06, item 56);
two items with the same number in one queue; free slots with nothing they may take (a warning)."""
import re, sys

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
    return bad, warn

if __name__ == "__main__":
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
