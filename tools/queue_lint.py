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
first). A red is a line tagged `(red)` or `(red, core)` or one the manager queued for the sweep ("**The sweep: `x` went red**",
"N checks went red at once"); a `[vera]` check, a `(play fix)`, a `(play fault)` and a merged or done item (tools/pool.py
is_settled) are neither red nor new work (step 2d).
The play list is in staging/PLAYTEST.md (Windows 613): when NOW.md's "For walaby to try" names it, its numbers are read
with NOW's for the whole-file rule (one number, one job), and a named file that is missing is a fault.
Self-test:  python3 tools/queue_lint.py --self-test  (ends QUEUE_LINT_SELFTEST: PASS or FAIL)."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pool   # pool.is_settled: a merged or done queue item, which no watcher takes again (item 735)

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
# Step 2d: a red in the core set is tagged "(red, core)" (709, 710); before, only "(red)" was read, so a core red counted as
# new work and every red under it failed. OC_QUEUE_LINT_BREAK=red_core reads "(red)" alone again.
RED_CORE = re.compile(r"\(red, core\)")

def is_red(line):
    return bool(RED_LINE.search(line[:240]) or ("red_core" not in BREAK and RED_CORE.search(line[:240])))

# Step 2d (Gemini, 2026-12-21): a play fault walaby or a tester saw is not a feature and does not wait (CLAUDE.md, the stage
# lock), so "(play fault)" is read as "(play fix)" is: neither red nor new work. OC_QUEUE_LINT_BREAK=play_fault reads it as new work.
def is_play(line):
    head = line[:240]
    return "(play fix)" in head or ("play_fault" not in BREAK and "(play fault)" in head)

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
                if not m or m.group(2) == "vera" or is_play(ln):
                    continue
                if "settled" not in BREAK and pool.is_settled(ln):
                    continue      # step 2d: a merged or done item stays listed until accepted, but is neither red nor new work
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

# Item 734 (the reconciliation of 2026-12-20): one number, one job, across the whole of NOW, not only inside one queue.
# NOW had given 554, 555, 574, 575 and 580 to two or three different jobs in different sections, and the old rule
# (a repeat inside one "Queue for" section) could not see it. A line defines an item when it starts with its number:
# "574. [bea] **title**" or a bold lead, "- **574 · title**" / "**574. title**" (a range such as "574–576" defines its
# first number only). A [vera] check is numbered in its own series and may share a number with a builder's item
# (tools/pool.py, its self-test near line 402). Numbers in prose ("waits on 660") and In hand claims ("- Mac · item 734:")
# define nothing. The same number may stand in two places only when both carry the same title (an item queued and
# listed for walaby to try). OC_QUEUE_LINT_BREAK=wholefile turns this off and brings back the old per-queue rule.
ITEM_LINE = re.compile(r"^(\d+)\. \[(\w+)[^\]]*\]\s*(.*)")
BOLD_LEAD = re.compile(r"^(?:- )?\*\*(\d+)(?!\.\d)(?:[\.,]| ·| and| –|–)\s*(.*)")     # (?!\.\d): "1.0" is a version, not item 1
# 734's mend (Codex 18:14, Gemini 18:17): inside a "Queue for" section every numbered line defines its item, whether its
# [role] comes straight after the number, later on the line (659. **Waits on 660.** [opus medium] ...) or not at all
# (644. (the same: ...) **The controls menu**); under Waiting a plain bullet "- 554. ..." defines one too. Outside those,
# a numbered line needs its [role] (so the 1 to 15 walkthrough under "For walaby to try" defines nothing).
QUEUE_DEF = re.compile(r"^(\d+)(?!\.\d)\.\s+(.*)")
WAIT_BULLET = re.compile(r"^- (\d+)(?!\.\d)\.\s+(.*)")
# A status written in bold before an item's title ("**Merged, ...**", "**Done, ...**") is not its title, so marking an
# item merged or done never breaks the same-title allowance for an item listed twice.
STATUS = re.compile(r"^(merged|done|waits on|free to build|on hold|researched first|built|blocked|paused)\b", re.I)

