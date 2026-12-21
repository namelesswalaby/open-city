#!/usr/bin/env python3
"""The pool: work any idle slot may take, so that no slot waits for Claudia (item 91; walaby,
2026-12-06 21:10: "keeping the slots busy ... I fear im going to wake up in the morning and you
stopped working after hour one").

NOW.md has a section `## Pool`: lines `P1. [bea] ...`, `P2. ...`, in order. A slot whose own queue
has nothing it may take (tools/watch.sh's rule: slot 1 the untagged, slot 2 `(alongside)`, slot N
`(slot N)`) takes the top pool line its machine may take. A line marked `(pc)` is the PC's only,
`(any)` either machine's; any other line (Claudia writes the pool on the Mac) is the Mac's.

The watcher claims a pool line itself, before its session starts, in one commit pushed to origin:
the line leaves the pool and becomes the slot's claim under "In hand"
(`- Mac 3 · pool P2: <the item> · since <time>`). A push is all or nothing on origin, so when two
slots race for the same line one push is refused; the loser starts again from origin/main and takes
the next line. Two slots never hold the same line. The session takes its own In hand line out in the
commit that finishes the job (as with a queue item), so the line is gone from the pool for good. A
session that fails leaves its claim; the watcher then gives the line back to the top of the pool,
marked "(failed once ...)", and drops the claim; a line that fails a second time is not put back
(the watcher's report says so under "Back to Claudia").

  pool.py look --machine mac --slot N [NOW.md]   one line `kind|text`, as both watchers read it
                                                 (NOW.md from stdin when no file, or `-`):
        busy|<claim>   the slot has a claim in hand;   work|<queue line>   its own top item;
        pool|<line>    the top pool line it may take;  empty|nothing queued
  pool.py claim --machine mac --slot N --time "YYYY-MM-DD HH:MM" [--dir CHECKOUT]
        in CHECKOUT (a clean checkout of its own; default .): fetch, reset to origin/main, look,
        move the pool line to In hand, commit, push; on a refused push start again (5 tries).
        Prints `POOL: took <line>` and `POOL: claim <claim line>` (exit 0); `POOL: none <kind|text>`
        when the slot has something else now (exit 3); `POOL: FAIL ...` (exit 1).
  pool.py release --machine mac --slot N --line "<pool line>" --time "..." [--dir CHECKOUT]
        a failed session's claim out of In hand, and the line back at the top of the pool once
        (--why "<reason>", item 773: a claim given back before its session started, the line put back unmarked;
        qunclaim takes --why too, for its commit message)
  pool.py qmark_merged --machine pc --slot N --line - --sha <own commit> [--dir CHECKOUT]   (item 735)
        the slot's claim out of In hand, and the numbered queue item marked in place, after its tags,
        "**Merged, awaiting verification: <sha>; primary reader Codex, acceptance Gemini.**" (a pool line: qfinish);
        only in this machine's own queue; exit 3, nothing changed, when no one line there can be identified
  pool.py count [NOW.md]   the pool's lines: `all mac pc`
  pool.py held --machine pc --slot N [NOW.md]   (item 773) the In hand line of a HOLD that covers this slot, exit 0;
        nothing and exit 3 when none. tools/watch.sh asks it on a fresh origin/main just before a session starts.

  HOLD lines under "## In hand" (item 773):
        - Mac (all slots) · HOLD until: <event or time> · <why> · since <time>   every Mac slot (1, 2, 3, ...)
        - PC (all slots) · HOLD until: ...                                       every PC slot
        - All machines · HOLD until: ...                                         every slot of both machines
        A slot under one of these is busy: look() says `busy|<the hold line>`, so qtake/qclaim and claim take
        nothing, from its own queue or from the pool, whatever the line's (any), (pc), (alongside) or (slot N) tag.
        A slot's own claim in hand is still said first (so a dead claim can be released while the hold stands).
        The per-slot form keeps its old meaning: `- Mac · HOLD ...` holds the Mac's slot 1 only, `- Mac 2 · HOLD ...`
        slot 2 only. "HOLD" may be written in any case; "until:" keeps tools/queue_lint.py's hold rule satisfied.

  pool.py selftest [--break <rule>] [--watch <watch.sh>]   ends POOL: PASS or POOL: FAIL; --break (or
                           OC_POOL_BREAK=<rule>) turns a rule off (own-first, machine, push-race, fetch-reason, settled,
                           machinehold: a machine-wide or all-machines HOLD binds no slot but slot 1, as before item 773), to show
                           the test can fail; it also runs tools/watch.sh end to end (slot 9, a private origin, a
                           stand-in claude), or the copy --watch names (item 103: an old one shows the fault)
"""
import os, re, subprocess, sys

POOL = "## Pool"
IN_HAND = "## In hand"
BREAK = set(filter(None, os.environ.get("OC_POOL_BREAK", "").split(",")))
QUEUES = {"mac": ("Mac", "## Queue for the Mac"), "pc": ("PC", "## Queue for the PC")}
LINE = re.compile(r"^P(\d+)\. ")


def claim_name(machine, slot):
    label = QUEUES[machine][0]
    return label if int(slot) == 1 else "%s %d" % (label, int(slot))


def own_takes(line, slot):
    """The watcher's rule for its own queue (tools/watch.sh's TOP line; tools/queue_lint.py takers)."""
    a = "(alongside)" in line
    t = re.search(r"\(slot [0-9]+\)", line) is not None
    m = ("(slot %d)" % slot) in line
    return (slot == 1 and not a and not t) or (slot == 2 and a) or (slot >= 3 and m)


def pool_for(line, machine):
    """Whose a pool line is: (pc) the PC's, (any) both, anything else the Mac's."""
    if "machine" in BREAK:
        return True
    if "(any)" in line:
        return True
    return ("(pc)" in line) == (machine == "pc")


def pool_lines(text, machine=None):
    out, s = [], False
    for l in text.split("\n"):
        if l.startswith("## "):
            s = l.rstrip() == POOL
            continue
        if s and LINE.match(l) and (machine is None or pool_for(l, machine)):
            out.append(l)
    return out


# Item 773 (Codex 2026-12-20 22:36; Gemini's order 2026-12-21 06:50): a HOLD line bound only the slot it named (look()
# matched the exact claim name), so with "- Mac · HOLD" and "- PC · HOLD" in hand a pool line "(any)" made Mac 3-6 and
# PC 2-6 eligible, and a "(slot 3)" queue line passed qtake. A machine-wide line holds every slot of its machine, and an
# all-machines line every slot of both. The per-slot form keeps its meaning (the slot it names only).
MACHINE_HOLD = re.compile(r"^- (?:(mac|pc) \(all slots\)|(all machines)) · hold\b", re.I)


def machine_hold(line, machine):
    """True for an In hand line that holds every slot of `machine`: its own (all slots) form, or the all-machines one."""
    if "machinehold" in BREAK:
        return False
    m = MACHINE_HOLD.match(line)
    return bool(m and (m.group(2) or m.group(1).lower() == machine))


def slot_hold(line, machine, slot):
    """The per-slot form: '- Mac · HOLD ...' holds the Mac's slot 1 only, '- Mac 3 · HOLD ...' its slot 3 only."""
    return re.match(r"^- %s · hold\b" % re.escape(claim_name(machine, slot)), line, re.I) is not None


def held(text, machine, slot):
    """The first In hand line of a HOLD that covers this slot (machine-wide, all machines, or its own), else ''."""
    sec = ""
    for l in text.split("\n"):
        if l.startswith("## "):
            sec = l.rstrip()
        elif sec == IN_HAND and (machine_hold(l, machine) or slot_hold(l, machine, slot)):
            return l
    return ""


def look(text, machine, slot):
    slot = int(slot)
    claim = "- %s " % claim_name(machine, slot)
    queue = QUEUES[machine][1]
    busy = top = hold = None
    sec = ""
    for l in text.split("\n"):
        if l.startswith("## "):
            sec = l
            continue
        if busy is None and sec.rstrip() == IN_HAND and (l.startswith(claim + "·") or l.startswith(claim + "(")):
            busy = l
        if hold is None and sec.rstrip() == IN_HAND and machine_hold(l, machine):
            hold = l
        if top is None and sec.startswith(queue) and re.match(r"^[0-9]+\. ", l) and own_takes(l, slot) \
                and ("settled" in BREAK or not is_settled(l)):     # item 735: a merged or done item is never claimed again
            top = l
    if busy:
        return "busy", busy[:90]
    if hold:                 # item 773: the slot's own claim first (stale_claim may settle it); then the machine's hold
        return "busy", hold[:90]
    if top and "own-first" not in BREAK:
        return "work", top
    pl = pool_lines(text, machine)
    if pl:
        return "pool", pl[0]
    if top:
        return "work", top
    return "empty", "nothing queued"


def short(line, n=100):
    s = LINE.sub("", line)
    s = re.sub(r"\[[^\]]*\]\s*", "", s, count=1)       # its role tag
    s = re.sub(r"\((pc|mac|any)\)\s*", "", s).replace("**", "").strip()
    return s if len(s) <= n else s[:n].rstrip() + " ..."


def claim_line(machine, slot, line, when):
    n = LINE.match(line).group(1)
    return "- %s · pool P%s: %s · the files its item names · since %s" % (claim_name(machine, slot), n, short(line), when)


def take(text, machine, slot, line, when):
    """NOW.md with the pool line moved to In hand as the slot's claim; None if the line is not in the pool."""
    L = text.split("\n")
    sec, at = "", None
    for i, l in enumerate(L):
        if l.startswith("## "):
            sec = l.rstrip()
            continue
        if sec == POOL and l.rstrip() == line.rstrip():
            at = i
            break
    if at is None or IN_HAND not in [x.rstrip() for x in L]:
        return None, None
    del L[at]
    c = claim_line(machine, slot, line, when)
    h = [x.rstrip() for x in L].index(IN_HAND) + 1
    while h < len(L) and L[h].startswith("- "):
        h += 1
    L.insert(h, c)
    return "\n".join(L), c


def give_back(text, machine, slot, line, when, why=""):
    """A failed session's claim out of In hand; its line back on top of the pool, unless it failed before.
    With `why` (item 773: given back before its session started, under a HOLD or a failed refresh) the line goes back
    as it was, unmarked, since nothing was tried."""
    L = text.split("\n")
    m = LINE.match(line)
    pre = "- %s · pool P%s:" % (claim_name(machine, slot), m.group(1) if m else "?")
    sec, out, dropped = "", [], False
    for l in L:
        if l.startswith("## "):
            sec = l.rstrip()
        if sec == IN_HAND and l.startswith(pre) and not dropped:
            dropped = True
            continue
        out.append(l)
    if not dropped:
        return None, "its claim is not in hand any more (the session finished, or took it out)"
    back = bool(why) or "(failed once" not in line
    if back:
        i = [x.rstrip() for x in out].index(POOL) + 1 if POOL in [x.rstrip() for x in out] else None
        if i is None:
            return None, "no Pool section"
        while i < len(out) and not LINE.match(out[i]) and not out[i].startswith("## "):
            i += 1
        out.insert(i, line.rstrip() if why else "%s (failed once at %s, %s)" % (line.rstrip(), when, claim_name(machine, slot)))
    return "\n".join(out), ("put back on top of the pool" if back else "failed twice: not put back")


def git(d, *a):
    return subprocess.run(["git"] + list(a), cwd=d, capture_output=True, text=True, encoding="utf-8", errors="replace")   # utf-8 on Windows too (its NOW.md has "·")


def _push_loop(d, edit, msg, tries=5):
    """Each try starts again from origin/main, so a refused push (someone else's commit) is redone afresh."""
    import time
    last = ""
    for k in range(tries):
        if k:
            time.sleep(float(os.environ.get("OC_POOL_WAIT", "3")) * k)
        bad = None   # git's own words go into the reason (item 103: a claim that failed said nothing)
        for step in (("fetch", "-q", "origin"), ("reset", "-q", "--hard", "origin/main")):
            r = git(d, *step)
            if r.returncode:
                said = [l.strip() for l in (r.stderr + r.stdout).splitlines() if l.strip()]
                said = [l for l in said if l.startswith(("fatal:", "error:"))][:1] or said[-1:]
                bad = "%s failed: %s" % (step[0], (said[0] if said else "git said nothing, exit %d" % r.returncode)[:140])
                break
        if bad:
            last = "" if "fetch-reason" in BREAK else bad
            continue
        p = os.path.join(d, "NOW.md")
        text = open(p, encoding="utf-8").read()
        new, info = edit(text)
        if new is None:
            return 3, info
        open(p, "w", encoding="utf-8", newline="\n").write(new)
        git(d, "add", "NOW.md")
        if git(d, "commit", "-q", "-m", msg(info)).returncode:
            last = "commit failed"
            continue
        r = git(d, "push", "-q", "origin", "HEAD:main")
        if r.returncode == 0:
            return 0, info
        last = "push refused: " + (r.stderr.strip().splitlines() or [""])[-1][:120]
    return 1, last


def claim(d, machine, slot, when):
    got = {}

    def edit(text):
        kind, line = look(text, machine, slot)
        if kind != "pool":
            return None, "%s|%s" % (kind, line)
        new, c = take(text, machine, slot, line, when)
        got["line"], got["claim"] = line, c
        return new, line
    rc, info = _push_loop(d, edit, lambda line: "NOW: %s takes pool %s (the watcher)" % (claim_name(machine, slot), line.split(".")[0]))
    if rc == 0:
        return 0, ["POOL: took " + got["line"], "POOL: claim " + got["claim"]]
    return rc, [("POOL: none " if rc == 3 else "POOL: FAIL ") + info]


def release(d, machine, slot, line, when, why=""):
    rc, info = _push_loop(d, lambda t: give_back(t, machine, slot, line, when, why),
                          (lambda i: "NOW: %s gives back pool %s before starting (%s); its line %s" % (claim_name(machine, slot), line.split(".")[0], why, i))
                          if why else (lambda i: "NOW: %s's pool session failed; its line %s" % (claim_name(machine, slot), i)))
    return rc, ["POOL: %s %s" % ("released," if rc == 0 else "not released:", info)]


# ------------------------------------------- the slot's own queue item (item 194)
# The watcher claims the top item of its own queue before the session starts and takes it out when
# the session has pushed its work, so a builder never reads NOW.md (about 55k tokens, paid on every
# turn of a session). The queue line stays in its queue while the job is in hand (the slot is busy
# by its In hand line); the finishing commit takes the line and the claim out together.