def _title(rest):
    """A definition's title, for comparing two uses of one number: its first bold run that is not a status, else the start of the text."""
    for t in re.findall(r"\*\*(.+?)\*\*", rest):
        if not STATUS.match(t.strip()):
            return re.sub(r"[^a-z0-9]+", " ", t.lower()).strip()
    t = re.sub(r"\*\*.*?\*\*", " ", rest)[:60] if re.search(r"\*\*", rest) else rest[:60]
    return re.sub(r"[^a-z0-9]+", " ", t.lower()).strip()

def definitions(text):
    """{(series, number): [(section, title)]}: every line that defines an item or a check, by item 734's rules.
    tools/manage.py's used_numbers() reads it too (Windows 613), so a number it hands out is never one this lint would
    then call a second job."""
    seen = {}                    # (series, number) -> [(section, title)]
    sec = "(top)"
    for ln in text.split("\n"):
        if ln.startswith("## "):
            sec = ln[3:].strip()
            continue
        m = ITEM_LINE.match(ln)
        q = QUEUE_DEF.match(ln) if sec.startswith("Queue for") else None
        w = WAIT_BULLET.match(ln) if sec.startswith("Waiting") else None
        if m:
            n, role, rest = m.group(1), m.group(2), m.group(3)
            series = "check" if role == "vera" else "item"
            title = _title(rest)
        elif q:
            n, rest = q.group(1), q.group(2)
            series, title = ("check" if rest.startswith("[vera") else "item"), _title(rest)
        elif w:
            n, rest = w.group(1), w.group(2)
            series, title = "item", _title(rest)
        else:
            b = BOLD_LEAD.match(ln)
            if not b:
                continue
            n, rest = b.group(1), b.group(2)
            series, title = "item", _title("**" + rest if not rest.startswith("**") else rest)
        if n == "0":
            continue
        seen.setdefault((series, n), []).append((sec, title))
    return seen

def whole_file_ids(text):
    """Faults for a number that names more than one job anywhere in NOW (item 734), and in staging/PLAYTEST.md when
    NOW names it (Windows 613: with_playtest() puts its list after NOW's text before this reads it)."""
    seen = definitions(text)
    bad = []
    for (series, n), uses in sorted(seen.items(), key=lambda kv: (kv[0][0], int(kv[0][1]))):
        titles = sorted(set(t for _, t in uses))
        if len(uses) > 1 and len(titles) > 1:
            where = "; ".join("'%s' (%s)" % (t[:50], s[:30]) for s, t in uses)
            bad.append("whole file: %s %s appears twice or more, naming %d different jobs: %s (mend: renumber all but one)" % (   # ("appears twice": tools/manage.py's self-test reads those words)
                "check" if series == "check" else "item", n, len(titles), where))
    return bad

# Windows 613 (step 2c, Gemini's order of 2026-12-21 08:12): the play list moved out of NOW's "For walaby to try" into
# staging/PLAYTEST.md (left out of the player's copy with the rest of staging/), and NOW keeps the heading with a
# one-line pointer naming the file. Its numbers are still item numbers: one number, one job across both files.
# with_playtest() follows the pointer and puts the file's list after NOW's text under its own "## " heading (the file's
# own heading has one #, which sections() and whole_file_ids() never read as a heading), so only the whole-file rule
# reads it: no queue, hold or red rule applies there. OC_QUEUE_LINT_BREAK=playtest leaves the file out again.
PLAYTEST = "staging/PLAYTEST.md"
PLAYTEST_HEAD = "## PLAYTEST.md: For walaby to try"    # 30 characters after "## ": a fault names it whole