ITEM = re.compile(r"^([0-9]+)\. ")


def claim_prefix(machine, slot, line):
    """The start of the In hand line that claims `line`: '- Mac 2 · item 194:' or '- Mac 2 · pool P83:'."""
    m = ITEM.match(line)
    if m:
        return "- %s · item %s:" % (claim_name(machine, slot), m.group(1))
    m = LINE.match(line)
    return "- %s · pool P%s:" % (claim_name(machine, slot), m.group(1) if m else "?")


def item_claim_line(machine, slot, line, when):
    s = ITEM.sub("", line)
    s = re.sub(r"\[[^\]]*\]\s*", "", s, count=1)                # its role tag
    s = re.sub(r"\((alongside|slot [0-9]+)\)\s*", "", s).replace("**", "").strip()
    s = s if len(s) <= 100 else s[:100].rstrip() + " ..."
    return "%s %s · the files its item names · since %s" % (claim_prefix(machine, slot, line), s, when)


def _insert_in_hand(L, c):
    h = [x.rstrip() for x in L].index(IN_HAND) + 1
    while h < len(L) and L[h].startswith("- "):
        h += 1
    L.insert(h, c)


def qtake(text, machine, slot, when):
    """NOW.md with a claim for the slot's top queue item added to In hand: (new, line, claim), or (None, why, None)."""
    kind, line = look(text, machine, slot)
    if kind != "work" or not ITEM.match(line):
        return None, "%s|%s" % (kind, line), None
    L = text.split("\n")
    if IN_HAND not in [x.rstrip() for x in L]:
        return None, "no In hand section", None
    c = item_claim_line(machine, slot, line, when)
    _insert_in_hand(L, c)
    return "\n".join(L), line, c


TAG = re.compile(r"^([0-9]+)\. (\[[^\]]*\])")


def same_item(sec, l, line):
    """The queue line `line` was claimed as, though its words were edited since (2026-12-07: Claudia added
    a note to item 227 while its session ran, the finish missed it, and slot 5 took it again): the same
    number and the same first tag, in a queue section, so a [vera] line that reuses a number is not taken."""
    a, b = TAG.match(l), TAG.match(line)
    return bool(sec.startswith("## Queue for") and a and b and a.groups() == b.groups())


def _strip(text, machine, slot, line, item_too):
    pre = claim_prefix(machine, slot, line)
    L, out, sec, said = text.split("\n"), [], "", []
    skip = False
    for l in L:
        if l.startswith("## "):
            sec = l.rstrip()
            skip = False
        elif skip and (not l.strip() or ITEM.match(l) or LINE.match(l)):
            skip = False
        if skip:
            continue
        if sec == IN_HAND and l.startswith(pre):
            said.append("claim")
            continue
        if item_too and sec != IN_HAND and line.strip() and (l.strip() == line.strip() or same_item(sec, l, line)):
            said.append("item")
            skip = True          # and the lines that carry on from it, as watch_role.py drop
            continue
        out.append(l)
    return "\n".join(out), said


def finish(text, machine, slot, line):
    """The session pushed its work: the item's line and the claim out, in one commit."""
    new, said = _strip(text, machine, slot, line, True)
    if not said:
        return None, "nothing to take out (the session took them out itself)"
    return new, " and ".join(sorted(set(said), key=said.index))


def unclaim(text, machine, slot, line):
    """A failed session that will be tried again: its claim out, its line left on its queue."""
    new, said = _strip(text, machine, slot, line, False)
    if not said:
        return None, "its claim is not in hand any more"
    return new, "claim"


# Item 735 (repair 2 of 5; walaby's word through Gemini Desktop, 2026-12-20 18:32): no item leaves NOW on a session's
# word. Item 571 was taken out as finished though nothing was built: the watcher finished an item when its session ended
# well and any commit lay between the claim and the session's HEAD. Now a builder's own commit naming the item marks it
# "Merged, awaiting verification" in place, and the item leaves NOW only when Codex has verified it and Gemini accepted
# it (by a person's edit, never the watcher's). A merged or done item is settled: look() never claims it again.
# Its tags: the role's [..] and any (..) before the title, so "(alongside)", "(slot 3)", "(red)" and the queue's own
# "(repair, 2 of 5)" all come before the status (NOW.md's 734 was marked so by hand, 2026-12-20).
QTAGS = re.compile(r"^[0-9]+\. (?:\[[^\]]*\]\s*)?(?:\([^)]*\)\s*)*")
SETTLED = re.compile(r"\*\*(?:Merged, awaiting verification:|Done,|Done:)")


def is_settled(line):
    """True for a numbered queue item whose title (after its tags) starts with a merged or done status."""
    m = QTAGS.match(line)
    return bool(m and ITEM.match(line) and SETTLED.match(line[m.end():]))


def merged_status(sha):
    return "**Merged, awaiting verification: %s; primary reader Codex, acceptance Gemini.** " % sha[:9]


def mark_merged(text, machine, slot, line, sha):
    """A builder's own commit landed: only the slot's In hand claim comes out, and the numbered queue item is prefixed
    in place, right after its tags, with the merged status (its carried lines kept). A pool line keeps finish().
    Item 735's second mend (Codex 19:41, Gemini 19:47): the item is looked for only in this machine's own queue, and
    never as a [vera] or [verifier] line, so a copy of its words under "For walaby to try" or in the other machine's
    queue is never marked. First the one line there with the same words, else the one with the same number and first
    tag (same_item); none, or two, and nothing is changed, the claim included: it stays in hand for review."""
    if not ITEM.match(line):
        return finish(text, machine, slot, line)
    pre, queue = claim_prefix(machine, slot, line), QUEUES[machine][1]
    L, sec, exact, same = text.split("\n"), "", [], []
    for i, l in enumerate(L):
        if l.startswith("## "):
            sec = l.rstrip()
        elif sec.startswith(queue) and ITEM.match(l) and not VERIFIER.match(l) and line.strip():
            if l.strip() == line.strip():
                exact.append(i)
            elif same_item(sec, l, line):
                same.append(i)
    at = exact if exact else same
    if len(at) != 1:
        return None, "cannot uniquely identify item in %s queue (%d lines could be it)" % (machine, len(at))
    out, sec, claim, marked = [], "", False, False
    for i, l in enumerate(L):
        if l.startswith("## "):
            sec = l.rstrip()
        elif sec == IN_HAND and l.startswith(pre):
            claim = True
            continue
        elif i == at[0] and not is_settled(l):
            k = QTAGS.match(l).end()
            l, marked = l[:k] + merged_status(sha) + l[k:], True
        out.append(l)
    if not claim and not marked:
        return None, "nothing to mark (no claim in hand, and the item is already settled)"
    return "\n".join(out), " and ".join(w for w, on in (("claim out", claim), ("item marked", marked)) if on)


VERIFIER = re.compile(r"^[0-9]+\.\s+\[(?:vera|verifier)\b", re.I)


def queue_line(text, machine, item, slot=None, claimed=""):
    """Item 333: the line of this machine's queue numbered `item` ('' when it is gone), for a claim the
    watcher finds in hand with no session of its own on it.
    Item 735's mend (Codex 19:09, Gemini 19:15): a watcher's claim is always a builder's (watch.sh claims nothing
    for a verifier), and a [vera] check may share its number, so [vera] and [verifier] lines are never returned.
    With `claimed` (the line as it stood when it was claimed): the line that is it, by its words, else by its number
    and first tag (same_item); '' when none, or when more than one has its number and tag. Without: the one line of
    the number this slot takes (own_takes), else the one line of the number at all (its slot tag edited since);
    '' when there is none, or more than one."""
    queue, sec, cands = QUEUES[machine][1], "", []
    for l in text.split("\n"):
        if l.startswith("## "):
            sec = l
        elif sec.startswith(queue) and l.startswith("%s. " % item) and not VERIFIER.match(l):
            cands.append((sec, l))
    if claimed.strip():
        exact = [l for _, l in cands if l.strip() == claimed.strip()]
        if exact:
            return exact[0]
        same = [l for sc, l in cands if same_item(sc, l, claimed)]
        return same[0] if len(same) == 1 else ""
    if slot is not None:
        mine = [l for _, l in cands if own_takes(l, int(slot))]
        if mine:
            return mine[0] if len(mine) == 1 else ""
    return cands[0][1] if len(cands) == 1 else ""


def queue_count(text, machine):
    """Item 496: how many numbered items this machine's queue holds (the one in hand included)."""
    queue, sec, n = QUEUES[machine][1], "", 0
    for l in text.split("\n"):
        if l.startswith("## "):
            sec = l
        elif sec.startswith(queue) and ITEM.match(l):
            n += 1
    return n


def item_label(line):
    m = ITEM.match(line)
    return "item %s" % m.group(1) if m else "pool %s" % line.split(".")[0]


def qclaim(d, machine, slot, when):
    got = {}

    def edit(text):
        new, line, c = qtake(text, machine, slot, when)
        if new is not None:
            got["line"], got["claim"] = line, c
        return new, line
    rc, info = _push_loop(d, edit, lambda line: "NOW: %s takes %s" % (claim_name(machine, slot), item_label(line)))
    if rc == 0:
        return 0, ["QUEUE: took " + got["line"], "QUEUE: claim " + got["claim"]]
    return rc, [("QUEUE: none " if rc == 3 else "QUEUE: FAIL ") + info]


def qfinish(d, machine, slot, line):
    rc, info = _push_loop(d, lambda t: finish(t, machine, slot, line),
                          lambda i: "NOW: %s finished %s (the watcher takes out its %s)" % (claim_name(machine, slot), item_label(line), i))
    if rc == 3:
        return 0, ["QUEUE: finished, " + info]
    return rc, ["QUEUE: %s %s" % ("finished, took out its" if rc == 0 else "not finished:", info)]


def qmark_merged(d, machine, slot, line, sha):
    rc, info = _push_loop(d, lambda t: mark_merged(t, machine, slot, line, sha),
                          lambda i: "NOW: %s merged %s at %s, awaiting verification (the watcher: %s)" % (claim_name(machine, slot), item_label(line), sha[:9], i))
    if rc == 3 and not info.startswith("cannot uniquely identify"):
        return 0, ["QUEUE: merged, " + info]
    return rc, ["QUEUE: %s %s" % ("merged at %s, awaiting verification:" % sha[:9] if rc == 0 else "not marked merged:", info)]


def qunclaim(d, machine, slot, line, why=""):
    rc, info = _push_loop(d, lambda t: unclaim(t, machine, slot, line),
                          (lambda i: "NOW: %s gives back %s before starting (%s); the item stays queued" % (claim_name(machine, slot), item_label(line), why))
                          if why else (lambda i: "NOW: %s's session on %s failed; its claim out for the retry" % (claim_name(machine, slot), item_label(line))))
    return rc, ["QUEUE: %s %s" % ("claim taken out," if rc == 0 else "claim not taken out:", info)]


def count(text):
    a = pool_lines(text)
    return len(a), len([l for l in a if pool_for(l, "mac")]), len([l for l in a if pool_for(l, "pc")])


# ---------------------------------------------------------------- selftest