def playtest_named(text):
    """True when NOW's own "For walaby to try" section names staging/PLAYTEST.md."""
    m = re.search(r"^## For walaby to try[^\n]*\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    return bool(m) and PLAYTEST in m.group(1)

def with_playtest(text, root="."):
    """NOW's text with staging/PLAYTEST.md's list after it, under PLAYTEST_HEAD, when NOW names that file and it exists
    under root; else the text as it is (a made-up NOW in a self-test names no file)."""
    if "playtest" in BREAK or not playtest_named(text):
        return text
    try:
        pt = open(os.path.join(root, PLAYTEST), encoding="utf-8").read()
    except OSError:
        return text
    pt = re.sub(r"\A# [^\n]*\n", "", pt)          # the file's own one-# title
    return text.rstrip("\n") + "\n\n" + PLAYTEST_HEAD + "\n" + pt

def lint(text, slots=6, expect=()):
    bad, warn = [], []
    secs = sections(text)
    wholefile = "wholefile" not in BREAK
    if wholefile:
        bad += whole_file_ids(text)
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
            if n != "0" and not wholefile:     # the old rule, inside one queue only; whole_file_ids() covers it otherwise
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

# Item 734's cases: each is (what it is, NOW text, the number that must be named, or None when nothing may fail).
WHOLE_FILE_CASES = [
    ("a builder item numbered 574 in two sections for two jobs",
     "## Queue for the PC (Claude), in order\n574. [opus medium] **0.716 multiplayer crash**\n## For walaby to try\n- **574 · Kestrel and sedan races** at the Plat\n", "item 574"),
    ("a [vera] check numbered 8 in two sections for two checks",
     "## Queue for the Mac (Claudia), in order\n8. [vera] **check the bus**\n## Queue for the PC (Claude), in order\n8. [vera] **check the rain**\n", "check 8"),
    ("a duplicate in bold leads under Waiting",
     "## Waiting\n- **575 · Oxgate Motors** — overlay built\n- **575. Oxford detail pass** — after 574\n", "item 575"),
    ("a builder item and a [vera] check sharing number 9 (allowed)",
     "## Queue for the Mac (Claudia), in order\n9. [bea] **job nine**\n9. [vera] **check nine**\n", None),
    ("one job listed twice with the same title (allowed)",
     "## Queue for the PC (Claude), in order\n602. [opus medium] **The Branches**\n## For walaby to try\n- **602 · The Branches.** Windows 571\n", None),
    ("a number in prose and in an In hand claim (not definitions)",
     "## In hand\n- Mac · item 660: the east end · since 2026-12-20 09:00\n## Queue for the PC (Claude), in order\n659. [opus medium] **Waits on 660.** a ring at every ramp top\n660. [opus high] **The east end**\n", None),
    # 734's mend (Codex 18:14, Gemini 18:17): the real queue's other shapes
    ("(a) a queue line whose [role] comes later, 659, against a different job under Waiting",
     "## Queue for the PC (Claude), in order\n659. **Waits on 660.** [opus medium] **A roundabout at every ramp top**\n## Waiting\n- **659 · Another job**\n", "item 659"),
    ("(a) a queue line with no [role] at all, 644, against a different job under Waiting",
     "## Queue for the PC (Claude), in order\n644. (the same: \"out of date\") **The controls menu** — PC\n## Waiting\n- **644 · Different job**\n", "item 644"),
    ("(b) a plain bullet under Waiting, - 554., against a different job",
     "## For walaby to try\n- **554. The navy suit, Windows 407**\n## Waiting\n- 554. Check the 22 new outfits by Gully's\n", "item 554"),
    ("(c) a status before the title: the same job listed twice, one marked merged (allowed)",
     "## Queue for the PC (Claude), in order\n734. [sonnet medium] (repair, 1 of 5) **Merged, awaiting verification: 0dd87f9e9.** **One number, one job**\n## For walaby to try\n- **734 · One number, one job**\n", None),
    ("(d) the numbered walkthrough under For walaby to try (defines nothing)",
     "## For walaby to try\n1. **Ride the metro out to the quarry**\n2. **The Old Hole**\n## Queue for the Mac (Claudia), in order\n1. [bea] **plain job**\n2. [bea] **another job**\n", None),
    ("(e) a version written 1.0 in a bold lead (not item 1)",
     "## Queue for the Mac (Claudia), in order\n1. [bea] **plain job**\n## Waiting\n- **1.0 release notes**, held\n", None),
]

def whole_file_cases():
    """Item 734: whole-file numbering. Each case must name its number, or name nothing when it is allowed."""
    out = []
    for what, text, want in WHOLE_FILE_CASES:
        got = [b for b in lint(text)[0] if "whole file" in b or "appears twice" in b]
        if want and not any((want + " ") in b for b in got):
            out.append("item 734: %s must fail naming %s, got %s" % (what, want, got))
        if not want and got:
            out.append("item 734: %s must not fail, got %s" % (what, got))
    return out

def playtest_cases():
    """Windows 613: one number for two jobs across NOW.md and staging/PLAYTEST.md must fail, naming the file's section;
    the same job in both, or a NOW that names no file, must not. OC_QUEUE_LINT_BREAK=playtest (NOW read alone) fails here."""
    import shutil, tempfile
    out = []
    d = tempfile.mkdtemp()
    try:
        os.makedirs(os.path.join(d, "staging"))
        with open(os.path.join(d, PLAYTEST), "w", encoding="utf-8") as f:
            f.write("# For walaby to try\n\nThe play list.\n\n- **555 · The navy suit**, Windows 407\n- **556 · Gully's at night**\n")
        now = ("## For walaby to try\n\n*The play list is in `staging/PLAYTEST.md`.*\n\n"
               "## Queue for the PC (Claude), in order\n555. [opus medium] **The kerb heights**\n## Waiting\n")
        got = [b for b in lint(with_playtest(now, d))[0] if "whole file" in b]
        if len(got) != 1 or "item 555 " not in got[0] or PLAYTEST_HEAD[3:] not in got[0]:
            out.append("Windows 613: item 555 in NOW.md and in staging/PLAYTEST.md for two jobs must fail, alone, naming the file: %s" % got)
        same = [b for b in lint(with_playtest(now.replace("The kerb heights", "The navy suit"), d))[0] if "whole file" in b]
        if same:
            out.append("Windows 613: one job in both files must not fail: %s" % same)
        bare = now.replace("*The play list is in `staging/PLAYTEST.md`.*\n\n", "")
        if with_playtest(bare, d) != bare:
            out.append("Windows 613: a NOW that names no file must be read alone")
    finally:
        shutil.rmtree(d, ignore_errors=True)
    return out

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
           "11. [bea] (red) **a red first**\n12. [bea] **then work**\n## Waiting\n")   # (11 and 12: item 734 forbids reusing 1 and 2 for other jobs)
    rb = [b for b in lint(red)[0] if "red" in b]
    if len(rb) != 1 or "red item 2 sits below new work (item 1)" not in rb[0]:
        fails.append("a red under new work the same slot takes must fail, alone: %s" % rb)
    wb = [b for b in lint(red.replace("## Waiting\n", "## Waiting\n- (red) **old red**, parked\n"))[0] if "Waiting" in b]
    if len(wb) != 1:
        fails.append("a red in Waiting must fail: %s" % wb)
    # step 2d: a merged or done item is neither red nor new work (pool.is_settled), a "(play fault)" reads as a "(play fix)",
    # and a "(red, core)" is a red. Only 27, a red under new work, may fail; each OC_QUEUE_LINT_BREAK rule adds faults.
    two_d = ("## Queue for the Mac (Claudia), in order\n"
             "21. [bea] **Done, Windows 1 (2026-01-01 10:00).** **a finished job**\n"
             "22. [bea] (play fault) **the camera starts in a wall**\n"
             "23. [bea] (red, core) **a core red**\n24. [bea] (red) **a red**\n"
             "26. [bea] **Merged, awaiting verification: 0123456789.** (red) **a red already mended**\n"
             "25. [bea] **new work**\n27. [bea] (red) **a red under new work**\n## Waiting\n")
    tb = [b for b in lint(two_d)[0] if "red" in b]
    if len(tb) != 1 or "red item 27 sits below new work (item 25)" not in tb[0]:
        fails.append("step 2d: settled items, a play fault and a core red must not fail; only red 27 under new work 25: %s" % tb)
    fails += whole_file_cases()
    fails += playtest_cases()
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
    path = args[0] if args else "NOW.md"
    text = open(path, encoding="utf-8").read()   # (item 734: the bold leads' "·" must read the same on Windows as on a Mac)
    expect = [a.split("=")[1] for a in sys.argv[1:] if a.startswith("--expect=")]
    root = os.path.dirname(os.path.abspath(path))       # Windows 613: staging/PLAYTEST.md beside the NOW.md given
    joined = with_playtest(text, root)
    bad, warn = lint(joined, slots, expect)
    if "playtest" not in BREAK and playtest_named(text) and joined == text:
        bad.append("NOW.md names %s under \"For walaby to try\", but there is no such file beside it (mend: restore it, or put the list back in NOW.md)" % PLAYTEST)
    elif joined != text:
        print("READ: %s and %s (the play list's numbers, whole-file rule only)" % (os.path.basename(path), PLAYTEST))
    for w in warn:
        print("WARN:", w)
    for b in bad:
        print("FAULT:", b)
    print("QUEUE_LINT: " + ("FAIL (%d)" % len(bad) if bad else "PASS"))
    sys.exit(1 if bad else 0)