def selftest():
    import tempfile
    bad = []

    def check(name, ok):
        print("  %s %s" % ("ok  " if ok else "FAIL", name))
        if not ok:
            bad.append(name)
    base = ("# Who\n\n## In hand\n- Mac · item 5, something · core/ · since 2026-12-06 20:00\n\n"
            "## Queue for the Mac (Claudia), in order\n\n%s\n## Queue for the PC (Claude), in order\n\n%s\n"
            "## Pool\n\nAny idle slot takes the top line (tools/pool.py).\n\n%s\n## Back to Claudia\n\n")
    pool2 = "P1. [bea] **First pool job**\nP2. [bea] (alongside) **Second pool job**\nP3. [bea] (pc) **A PC job**\n"
    t = base % ("", "", pool2)
    check("an idle slot with nothing of its own takes the top pool line", look(t, "mac", 3) == ("pool", "P1. [bea] **First pool job**"))
    check("slot 2 takes it too: a pool line's (alongside) is not a slot tag", look(t, "mac", 2)[0] == "pool")
    check("a slot with a claim in hand takes nothing", look(t, "mac", 1)[0] == "busy")
    ed = base.replace("- Mac · item 5, something", "- Mac 3 · item 9: Old words") % ("9. [vera] **Check 9**\n9. [bea] (slot 3) **New words**, edited after the claim\n", "", pool2)
    got, said = finish(ed, "mac", 3, "9. [bea] (slot 3) **Old words**")
    check("an item edited after its claim still goes out with it, by its number and tag", got is not None and "New words" not in got and "item" in said and "claim" in said)
    check("... and a [vera] line of the same number stays", got is not None and "9. [vera] **Check 9**" in got)
    # item 735: a builder's own commit marks the item merged in place; nothing leaves the queue on the watcher's word
    check("is_settled: a merged or done status after the tags settles an item; a plain title, a pool line or a status further on does not",
          is_settled("9. [bea] **Merged, awaiting verification: 0123456789; primary reader Codex, acceptance Gemini.** **T**")
          and is_settled("9. [bea] (alongside) (slot 3) (red) **Done, Windows 1 (x).** **T**")
          and is_settled("9. [opus medium] (repair, 2 of 5) **Merged, awaiting verification: 0dd87f9e9.** **T**")
          and is_settled("9. **Done: by hand.** **T**")
          and not is_settled("9. [bea] **T** **Merged, awaiting verification: x**")
          and not is_settled("9. [bea] **Donegal pier**") and not is_settled("P9. [bea] **Done, x**"))
    mm = base.replace("- Mac · item 5, something", "- Mac 3 · item 9: Old words") % (
        "9. [vera] **Check 9**\n9. [bea] (slot 3) (red) **New words**, edited after the claim\n   - a line carried under it\n10. [bea] (slot 3) **Next**\n", "", pool2)
    got, said = mark_merged(mm, "mac", 3, "9. [bea] (slot 3) (red) **Old words**", "0123456789abcdef")
    check("mark_merged: the slot's claim comes out of In hand", got is not None and "- Mac 3 · item 9:" not in got and said == "claim out and item marked")
    check("... the item stays, prefixed in place after its tags, its carried line kept",
          got is not None and "9. [bea] (slot 3) (red) **Merged, awaiting verification: 012345678; primary reader Codex, acceptance Gemini.** **New words**, edited after the claim\n   - a line carried under it\n" in got)
    check("... and a [vera] line of the same number is untouched", got is not None and "\n9. [vera] **Check 9**\n" in got)
    check("look() skips the merged item: the slot's next item is its top", got is not None and look(got, "mac", 3) == ("work", "10. [bea] (slot 3) **Next**"))
    again, _ = mark_merged(got or "", "mac", 3, "9. [bea] (slot 3) (red) **Old words**", "fedcba9876")
    check("marking an item already merged, with no claim in hand, changes nothing", again is None)
    check("look() skips a done item too, and an item marked by hand after a (repair, ...) tag",
          look(base % ("1. [bea] **Done, Windows 2.** **A**\n2. [opus] (repair, 1 of 5) **Merged, awaiting verification: 0dd87f9e9.** **B**\n3. [bea] **C**\n", "", ""), "mac", 1)[0] == "busy"
          and look(base.replace("- Mac · item 5, something", "- Mac 2 · item 5") % ("1. [bea] **Done, Windows 2.** **A**\n2. [opus] (repair, 1 of 5) **Merged, awaiting verification: 0dd87f9e9.** **B**\n3. [bea] **C**\n", "", ""), "mac", 1) == ("work", "3. [bea] **C**"))
    pm, psaid = mark_merged(t.replace("## In hand\n", "## In hand\n- Mac 4 · pool P1: First pool job · x\n"), "mac", 4, "P1. [bea] **First pool job**", "0123456789")
    check("a pool line keeps the old finish: the line and its claim out", pm is not None and "First pool job" not in pm and "item" in psaid)
    # item 735's mend (Codex 19:09): a [vera] check of the same number, put above the claimed builder, was the line
    # the stale claim settled; queue_line never returns a [vera] or [verifier] line, and finds the claimed one
    bus, tram = "735. [bea] (red) **Verify the bus**", "735. [vera] **Check the tram**"
    qv = base % ("", "%s\n%s\n736. [bea] **Next**\n" % (tram, bus), "")
    check("queue_line skips a [vera] line of the same number above the builder", queue_line(qv, "pc", "735", 1) == bus)
    check("... and a [verifier] line, and finds nothing when only a check has the number",
          queue_line(base % ("", "735. [Verifier] **Check**\n%s\n" % bus, ""), "pc", "735", 1) == bus
          and queue_line(base % ("", "%s\n736. [bea] **Next**\n" % tram, ""), "pc", "735", 1) == "")
    check("with the claimed line: the line that is it, by its words or by its number and tag (edited since)",
          queue_line(qv, "pc", "735", 1, bus) == bus
          and queue_line(qv.replace("Verify the bus", "Verify the bus, edited"), "pc", "735", 1, bus) == bus.replace("Verify the bus", "Verify the bus, edited"))
    check("... and '' when the claimed builder is gone, though a [vera] line of its number stays",
          queue_line(qv.replace(bus + "\n", ""), "pc", "735", 1, bus) == "")
    two = base % ("", "735. [bea] (slot 3) **Three**\n735. [bea] **One**\n", "")
    check("without it: the line this slot takes (slot 1 the untagged, slot 3 its own)",
          queue_line(two, "pc", "735", 1) == "735. [bea] **One**" and queue_line(two, "pc", "735", 3) == "735. [bea] (slot 3) **Three**")
    check("... else the one line of the number (its slot tag edited); '' when none, or two that this slot does not take",
          queue_line(base % ("", "735. [bea] (slot 3) **Three**\n", ""), "pc", "735", 1) == "735. [bea] (slot 3) **Three**"
          and queue_line(base % ("", "", ""), "pc", "735", 1) == ""
          and queue_line(base % ("", "735. [bea] (slot 3) **Three**\n735. [bea] (slot 4) **Four**\n", ""), "pc", "735", 1) == ""
          and queue_line(base % ("", "735. [bea] **One**\n735. [opus] **Also one**\n", ""), "pc", "735", 1) == "")
    # item 735's second mend (Codex 19:41): the same words earlier in NOW, under "For walaby to try" or in the Mac's
    # queue, were the line mark_merged marked; the PC's own line stayed open and look() took it again
    claimpc = "- PC · item 735: Verify the bus · the files its item names · since 2026-12-20 19:30\n"
    def nowx(try_, mac, pc):
        return ("# Who\n\n## In hand\n%s\n## For walaby to try\n\n%s\n## Queue for the Mac (Claudia), in order\n\n%s\n"
                "## Queue for the PC (Claude), in order\n\n%s\n## Back to Claudia\n\n") % (claimpc, try_, mac, pc)
    pcq = "%s\n736. [bea] **Next**\n" % bus
    mbus = "735. [bea] (red) **Merged, awaiting verification: 012345678; primary reader Codex, acceptance Gemini.** **Verify the bus**"
    for name, t0 in (("(a) an identical earlier line under For walaby to try", nowx(bus + "\n", "", pcq)),
                     ("(b) an identical earlier line in the Mac's queue", nowx("", bus + "\n", pcq))):
        got, said = mark_merged(t0, "pc", 1, bus, "0123456789abcdef")
        check("%s stays untouched, the PC's own line is marked merged, the claim is out, and look(pc, 1) takes 736" % name,
              got is not None and got.count(bus + "\n") == 1 and (mbus + "\n") in got and got.index(bus) < got.index(mbus)
              and "- PC · item 735:" not in got and look(got, "pc", 1) == ("work", "736. [bea] **Next**"))
    amb, why = mark_merged(nowx("", "", "%s\n%s\n736. [bea] **Next**\n" % (bus, bus)), "pc", 1, bus, "0123456789")
    amb2, why2 = mark_merged(nowx("", "", "%s\n%s\n" % (bus.replace("bus**", "bus, A**"), bus.replace("bus**", "bus, B**"))), "pc", 1, bus, "0123456789")
    gone, why3 = mark_merged(nowx("", "", "736. [bea] **Next**\n"), "pc", 1, bus, "0123456789")
    check("(c) two builder lines that could be it, by words or by number and tag, or none: nothing changed, the claim kept for review",
          amb is None and amb2 is None and gone is None and all(w.startswith("cannot uniquely identify item in pc queue") for w in (why, why2, why3)))
    own = base % ("7. [bea] (slot 3) **Its own job**\n", "", pool2)
    check("a slot with an item of its own takes that, not the pool", look(own, "mac", 3) == ("work", "7. [bea] (slot 3) **Its own job**"))
    check("... while a slot whose queue has nothing for it takes the pool", look(own, "mac", 4)[0] == "pool")
    check("the PC takes only a (pc) or (any) line", look(t, "pc", 2) == ("pool", "P3. [bea] (pc) **A PC job**"))
    check("the Mac never takes a (pc) line", "(pc)" not in "".join(pool_lines(t, "mac")))
    check("an (any) line is both machines'", pool_for("P4. [bea] (any) **x**", "pc") and pool_for("P4. [bea] (any) **x**", "mac"))
    check("an empty pool and queue: empty", look(base % ("", "", ""), "mac", 3) == ("empty", "nothing queued"))
    new, c = take(t, "mac", 3, "P1. [bea] **First pool job**", "2026-12-06 21:30")
    check("taking moves the line out of the pool", new is not None and "P1. [bea] **First pool job**" not in new)
    check("... and into In hand as the slot's claim, which the watcher reads as busy", look(new, "mac", 3)[0] == "busy" and c.startswith("- Mac 3 · pool P1: First pool job · "))
    check("the next slot then takes the next line", look(new, "mac", 4) == ("pool", "P2. [bea] (alongside) **Second pool job**"))
    check("a line already taken cannot be taken again", take(new, "mac", 4, "P1. [bea] **First pool job**", "x")[0] is None)
    check("slot 1's claim is not read as slot 3's, nor slot 3's as slot 1's", look(new, "mac", 1)[1].startswith("- Mac · item 5"))
    back, why = give_back(new, "mac", 3, "P1. [bea] **First pool job**", "2026-12-06 22:00")
    check("a failed session's line goes back on top of the pool, its claim out of In hand",
          back is not None and pool_lines(back)[0].startswith("P1. [bea] **First pool job** (failed once at") and look(back, "mac", 3)[0] == "pool")
    new2, _ = take(back, "mac", 3, pool_lines(back)[0], "2026-12-06 22:05")
    back2, why2 = give_back(new2, "mac", 3, pool_lines(back)[0], "2026-12-06 22:30")
    check("a line that fails twice is not put back", back2 is not None and "First pool job" not in "".join(pool_lines(back2)) and "twice" in why2)
    q2 = base % ("1. [bea] **A**\n2. [bea] **B**\n", "9. [bea] **PC**\n", "")
    check("qleft counts only this machine's numbered items", queue_count(q2, "mac") == 2 and queue_count(q2, "pc") == 1)
    check("count: all, the Mac's, the PC's", count(t) == (3, 2, 1))
    # the real race: two slots, two clones of one origin, both read P1 before either has pushed
    with tempfile.TemporaryDirectory() as tmp:
        origin, a, b = (os.path.join(tmp, x) for x in ("origin.git", "a", "b"))
        git(tmp, "init", "-q", "--bare", "-b", "main", origin)
        seed = os.path.join(tmp, "seed")
        git(tmp, "clone", "-q", origin, seed)
        for d in (seed,):
            git(d, "config", "user.email", "pool@test"), git(d, "config", "user.name", "pool")
        open(os.path.join(seed, "NOW.md"), "w", encoding="utf-8", newline="\n").write(base % ("", "", pool2))
        git(seed, "add", "NOW.md"), git(seed, "commit", "-q", "-m", "seed"), git(seed, "push", "-q", "origin", "HEAD:main")
        for d in (a, b):
            git(tmp, "clone", "-q", origin, d)
            git(d, "config", "user.email", "pool@test"), git(d, "config", "user.name", "pool")
        # b has read origin and taken P1 in its own commit, but not pushed yet; a claims and pushes first
        text_b = open(os.path.join(b, "NOW.md"), encoding="utf-8").read()
        nb, _ = take(text_b, "mac", 4, look(text_b, "mac", 4)[1], "2026-12-06 21:40")
        open(os.path.join(b, "NOW.md"), "w", encoding="utf-8", newline="\n").write(nb)
        git(b, "commit", "-qam", "b takes P1, not pushed yet")
        os.environ["OC_POOL_WAIT"] = "0"
        ra, outa = claim(a, "mac", 3, "2026-12-06 21:40")
        refused = git(b, "push", "-q", "origin", "HEAD:main").returncode != 0
        if "push-race" in BREAK:     # what a watcher that pushed with a rebase, or forced, would do
            git(b, "pull", "-q", "--rebase", "origin", "main"), git(b, "push", "-q", "origin", "HEAD:main")
        else:
            rb, outb = claim(b, "mac", 4, "2026-12-06 21:41")
        git(seed, "fetch", "-q")
        final = git(seed, "show", "origin/main:NOW.md").stdout
        hand = [l for l in final.split("\n") if " · pool P" in l]
        check("slot 3 took P1 (its push went first)", ra == 0 and outa[0] == "POOL: took P1. [bea] **First pool job**")
        check("slot 4's push of the same line was refused", refused)
        check("two slots never hold the same line: one claim on P1, and slot 4 holds P2",
              len([l for l in hand if "pool P1:" in l]) == 1 and any(l.startswith("- Mac 4 · pool P2:") for l in hand))
        check("the pool then holds only the PC's line", pool_lines(final) == ["P3. [bea] (pc) **A PC job**"])
        rc, out = claim(a, "mac", 3, "2026-12-06 21:42")
        check("a slot that holds a pool claim takes no second line", rc == 3 and out[0].startswith("POOL: none busy|"))
        # item 103: a claim whose fetch fails (origin gone, or a ref locked by another slot's fetch)
        # fails, and says why in git's words, never an empty reason
        c = os.path.join(tmp, "c")
        git(tmp, "clone", "-q", origin, c)
        git(c, "remote", "set-url", "origin", os.path.join(tmp, "gone.git"))
        rc, out = claim(c, "mac", 5, "2026-12-06 21:43")
        why = out[0][len("POOL: FAIL fetch failed:"):].strip() if out[0].startswith("POOL: FAIL fetch failed:") else ""
        check("a claim whose fetch fails exits 1 and says why, in git's words (%d characters of git's, starting %r)"
              % (len(why), why[:6]), rc == 1 and why.startswith(("fatal:", "error:")) and len(why) > 10)   # its text names a temporary folder: not printed
        git(c, "remote", "set-url", "origin", origin)
        git(c, "fetch", "-q", "origin")
        check("... and took nothing: P3 is still the pool's only line", pool_lines(git(c, "show", "origin/main:NOW.md").stdout) == ["P3. [bea] (pc) **A PC job**"])
    # item 103: tools/watch.sh runs claim and release in a fresh checkout, which has no .test/; with a
    # relative LOG its 2>>"$LOG" failed, the claim never ran, and the slot sat idle saying nothing.
    # So every file the watcher writes is named from $ROOTDIR, and claim's errors come back with it.
    # (OC_POOL_WATCH points this at another copy of watch.sh, to show the check fails on the old one.)
    hold_checks(check, sys.modules[__name__])
    # item 773: held(), which the watcher asks on a fresh origin/main just before a session starts
    ht = HOLD_NOW % ("- PC · HOLD until item 773 lands · nothing · since 2026-12-21 06:51\n"
                     "- PC 3 · item 9: PC three · the files its item names · since 2026-12-21 06:51\n")
    check("held(): the per-slot '- PC · HOLD' covers the PC's slot 1 only, and a claim line is no hold",
          held(ht, "pc", 1).startswith("- PC · HOLD") and held(ht, "pc", 2) == "" and held(ht, "pc", 3) == "" and held(ht, "mac", 1) == "")
    check("held(): '- PC (all slots) · HOLD' covers PC slots 1 to 6 and no Mac slot; '- All machines · HOLD' covers all twelve",
          all(held(HOLD_NOW % PC_ALL, "pc", n) == PC_ALL.rstrip("\n") for n in range(1, 7))
          and all(held(HOLD_NOW % PC_ALL, "mac", n) == "" for n in range(1, 7))
          and all(held(HOLD_NOW % ALL_M, m, n) == ALL_M.rstrip("\n") for m in ("mac", "pc") for n in range(1, 7)))
    gb, gwhy = give_back(t.replace("## In hand\n", "## In hand\n- Mac 4 · pool P1: First pool job · x\n").replace("P1. [bea] **First pool job**\n", ""),
                         "mac", 4, "P1. [bea] **First pool job**", "2026-12-21 07:00", "a HOLD now covers Mac 4")
    check("a pool claim given back before its session started (release --why) goes back on top unmarked, its claim out",
          gb is not None and pool_lines(gb)[0] == "P1. [bea] **First pool job**" and " · pool P1:" not in gb)
    wpath = os.environ.get("OC_POOL_WATCH") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "watch.sh")
    wsh = open(wpath, encoding="utf-8").read()
    files = re.findall(r'(?m)(?:^|;\s*)(STATE|LOG|LOCK|MAILSEEN)="([^"]*)"', wsh)
    check("the watcher names its log, state, lock and mail files from $ROOTDIR, not from the folder it is in (%s)"
          % ", ".join("%s=%s" % f for f in files if not f[1].startswith("$ROOTDIR/")),
          len(files) >= 4 and all(v.startswith("$ROOTDIR/") for _, v in files))
    cl = [l for l in wsh.splitlines() if 'pool.py" claim' in l or 'pool.py" release' in l]
    check("the watcher keeps what claim and release say, errors too (2>&1), not a redirect inside the checkout",
          len(cl) == 3 and all("2>&1" in l and '2>>"$LOG"' not in l for l in cl))   # item 773 added hold_recheck's release
    watcher_e2e(wpath, check)
    print("POOL: " + ("FAIL (%d): %s" % (len(bad), "; ".join(bad)) if bad else "PASS"))
    return 1 if bad else 0


# Item 773's cases. NOW.md with the probe Codex used (2026-12-20 22:36): a pool line (any), a (pc) and a Mac one; queue
# lines untagged, (alongside) and (slot 3) to (slot 6) on both machines. HOLD_NOW % <In hand lines>.
HOLD_NOW = ("# Who\n\n## In hand\n%s\n## Queue for the Mac (Claudia), in order\n\n"
            "1. [bea] **Mac one**\n2. [bea] (alongside) **Mac two**\n3. [bea] (slot 3) **Mac three**\n4. [bea] (slot 4) **Mac four**\n"
            "5. [bea] (slot 5) **Mac five**\n6. [bea] (slot 6) **Mac six**\n\n## Queue for the PC (Claude), in order\n\n"
            "11. [bea] **PC one**\n12. [bea] (alongside) **PC two**\n13. [bea] (slot 3) **PC three**\n14. [bea] (slot 4) **PC four**\n"
            "15. [bea] (slot 5) **PC five**\n16. [bea] (slot 6) **PC six**\n\n"
            "## Pool\n\nAny idle slot takes the top line.\n\nP99999. [bea] (any) **The probe**\nP2. [bea] (pc) **A PC job**\nP3. [bea] **A Mac job**\n\n"
            "## Back to Claudia\n\n")
PER_SLOT = ("- Mac · HOLD until item 773 lands · nothing · since 2026-12-21 06:51\n"
            "- PC · HOLD until item 773 lands · nothing · since 2026-12-21 06:51\n")
MAC_ALL = "- Mac (all slots) · HOLD until: item 773 is accepted · the gate before any Mark watcher restarts · since 2026-12-21 07:00\n"
PC_ALL = "- PC (all slots) · HOLD until: item 773 is accepted · since 2026-12-21 07:00\n"
ALL_M = "- All machines · HOLD until: walaby says go · since 2026-12-21 07:00\n"


def hold_checks(check, P):
    """Item 773: a machine-wide and an all-machines HOLD bind every slot, through P.look and P.qtake only, so the same
    cases run against an older copy of pool.py (they fail on the one before item 773)."""
    S = range(1, 7)
    when = "2026-12-21 07:00"
    def eligible(t, m):
        return [n for n in S if P.look(t, m, n)[0] != "busy"]
    def takes(t, m):
        return [n for n in S if P.qtake(t, m, n, when)[0] is not None]
    t = HOLD_NOW % PER_SLOT
    check("the per-slot lines keep their meaning: '- Mac · HOLD' and '- PC · HOLD' hold slot 1 only (Codex's probe: the rest stay eligible)",
          eligible(t, "mac") == [2, 3, 4, 5, 6] and eligible(t, "pc") == [2, 3, 4, 5, 6]
          and P.look(t, "mac", 3) == ("work", "3. [bea] (slot 3) **Mac three**"))
    # beside today's per-slot lines, which still hold each machine's slot 1
    for name, line, macs, pcs in (("'- Mac (all slots) · HOLD'", MAC_ALL, [], [2, 3, 4, 5, 6]),
                                   ("'- PC (all slots) · HOLD'", PC_ALL, [2, 3, 4, 5, 6], []),
                                   ("'- All machines · HOLD'", ALL_M, [], [])):
        t = HOLD_NOW % (PER_SLOT + line)
        check("%s: busy for slots 1 to 6 of what it holds (eligible: Mac %s, PC %s; wanted Mac %s, PC %s)"
              % (name, eligible(t, "mac"), eligible(t, "pc"), macs, pcs),
              eligible(t, "mac") == macs and eligible(t, "pc") == pcs)
        check("%s: qtake/qclaim takes no queue line, untagged, (alongside) or (slot N), on a held slot" % name,
              takes(t, "mac") == [n for n in macs] and takes(t, "pc") == [n for n in pcs])
        held_slots = [(m, n) for m, ok in (("mac", macs), ("pc", pcs)) for n in S if n not in ok]
        check("%s: says the hold line as the slot's busy text, and no held slot is offered the (any) probe or any pool line" % name,
              all(P.look(t, m, n) == ("busy", line.rstrip("\n")[:90]) or (n == 1 and P.look(t, m, n)[0] == "busy") for m, n in held_slots))
    t = HOLD_NOW % MAC_ALL.replace("(all slots) · HOLD until:", "(all slots) · hold: until")
    check("the word HOLD is read in any case", eligible(t, "mac") == [])
    nq = HOLD_NOW.replace("13. [bea] (slot 3) **PC three**\n", "").replace("14. [bea] (slot 4) **PC four**\n", "") % PC_ALL
    check("with nothing of its own queued, a held PC slot 4 still takes no pool line, (any) or (pc)",
          P.look(nq, "pc", 4)[0] == "busy" and P.look((HOLD_NOW % "").replace("14. [bea] (slot 4) **PC four**\n", ""), "pc", 4)
          == ("pool", "P99999. [bea] (any) **The probe**"))
    own = HOLD_NOW % (MAC_ALL + "- Mac 3 · item 3: Mac three · the files its item names · since 2026-12-21 06:00\n")
    check("a slot's own claim in hand is still said first under a machine HOLD (so a dead claim can be released)",
          P.look(own, "mac", 3)[1].startswith("- Mac 3 · item 3:") and P.look(own, "mac", 4)[1].startswith("- Mac (all slots) · HOLD"))


def watcher_e2e(wpath, check):
    """Item 103, end to end: the real tools/watch.sh --once as slot 9, in a folder of its own whose
    origin is a bare repo in a temporary folder, with a stand-in claude that fails at once. It must
    claim the pool line (its push lands), start the session, and give the line back when it fails."""
    import shutil, stat, tempfile
    if os.name == "nt" or not shutil.which("bash"):
        print("  skip the watcher end to end (no bash here; tools/watch.ps1 is the PC's)")
        return
    here = os.path.dirname(os.path.abspath(__file__))
    now = ("# Who\n\n## In hand\n- Mac · item 5, something · core/ · since 2026-12-06 20:00\n\n"
           "## Queue for the Mac (Claudia), in order\n\n## Queue for the PC (Claude), in order\n\n"
           "## Pool\n\nAny idle slot takes the top line.\n\nP1. [bea] **A job for the watcher's test**\n\n"
           "## Back to Claudia\n\n## Back to Claude\n")
    with tempfile.TemporaryDirectory() as tmp:
        origin, root = os.path.join(tmp, "origin.git"), os.path.join(tmp, "root")
        git(tmp, "init", "-q", "--bare", "-b", "main", origin)
        git(tmp, "clone", "-q", origin, root)
        git(root, "config", "user.email", "pool@test"), git(root, "config", "user.name", "pool")
        os.makedirs(os.path.join(root, "tools"))
        for f in ("pool.py", "watch_role.py", "manage.py", "roles.json", "queue_lint.py", "privacy.py"):
            shutil.copy(os.path.join(here, f), os.path.join(root, "tools", f))
        shutil.copy(wpath, os.path.join(root, "tools", "watch.sh"))
        open(os.path.join(root, "NOW.md"), "w", encoding="utf-8").write(now)
        open(os.path.join(root, ".gitignore"), "w").write(".test/\n")
        git(root, "add", "-A"), git(root, "commit", "-qm", "seed"), git(root, "push", "-q", "origin", "HEAD:main")
        fake = os.path.join(tmp, "claude")
        open(fake, "w").write("#!/bin/sh\necho '{\"type\":\"result\",\"is_error\":true}'\nexit 1\n")
        os.chmod(fake, os.stat(fake).st_mode | stat.S_IEXEC)
        env = dict(os.environ, OC_SLOT="9", OC_MACHINE="mac", OC_CLAUDE=fake, OC_WATCH_RETRY_WAIT="0", OC_POOL_WAIT="0")
        try:
            r = subprocess.run(["bash", os.path.join(root, "tools", "watch.sh"), "--once"], cwd=root, env=env,
                               capture_output=True, text=True, timeout=120)
            said = r.stdout + r.stderr
        except subprocess.TimeoutExpired:
            said = "(timed out)"
        git(root, "fetch", "-q", "origin")
        log = git(root, "log", "--format=%s", "origin/main").stdout
        final = git(root, "show", "origin/main:NOW.md").stdout
        nothing = [l.split("WATCH: ", 1)[-1][:100] for l in said.splitlines() if "nothing taken" in l]
        check("the watcher, end to end on a private origin: slot 9 claims the pool line in one push%s"
              % (" (it said: %s)" % nothing[0] if nothing else ""), "Mac 9 takes pool P1" in log)
        check("... and when its session fails, the line goes back on top of the pool and the claim out of In hand",
              "failed; its line put back" in log and (pool_lines(final) or [""])[0].startswith("P1. [bea] **A job for the watcher's test** (failed once")
              and " · pool P1:" not in final)
        subprocess.run(["git", "worktree", "prune"], cwd=root, capture_output=True)


def opt(argv, name, default=None):
    if name in argv:
        i = argv.index(name)
        return argv[i + 1]
    return default


def read_now(argv, skip):
    files = [a for i, a in enumerate(argv) if i >= 2 and not a.startswith("--") and argv[i - 1] not in skip]
    if not files or files[0] == "-":
        return sys.stdin.read()
    return open(files[0], encoding="utf-8").read()


def main(argv):
    cmd = argv[1] if len(argv) > 1 else ""
    flags = ("--machine", "--slot", "--time", "--dir", "--line", "--sha", "--why")
    machine = (opt(argv, "--machine", "mac") or "mac").lower()
    slot = int(opt(argv, "--slot", "1"))
    if cmd == "look":
        kind, text = look(read_now(argv, flags), machine, slot)
        print("%s|%s" % (kind, text))
        return 0
    if cmd == "qline":   # item 333: the queue line of one item, NOW.md from a file or stdin
        # item 735's mend: --slot is the claiming slot's, --claimed the line as it stood at the claim
        line = queue_line(read_now(argv, flags + ("--item", "--claimed")), machine, opt(argv, "--item", ""),
                          slot, opt(argv, "--claimed", "") or "")
        print(line)
        return 0 if line else 3
    if cmd == "qleft":   # item 496: items in this machine's queue
        print(queue_count(read_now(argv, flags), machine))
        return 0
    if cmd == "held":    # item 773: the HOLD that covers this slot, if any
        line = held(read_now(argv, flags), machine, slot)
        if line:
            print(line)
        return 0 if line else 3
    if cmd == "count":
        print("%d %d %d" % count(read_now(argv, flags)))
        return 0
    if cmd in ("claim", "release"):
        d = opt(argv, "--dir", ".")
        when = opt(argv, "--time")
        if not when:
            print("POOL: FAIL --time is needed (read from the clock)")
            return 1
        if cmd == "claim":
            rc, out = claim(d, machine, slot, when)
        else:
            line = opt(argv, "--line")
            if line == "-":
                line = sys.stdin.read().strip("\r\n")
            rc, out = release(d, machine, slot, line, when, opt(argv, "--why", "") or "")
        print("\n".join(out))
        return rc
    if cmd == "qmark_merged":   # item 735: the claim out, the item marked merged in place (a pool line: qfinish)
        d, sha = opt(argv, "--dir", "."), opt(argv, "--sha") or ""
        if not re.match(r"^[0-9a-f]{7,40}$", sha):
            print("QUEUE: FAIL --sha is needed (the builder's own commit)")
            return 1
        line = opt(argv, "--line") or ""
        if line == "-":
            line = sys.stdin.read().strip("\r\n")
        rc, out = qmark_merged(d, machine, slot, line, sha)
        print("\n".join(out))
        return rc
    if cmd in ("qclaim", "qfinish", "qunclaim"):
        d = opt(argv, "--dir", ".")
        if cmd == "qclaim":
            when = opt(argv, "--time")
            if not when:
                print("QUEUE: FAIL --time is needed (read from the clock)")
                return 1
            rc, out = qclaim(d, machine, slot, when)
        else:
            line = opt(argv, "--line") or ""
            if line == "-":
                line = sys.stdin.read().strip("\r\n")
            if cmd == "qfinish":
                rc, out = qfinish(d, machine, slot, line)
            else:
                rc, out = qunclaim(d, machine, slot, line, opt(argv, "--why", "") or "")
        print("\n".join(out))
        return rc
    if cmd == "qpreview":   # the dry run's view of qclaim: no git, NOW.md from a file or stdin
        when = opt(argv, "--time") or "YYYY-MM-DD HH:MM"
        new, line, c = qtake(read_now(argv, flags), machine, slot, when)
        if new is None:
            print("QUEUE: none " + line)
            return 3
        print("QUEUE: commit NOW: %s takes %s" % (claim_name(machine, slot), item_label(line)))
        print("QUEUE: claim " + c)
        return 0
    if cmd == "selftest":
        BREAK.update(filter(None, (opt(argv, "--break", "") or "").split(",")))   # the same as OC_POOL_BREAK
        if opt(argv, "--watch"):
            os.environ["OC_POOL_WATCH"] = opt(argv, "--watch")                     # the same as OC_POOL_WATCH
        return selftest()
    print(__doc__)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
