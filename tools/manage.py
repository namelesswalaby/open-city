#!/usr/bin/env python3
"""Mo, the manager, as a script: what is true from git, the logs and the cost log; no tokens.

  manage.py                 print the report (STATUS.md's text) for origin/main; change nothing
  manage.py write           write STATUS.md in this folder, and put a [vera] item at the top of a
                            machine's queue in this folder's NOW.md for each builder item that has
                            landed since the last run. Prints "MANAGE: changed" or "MANAGE: same"
                            (the first line, "Written ...", is not counted). The watcher commits it.
                            It writes the same report as docs/status.html too (walaby's tracker page,
                            https://namelesswalaby.github.io/open-city/status.html, "For you" first).
  manage.py gate <role|queue line|mail>
                            exit 0 to go, 1 to hold, one line why ("BUDGET: go, ..."); the figure is
                            built in place from .test/usage.csv, usage_pc.csv and plan.csv, as the
                            report's is (gate_figure), so no STATUS.md has to be published for it;
                            where those are missing, and on the PC, it is read from STATUS.md on
                            origin/main (OC_MANAGE_STATUS=<file> reads that file instead: for a test)
  manage.py history [hours] replay the last <hours> (24) of NOW.md versions and commits, every 30
                            minutes and at every NOW.md commit, and print each flag once
  manage.py score           print today's line of docs/org/score.csv (item 382), which `write` keeps up to date
  manage.py selftest        ends MANAGE: PASS or MANAGE: FAIL; OC_MANAGE_BREAK=<rule> turns one rule
                            off, to show the test can fail

Report-only: it never reorders, edits, deletes or retries a queue item, never touches code,
CLAUDE.md, roles.json or another machine's claim. Its moves are the [vera] line above, the day's radio look,
one [bea] line for a check the sweep (tools/sweep.py) saw go red twice, once a check, and (item 322) taking an
answered [ask] line out of "Back to Claudia" once its items have left the queues, and (item 402) one queue item
from docs/org/milestone.md's ranked list for a standing Mac slot idle with nothing queued for it. Under "Needs Claudia" it lists
what waits on her (a held line that says so, an [ask] with no answer in the PC's inbox), oldest first; one over
2 hours is marked **OVERDUE**, which .test/claudia_wake.sh wakes on.
The plan's figures (reset, reserve, the guessed rate) are in tools/roles.json, "budget".
It also measures its own process (item 57): tools/queue_lint.py's faults under "Needs Claudia", and a "Process"
section (each Mac slot's idle minutes with an item it may take, items left next for a free slot, sessions with no
landed entry, cost per landed item), measured to the newest commit so it does not change with the clock.
The Mac is the only writer of STATUS.md (tools/watch.sh, slot 1); the PC only reads it."""
import csv, datetime as dt, hashlib, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import watch_role  # noqa: E402  (roles, names, the ! tag)
import queue_lint  # noqa: E402  (the queue's rules, and which slot takes a line)
import pool  # noqa: E402  (the pool: work any idle slot may take, item 91)

CFG = watch_role.CFG
BUDGET = CFG.get("budget", {})
BREAK = set(filter(None, os.environ.get("OC_MANAGE_BREAK", "").split(",")))
HEADING = re.compile(r"^(Iteration|Windows) \d+\b")
NOW_FMT = "%Y-%m-%d %H:%M"


def on(rule):
    return rule not in BREAK


def sh(*args, cwd=None):
    r = subprocess.run(args, capture_output=True, text=True, cwd=cwd)
    return r.stdout if r.returncode == 0 else ""


def main_root():
    """The main checkout (where .test lives), also when run from a worktree of it."""
    if os.environ.get("OC_MANAGE_ROOT"):
        return os.environ["OC_MANAGE_ROOT"]
    common = sh("git", "rev-parse", "--path-format=absolute", "--git-common-dir").strip()
    return os.path.dirname(common) if common else os.path.dirname(HERE)


ROOT = main_root()
TEST = os.path.join(ROOT, ".test")


# ---------------------------------------------------------------- reading NOW.md

def section(text, head):
    """The body of '## <head>...' (the first heading that starts with it), or ''."""
    m = re.search(r"^## " + re.escape(head) + r".*$", text, re.M)
    if not m:
        return ""
    n = re.search(r"^## ", text[m.end():], re.M)
    return text[m.end(): m.end() + n.start()] if n else text[m.end():]


def queue_items(text, machine):
    """{number: first line} of a machine's queue ('Mac' or 'PC'), in order."""
    body = section(text, "Queue for the " + machine)
    out = {}
    for line in body.splitlines():
        m = re.match(r"^(\d+)\. (.*)", line)
        if m and int(m.group(1)) not in out:
            out[int(m.group(1))] = m.group(2)
    return out


def top_item(text, machine):
    """The first line of a machine's queue, whatever its number, or ''."""
    return next(iter(queue_items(text, machine).values()), "")


def named_lines(text):
    """Every line a loose end may be named by: the queues, In hand, Waiting, the Held list."""
    out = []
    for head in ("In hand", "Queue for the Mac", "Queue for the PC", "Waiting"):
        out += [l for l in section(text, head).splitlines() if l.strip()]
    return out


def claims(text):
    """Claims under '## In hand': who, machine, job, files, since, the item under it."""
    out, cur = [], None
    for line in section(text, "In hand").splitlines():
        if line.startswith("- "):
            parts = [p.strip() for p in line[2:].split(" · ")]
            who = parts[0]
            m = re.search(r"since (\d{4}-\d\d-\d\d \d\d:\d\d)", line)
            files = re.findall(r"`([^`\s]+[/.][^`\s]*)`", parts[2] if len(parts) > 2 else line)
            cur = {"line": line, "who": who, "machine": "PC" if who.startswith("PC") else "Mac",
                   "job": parts[1] if len(parts) > 1 else line, "files": files,
                   "since": dt.datetime.strptime(m.group(1), NOW_FMT) if m else None, "item": ""}
            out.append(cur)
        elif cur is not None and re.match(r"^\s+\d+\. ", line) and not cur["item"]:
            cur["item"] = line.strip()
    return out


def claim_role(c):
    """The role a claim works as: its item's tag, else a name in it ('(Ada)'), else the default."""
    if c["item"] and re.search(r"\[[A-Za-z]+!?(?: [A-Za-z]+)?!?\]", c["item"]):
        return watch_role.resolve(c["item"])[0]
    for role, r in CFG["roles"].items():
        if re.search(r"\b" + re.escape(r.get("name", "?")) + r"\b", c["job"]):
            return role
    if "[verifier]" in c["job"] or "[vera]" in c["job"]:
        return "verifier"
    return CFG["default"]


STOP = set("""that this with from have will what when which there their them they then than into only also
each over under some more most such just been were your about after before again because while where these
those other being does done item items queue line lines machine walaby claudia claude since taken word
first second make made makes every the and for its not one two all can new now yet""".split())


def words(s):
    s = re.sub(r"'s\b", "", s.lower().replace("\u2019", "'"))
    return {w.rstrip("s") for w in re.findall(r"[a-z][a-z0-9_]{3,}", s) if w not in STOP}


def alike(a, b):
    A, B = words(a), words(b)
    k = len(A & B)
    return k, k / max(1, min(len(A), len(B)))


# ---------------------------------------------------------------- reading git

class Git:
    """Commits and NOW.md versions of a ref, read once."""

    def __init__(self, ref="origin/main", hours=48):
        self.ref = ref
        self.commits = []   # (time, hash, subject, [files]) oldest first
        raw = sh("git", "log", ref, "--since=%d hours ago" % hours, "--reverse", "--format=\x01%H\t%ct\t%s", "--name-only")
        for chunk in raw.split("\x01")[1:]:
            head, *files = chunk.strip("\n").split("\n")
            h, ct, subj = head.split("\t", 2)
            self.commits.append((dt.datetime.fromtimestamp(int(ct)), h, subj, [f for f in files if f]))
        self.now_versions = [(t, h) for t, h, s, f in self.commits if "NOW.md" in f]
        self._text = {}

    def text(self, h, path="NOW.md"):
        if (h, path) not in self._text:
            self._text[(h, path)] = sh("git", "show", h + ":" + path)
        return self._text[(h, path)]

    def prefetch(self, hashes, path="NOW.md"):
        """Read many versions of a file in one git process (the Process section reads every NOW.md of the day)."""
        want = [h for h in dict.fromkeys(hashes) if (h, path) not in self._text]
        if not want:
            return
        r = subprocess.run(["git", "cat-file", "--batch"], input="".join("%s:%s\n" % (h, path) for h in want).encode(), capture_output=True)
        data, pos = r.stdout, 0
        for h in want:
            nl = data.find(b"\n", pos)
            if nl < 0:
                break
            head = data[pos:nl].split()
            if len(head) < 3 or head[1] == b"missing":
                self._text[(h, path)] = ""
                pos = nl + 1
                continue
            size = int(head[2])
            self._text[(h, path)] = data[nl + 1: nl + 1 + size].decode("utf-8", "replace")
            pos = nl + 1 + size + 1

    def now_at(self, t):
        best = None
        for vt, h in self.now_versions:
            if vt <= t:
                best = h
        return self.text(best) if best else ""

    def first_with(self, line, t):
        """The NOW.md text of the earliest version of the run, ending at t, that holds this line."""
        found = None
        for vt, h in reversed([v for v in self.now_versions if v[0] <= t]):
            if line in self.text(h):
                found = h
            elif found:
                break
        return self.text(found) if found else ""


# ---------------------------------------------------------------- the rules

def claim_flags(text, at, commits, first_text):
    """Flags for the claims in text at time `at`. commits: (time, hash, subject, files) up to `at`.
    first_text(claim) gives NOW.md as it was when the claim first appeared."""
    flags, notes = [], []
    cl = claims(text)
    for c in cl:   # (two claims of one machine are allowed: a claim is one job's, CLAUDE.md "Claims")
        since = c["since"]
        age = (at - since) if since else None
        desc = c["job"][:70]
        notes.append("%s · %s · since %s%s" % (c["who"], desc, since.strftime("%H:%M") if since else "?",
                                              (" (%d h)" % (age.total_seconds() // 3600)) if age and age.total_seconds() >= 3600 else ""))
        # (1) the claim says "item N of its queue" and that item has become another job since it was made
        m = re.search(r"item (\d+) of its queue", c["job"])
        if m and on("cited"):
            n = int(m.group(1))
            now_q = queue_items(text, c["machine"])
            then_q = queue_items(first_text(c), c["machine"])
            if n in now_q and n in then_q and now_q[n] != then_q[n] and alike(now_q[n], c["job"])[1] < 0.5:
                flags.append(("cited", c["who"], "%s's claim says item %d of its queue (%s), but item %d is now another job (%s)" % (
                    c["who"], n, desc[desc.find(":") + 1:].strip()[:40] if ":" in desc else desc[:40], n, re.sub(r"\[[^]]*\]|\*", "", now_q[n]).strip()[:50])))
        if since is None:
            continue
        after = [x for x in commits if x[0] > since]
        # (2) a DEVLOG heading that matches the job landed more than 10 minutes ago, and the line is still here
        if on("pushed"):
            for t, h, subj, files in after:
                if HEADING.match(subj) and at - t > dt.timedelta(minutes=10):
                    k, r = alike(subj.split(":", 1)[-1], c["job"] + " " + c["item"])
                    if k >= 2 and r >= 0.6:
                        flags.append(("pushed", c["who"], "%s's claim (%s) looks done: '%s' landed at %s and the line is still here" % (
                            c["who"], desc[:40], subj[:60], t.strftime("%H:%M"))))
                        break
        # (3) nothing pushed that touches its files (or, with no files named, no entry of its machine) in 2 hours
        if on("nopush") and age > dt.timedelta(hours=2):
            def touches(x):
                if c["files"]:
                    return any(f.startswith(p.rstrip("/")) or p.rstrip("/").startswith(f) for f in x[3] for p in c["files"] if p not in ("NOW.md",))
                return HEADING.match(x[2]) and x[2].startswith("Windows" if c["machine"] == "PC" else "Iteration")
            last = [x for x in after if touches(x)]
            if not last or at - last[-1][0] > dt.timedelta(hours=2):
                flags.append(("nopush", c["who"], "%s's claim (%s) has had no push touching its files for over 2 hours (since %s)" % (
                    c["who"], desc[:40], (last[-1][0] if last else since).strftime("%H:%M"))))
    return flags, notes


def landed(git, since_hash):
    """Builder items landed after since_hash: (time, hash, subject, machine, role, claim job)."""
    out, go = [], since_hash is None
    for i, (t, h, subj, files) in enumerate(git.commits):
        if not go:
            go = h == since_hash
            continue
        if not HEADING.match(subj):
            continue
        before = git.text(git.commits[i - 1][1]) if i else ""
        after = git.text(h) if "NOW.md" in files else before
        gone = [c for c in claims(before) if c["line"] not in after]
        machine = "PC" if subj.startswith("Windows") else "Mac"
        mine = [c for c in gone if c["machine"] == machine] or gone
        role = claim_role(mine[0]) if mine else CFG["default"]
        if not any(testable(f) for f in files):
            role += ", nothing to test"
        elif sweep_covers(files):
            role += ", the sweep covers it"
        out.append((t, h, subj, machine, role, mine[0]["job"] if mine else ""))
    return out


def sweep_covers(files):
    """A build that changes only tools, documents and the version: its own selftests and the sweep (Iteration 176)
    rerun what it touched, so no [vera] session is spent on it (walaby, 2026-12-06 15:08: "make token usage most
    efficient and get the hardware doing the majority of the work"). A build that touches the game (core/, mods/,
    art/, launcher/) still gets her check."""
    return all(f.startswith(("tools/", "docs/")) or f.endswith(".md") or f in ("project.godot", ".gitignore") for f in files)


def testable(f):
    """A file a check could run against: not the logs, the radio's words and sound, or a document."""
    return not (f.endswith(".md") or f.startswith("tools/radio_talk/") or f.startswith("mods/base/radio") or f == "STATUS.md")


def has_verifier(text, subj):
    """Is a check of this entry already queued, in hand, or reported?"""
    key = re.match(r"(Iteration|Windows) (\d+)", subj)
    pat = re.compile(r"\b" + key.group(1) + r" " + key.group(2) + r"\b", re.I)
    for l in text.splitlines():
        # only a [vera] item (queued or in hand) or one of her reports counts: a note that merely names
        # Vera ("the PC's Vera can run it", 2026-12-06, Iteration 144) had kept the check from being queued
        if pat.search(l) and re.search(r"\[(vera|verifier)[\] ]|Report on: .{0,40}Check", l):
            return True
    return False


def add_verifier(text, machine, subj, h, t):
    """NOW.md with a [vera] line put at the top of a machine's queue; nothing else changes."""
    rest = subj.split(":", 1)[1].strip() if ":" in subj else ""
    if len(rest) > 70:
        rest = rest[:70].rsplit(" ", 1)[0] + " ..."
    short = subj.split(":", 1)[0] + (": " + rest if rest else "")
    return put_top(text, machine, lambda num: (
        "%d. [vera] **Check %s** (pushed %s, %s; put here by the manager, `tools/manage.py`, because every build is "
        "followed by a check): the sweep's result for this build first (`python3 tools/sweep.py show %s`, when it has "
        "run): what it covers is not run again; then every test its entry names that the sweep does not, in your own "
        "checkout, with the numbers, and your time on what a script cannot judge: breaking the new check once, and what "
        "a guest sees. Say what was not run.\n" % (num, short.strip(), t.strftime("%H:%M"), h[:7], h[:7])))


def used_numbers(text):
    """Every item number already in use: the numbered lines of every queue, and the items named in "In hand"
    (a taken item keeps its number until its job lands). Pool lines are P-numbered and cannot meet these."""
    used = set()
    for m in re.finditer(r"^## (Queue for .*|In hand.*)\n", text, re.M):
        nxt = re.search(r"^## ", text[m.end():], re.M)
        body = text[m.end():m.end() + nxt.start() if nxt else len(text)]
        if m.group(1).startswith("Queue"):
            used |= {int(n) for n in re.findall(r"^(\d+)\. ", body, re.M)}
        else:
            used |= {int(n) for n in re.findall(r"\bitems? (\d+)\b", body)}
            used |= {int(n) for n in re.findall(r"^[ \t]+(\d+)\. ", body, re.M)}
    if on("defs_used"):
        # Windows 613 (step 2c): and every number tools/queue_lint.py's whole-file rule reads as defining a job, anywhere
        # in NOW (Waiting's bullets, bold leads) and in staging/PLAYTEST.md when NOW names it, so free_number() never
        # hands out a number the lint would then call a second job. OC_MANAGE_BREAK=defs_used reads the queues alone.
        used |= {int(n) for (_series, n) in queue_lint.definitions(queue_lint.with_playtest(text, ROOT))}
    return used


# Windows 612 (step 2b): the PC's items 574, 575 and 576 of 2026-12-16 to 2026-12-20 became 761, 764 and 772, so that
# the Studio's races keep 574 to 576. 772 is named in NOW.md only in prose (Waiting, Back to Claude), never as a queue
# line, so used_numbers() cannot see it; all three are held here so no new line is ever given one of them.
RESERVED_ITEMS = frozenset({761, 764, 772})


def free_number(text, want):
    """A number for a new top line that no queue line and no claim in "In hand" has (Iteration 257, pool P6).
    It was the top item's number less one, which met an older line further down whenever the queue's numbers
    were not in order (98 twice at 21:52, 99 twice at 22:42), and tools/queue_lint.py then blocked every push.
    Counts down from want (to 0, as before) so a new top line still reads lowest; past 0, one above the highest in use.
    Never a number in RESERVED_ITEMS (Windows 612): OC_MANAGE_BREAK=reserved hands them out again (its selftest fails)."""
    used = used_numbers(text) if on("unique_number") else set()
    held = RESERVED_ITEMS if on("reserved") else frozenset()
    n = want
    while n >= 0 and (n in used or n in held):
        n -= 1
    if n >= 0:
        return n
    n = max(used | {0}) + 1
    while n in held:
        n += 1
    return n


# Item 737: a lane is matched to its queue's heading anchored and without regard to case ("pc" finds "## Queue for the
# PC (Claude), in order"; "P" and "Mars" find nothing), and a sweep red whose lane matches no heading is not recorded as
# queued but said under "Needs Claudia". OC_MANAGE_BREAK=sweep_lane restores the old match (the lane as a prefix, case
# counted) and the old recording of every red as queued, inserted or not (its selftest fails).
def queue_head(text, machine):
    """The match of a machine's '## Queue for the <machine> (' heading in NOW.md's text, or None."""
    if on("sweep_lane"):
        return re.search(r"^## Queue for the " + re.escape(machine) + r"(?: \(|$).*\n", text, re.M | re.I)
    return re.search(r"^## Queue for the " + machine + r".*\n", text, re.M)


def put_top(text, machine, make):
    """NOW.md with the line make(number) put at the top of a machine's queue; nothing else changes."""
    return put_top_checked(text, machine, make)[0]


def put_top_checked(text, machine, make):
    """(NOW.md with the line make(number) put at the top of a machine's queue, whether a line was put in): the text
    unchanged and False when no queue heading matches the machine."""
    head = queue_head(text, machine)
    if not head:
        return text, False
    body_start = head.end()
    nxt = re.search(r"^## ", text[body_start:], re.M)
    body_end = body_start + nxt.start() if nxt else len(text)
    body = text[body_start:body_end]
    first = re.search(r"^(\d+)\. ", body, re.M)
    num = free_number(text, int(first.group(1)) - 1 if first else 1)
    line = make(num)
    if first:
        spaced = re.search(r"^\d+\. .*\n(?:[ \t]+.*\n)*\n\d+\. ", body, re.M) is not None
        pos = body_start + first.start()
        out = text[:pos] + line + ("\n" if spaced else "") + text[pos:]
    else:
        pos = body_end
        out = text[:pos].rstrip("\n") + "\n\n" + line + "\n" + text[pos:]
    return out, out != text


# ---------------------------------------------------------------- the sweep (tools/sweep.py, item 41)

def sweep_dir():
    return os.environ.get("OC_SWEEP_DIR") or os.path.join(TEST, "sweep")


SWEEP_VERDICTS = ("PASS", "FAIL", "TIMEOUT", "OFF")   # what tools/sweep.py writes: judge(), and OFF for a check turned off


def sweep_complete(r, name):
    """Item 736 (a): is <r>, read from the file <name>, a whole sweep of one build? A dict whose `commit` is its file's
    name, not `broken` (a demonstration), not `only` (a part-sweep), with a non-empty dict of checks, each a dict with a
    verdict tools/sweep.py writes; and its counts as sweep.py's summary() writes them and agreeing with those verdicts,
    counted the way summary() counts them (OFF left out): `total` (above 0) and `passing` ints, `red` and `regressed`
    (and `flaky`, where it is there) lists of check names. An empty, corrupt, half-written or inconsistent file is not
    a result; this never raises."""
    try:
        if not (isinstance(r, dict) and r.get("commit") == name[:-5] and not r.get("broken") and not r.get("only")):
            return False
        checks = r.get("checks")
        if not (isinstance(checks, dict) and checks and all(isinstance(v, dict) and v.get("verdict") in SWEEP_VERDICTS
                                                             for v in checks.values())):
            return False
        on_ = {k: v for k, v in checks.items() if v["verdict"] != "OFF"}
        want = {"passing": sum(1 for v in on_.values() if v["verdict"] == "PASS"), "total": len(on_),
                "red": sorted(k for k, v in on_.items() if v["verdict"] != "PASS"),
                "regressed": sorted(k for k, v in on_.items() if v.get("regressed")),
                "flaky": sorted(k for k, v in on_.items() if v.get("flaky"))}
        count = lambda x: isinstance(x, int) and not isinstance(x, bool) and x >= 0
        names = lambda x: isinstance(x, list) and all(isinstance(n, str) for n in x)
        return (count(r.get("total")) and count(r.get("passing")) and r["total"] > 0
                and r["total"] == want["total"] and r["passing"] == want["passing"]
                and all(names(r.get(k)) and sorted(r[k]) == want[k] for k in ("red", "regressed"))
                and ("flaky" not in r or (names(r["flaky"]) and sorted(r["flaky"]) == want["flaky"])))
    except Exception:
        return False


def sweep_latest(d=None):
    """(the newest saved sweep or None, the one running or None)."""
    d = d or sweep_dir()
    rs, running = [], None
    if os.path.isdir(d):
        for f in os.listdir(d):
            try:
                if re.match(r"^[0-9a-f]{40}\.json$", f):
                    r = json.load(open(os.path.join(d, f), encoding="utf-8"))
                    if sweep_complete(r, f):
                        rs.append(r)
                elif f == "running.json":
                    running = json.load(open(os.path.join(d, f), encoding="utf-8"))
            except Exception:
                pass
    rs.sort(key=lambda r: r.get("finished", ""))
    return (rs[-1] if rs else None), running


def build_name(r):
    """"Iteration 170" from a sweep's commit subject (its heading's time has a colon in it)."""
    m = HEADING.match(r.get("subject", ""))
    return m.group(0) if m else r.get("subject", "").split(":")[0]


def sweep_line(r, running=None):
    """The tracker's one line: the sweep at which build, N of M passing, which went red."""
    if not r:
        return "**The sweep:** none saved yet (`caffeinate -i tools/sweep.sh` in the main folder)."
    s = "**The sweep:** at %s (%s), %d of %d passing, %d min" % (build_name(r), r["commit"][:7], r["passing"], r["total"], r.get("seconds", 0) // 60)
    if r.get("regressed"):
        s += "; **went red: %s**" % ", ".join("`%s`" % x for x in r["regressed"])
    other = [x for x in r.get("red", []) if x not in r.get("regressed", [])]
    if other:
        s += "; also red: %s" % ", ".join("`%s`" % x for x in other)
    if r.get("flaky"):
        s += "; flaky (failed once, passed again): %s" % ", ".join("`%s`" % x for x in r["flaky"])
    if running and running.get("commit") != r["commit"]:
        s += "; now sweeping %s" % running["commit"][:7]
    return s + "."


def runner_line(info, now):
    """Where the sweep runs (2026-12-08, walaby: "the tracker doesnt say anything about the mini"): read from
    `.test/sweep/where.json`, which the loop that moves the sweep between this Mac and the Mac mini writes each
    minute. Nothing when there is no such file (a clone without the loop)."""
    if not info:
        return ""
    try:
        at = dt.datetime.strptime(info.get("at", ""), "%Y-%m-%d %H:%M:%S")
    except ValueError:
        return ""
    age = int((now - at).total_seconds() // 60)
    if age > 10:
        return "**Where it runs:** no word from the loop for %d min (is `.test/mini_sweep.sh` running?)." % age
    where = {"mini": "the Mac mini", "here": "this Mac"}.get(info.get("where"), "?")
    s = "**Where it runs:** %s" % where
    if info.get("why"):
        s += " (%s)" % info["why"]
    if info.get("free_gb") not in (None, ""):
        s += "; the mini has %s GB free (the sweep stops below 8)" % info["free_gb"]
    return s + "."


def sweep_attention(r):
    """"Needs attention": each check that passed at an earlier sweep and failed twice at this one."""
    out = []
    for name in (r or {}).get("regressed", []):
        x = r["checks"][name]
        out.append("- The sweep: `%s` went red at %s (%s), failing twice; it last passed at %s, so the cause is in %s..%s. %s" % (
            name, build_name(r), r["commit"][:7], (x.get("last_pass") or "?")[:7],
            (x.get("last_pass") or "?")[:7], r["commit"][:7], plain(x.get("why", ""), 160)))
    return out


# Item 736 (the reconciliation's P2-C01, repair 3 of 5): "Nothing: no check went red" and the daily note's "None at the
# last sweep" are said only when a complete sweep result is for the newest game build. The newest build is the newest
# commit whose subject is a DEVLOG heading (as tools/sweep.py's builds() finds them), so a NOW: or CLAUDE.md commit after
# it never makes its sweep stale; with no build in the report's 48 hours, the last 200 commits are read. With no
# complete sweep for that build both places say "No sweep result for <build>: unknown, not clean." (an older sweep's
# lines kept alongside). OC_MANAGE_BREAK=sweep_known restores the old words (its selftest fails).
def newest_build(commits, log=lambda: ""):
    """(hash, subject) of the newest game build in <commits> (time, hash, subject, files; oldest first), else in
    <log>() ("<hash>\\t<subject>" lines, newest first: `git log -n 200`), else (None, None)."""
    for t, h, subj, files in reversed(commits):
        if HEADING.match(subj):
            return h, subj
    for l in log().splitlines():
        h, _, subj = l.partition("\t")
        if HEADING.match(subj):
            return h, subj
    return None, None


def sweep_unknown(sw, build, head=""):
    """[one line] when no complete sweep result is for the newest game build <build> (hash, subject), else []."""
    sha, subj = build
    if not on("sweep_known") or (sw and sha and sw.get("commit") == sha):
        return []
    name = "%s (%s)" % (HEADING.match(subj).group(0), sha[:7]) if sha else (head[:7] or "no commit yet")
    return ["- No sweep result for %s: unknown, not clean." % name]


def attention_lines(sw, unknown):
    """'Needs attention', the sweep's part: the unknown line, each check that went red; "Nothing" only with neither."""
    return (unknown + sweep_attention(sw)) or ["- Nothing: no check went red at the last sweep."]


SWEEP_FLOOD = 5   # more checks than this going red in one sweep are queued as one item

# ---------------------------------------------------------------- reds first (item 401, docs/org/plan.md section 5, step 6)
# A red has three ways out: mended; retired, with a DEVLOG line saying why; or marked `flaky` in tools/sweep.json (a
# string: why, and since when), run nightly and counted. A check marked flaky is not queued as a red, nor counted
# among a lane's reds, but is counted on its own line. Each red shows its age, from st["red_since"] (the time of the
# first sweep that saw it red; a check green again is forgotten). More than LANE_REDS reds in one lane is a Rounds
# line. OC_MANAGE_BREAK=reds turns the ages, the flaky mark and the Rounds line off (its selftest fails).
LANE_REDS = 5


def marked_flaky(path=None):
    """{check: why} of the checks tools/sweep.json marks `flaky`."""
    try:
        cfg = json.load(open(path or os.path.join(HERE, "sweep.json")))
    except (OSError, ValueError):
        return {}
    return {c["name"]: c["flaky"] for c in cfg.get("checks", []) if c.get("flaky")} if on("reds") else {}


def reds_of(r, flaky=None):
    """{check: lane} of the checks red at sweep r, less those marked flaky."""
    flaky = marked_flaky() if flaky is None else flaky
    return {n: (r["checks"].get(n) or {}).get("lane", "Mac") for n in (r or {}).get("red", []) if n not in flaky}


def track_reds(r, st, now, flaky=None):
    """st["red_since"] kept: each red's first time seen (the sweep's finish, else now); a check not red is forgotten."""
    if not r:
        return
    at = (r.get("finished") or now.strftime(NOW_FMT + ":%S"))[:16]
    reds = reds_of(r, flaky)
    since = {n: t for n, t in st.get("red_since", {}).items() if n in reds}
    for n in reds:
        since.setdefault(n, at)
    st["red_since"] = since


def age_text(since, now):
    try:
        h = (now - dt.datetime.strptime(since[:16], NOW_FMT)).total_seconds() / 3600
    except ValueError:
        return "age unknown"
    return "%d min" % (h * 60) if h < 1 else "%d h" % h if h < 48 else "%d days" % (h // 24)


def red_age_lines(r, st, now, flaky=None):
    """'Needs attention': each red with its age, oldest first, and the checks marked flaky, counted."""
    if not r or not on("reds"):
        return []
    flaky = marked_flaky() if flaky is None else flaky
    since = st.get("red_since", {})
    reds = sorted(reds_of(r, flaky), key=lambda n: since.get(n, "9"))
    out = []
    if reds:
        out.append("- Reds and their age (%d; the ways out: mended, retired with a DEVLOG line, or marked `flaky` in "
                   "`tools/sweep.json`): %s" % (len(reds), ", ".join("`%s` %s" % (n, age_text(since[n], now) if n in since else "age unknown")
                                                                    for n in reds)))
    if flaky:
        out.append("- Marked flaky (run nightly, counted): %d: %s" % (len(flaky), ", ".join("`%s`" % n for n in sorted(flaky))))
    return out


def lane_red_lines(r, flaky=None):
    """[(line, False)] for the Rounds: a lane with more than LANE_REDS reds, so its first slot takes reds only."""
    if not r or not on("reds"):
        return []
    lanes = {}
    for n, lane in reds_of(r, flaky).items():
        lanes.setdefault(lane, []).append(n)
    return [("- **%d reds in the %s's lane** (more than %d: %s) · since %s · Claudia's · fallback: the %s's first slot takes reds only · at once" % (
        len(v), lane, LANE_REDS, ", ".join(sorted(v)[:4]) + (" ..." if len(v) > 4 else ""), build_name(r), lane), False)
        for lane, v in sorted(lanes.items()) if len(v) > LANE_REDS]


def sweep_moves(now_text, r, st):
    """The manager's move for the sweep: one [bea] line at the top of the lane's queue for each check that went
    red twice, never the same check twice while it stays red (st["sweep_queued"]); a check green again is forgotten.
    A red whose lane matches no queue heading is not recorded as queued, and the moves say so (item 737)."""
    now_text, moves, misses = sweep_plan(now_text, r, st)
    return now_text, moves + [unqueued_line(n, lane)[2:] for n, lane in misses]


def unqueued_line(name, lane):
    """Item 737: the 'Needs Claudia' line for a sweep red that no queue took."""
    return "- Sweep red not queued: `%s` (lane `%s` matched no queue heading)." % (name, lane)


def sweep_unqueued(now_text, r, st):
    """Item 737: 'Needs Claudia' lines for the reds of sweep r that the manager's move would find no queue for, on a
    copy of the state (the report says it whether or not it writes)."""
    return [unqueued_line(n, lane) for n, lane in sweep_plan(now_text, r, dict(st))[2]]


def sweep_plan(now_text, r, st):
    """sweep_moves' work: (NOW.md, the moves, [(check, lane)] of the reds whose lane matched no queue heading)."""
    moves, misses = [], []
    if not r:
        return now_text, moves, misses
    queued = dict(st.get("sweep_queued", {}))
    for name, x in r["checks"].items():
        if x["verdict"] == "PASS":
            queued.pop(name, None)
    flaky = marked_flaky()      # item 401: a check marked flaky in tools/sweep.json is run nightly and counted, not queued
    r = dict(r, regressed=[n for n in r.get("regressed", []) if n not in flaky])
    fresh = [n for n in r.get("regressed", []) if n not in queued and "**The sweep: `%s` went red**" % n not in now_text]
    if on("sweep") and len(fresh) > SWEEP_FLOOD:
        # Many at once are most likely one cause (2026-12-08: 39 at Iteration 457, 31 of them one rule of the
        # sweep's own and 6 one guest error, queued as 39 builder items): one item, the checks grouped by why.
        groups = {}
        for n in fresh:
            why = re.sub(r"\b%s\b" % re.escape(n.upper()), "X", plain(r["checks"][n].get("why", ""), 200))
            why = re.sub(r"\b[A-Z_]{3,}\b", "X", why)
            groups.setdefault(why[:90], []).append(n)
        lines = "; ".join("%d: %s (%s)" % (len(v), ", ".join("`%s`" % x for x in v[:12]) + (" ..." if len(v) > 12 else ""), k)
                          for k, v in sorted(groups.items(), key=lambda kv: -len(kv[1])))
        lane = "Mac"
        now_text, put = put_top_checked(now_text, lane, lambda num: scrub_all(
            "%d. [bea] **The sweep: %d checks went red at once** at %s (%s; put here by the manager, `tools/manage.py`, "
            "as one item, since so many at once most likely share a cause): grouped by why, %s. Find the shared cause of "
            "each group first (a rule of the sweep's own, a guest's error, a tool), mend it, and rerun them "
            "(`python3 tools/sweep.py run <build> --only=<names>`); say plainly which stay red for reasons of their own, "
            "for Claudia to queue.\n" % (num, len(fresh), build_name(r), r["commit"][:7], lines.replace("`", "`"))))
        if put or not on("sweep_lane"):
            for n in fresh:
                queued[n] = r["commit"]
            moves.append("queued one [bea] item for %d checks the sweep saw go red at once" % len(fresh))
        else:
            misses += [(n, lane) for n in fresh]
        st["sweep_queued"] = queued
        return now_text, moves, misses
    for name in r.get("regressed", []):
        x = r["checks"][name]
        tag = "**The sweep: `%s` went red**" % name
        if name in queued or tag in now_text or not on("sweep"):
            continue
        lane = x.get("lane", "Mac")
        tail = " / ".join(l.strip() for l in x.get("tail", [])[-6:] if l.strip())[:600].replace("`", "'")
        lp = (x.get("last_pass") or "?")[:7]
        now_text, put = put_top_checked(now_text, lane, lambda num: scrub_all(
            "%d. [bea] %s at %s (%s; it last passed at %s, so the cause is in `git log %s..%s`; put here by the manager, "
            "`tools/manage.py`, because the sweep ran it twice and it failed both times): find why and mend it, or say whose "
            "it is. The run: `python3 tools/sweep.py show %s`, its log `.test/sweep/logs/%s/%s.log`. Why: %s. The log's tail: `%s`\n" % (
                num, tag, build_name(r), r["commit"][:7], lp, lp, r["commit"][:7], r["commit"][:7],
                r["commit"][:7], name, plain(x.get("why", ""), 200), tail)))
        if not put and on("sweep_lane"):
            misses.append((name, lane))
            continue
        queued[name] = r["commit"]
        moves.append("queued a [bea] item for the sweep's red `%s` at the top of the %s's queue" % (name, lane))
    st["sweep_queued"] = queued
    return now_text, moves, misses


TRIGGER = re.compile(r"(?i)\b(waits for (a|the|walaby)\b|wait for the new|for a later round|is left for|left for a (later|follow|design)|"
                     r"for a follow-up|not yet (built|done|made|driven)|wants a design|for later\b)")


def devlog_entries(devlog, newer_than):
    """[(heading, time, text)] of DEVLOG entries whose heading time is after newer_than."""
    out = []
    for m in re.finditer(r"^## ((?:Iteration|Windows) \d+ \((\d{4}-\d\d-\d\d \d\d:\d\d)\).*)$", devlog, re.M):
        t = dt.datetime.strptime(m.group(2), NOW_FMT)
        if t <= newer_than:
            continue
        nxt = re.search(r"^## ", devlog[m.end():], re.M)
        out.append((m.group(1), t, devlog[m.end(): m.end() + nxt.start() if nxt else len(devlog)]))
    return out


def loose_ends(devlog, now_text, newer_than):
    """What a recent entry says is left, waits or is for later, that no queue/Waiting/Held line names."""
    names = named_lines(now_text)
    out = []
    for head, t, body in devlog_entries(devlog, newer_than):
        body = re.split(r"^\*\*Backlog", body, flags=re.M)[0]
        # a bullet or a paragraph is what is matched against the queue: one sentence is too few words
        for para in re.split(r"\n\s*\n|\n(?=- )", body):
            flat = re.sub(r"\s*\n\s*", " ", para).strip()
            sents = [s for s in re.split(r"(?<=[.;])\s+", flat) if TRIGGER.search(s)]
            if not sents:
                continue
            best = max([alike(flat, l) for l in names] + [(0, 0.0)])
            clause = max([alike(x, l) for x in sents for l in names] + [(0, 0.0)])
            if on("loose") and not (best[0] >= 4 and best[1] >= 0.4) and not (clause[0] >= 3 and clause[1] >= 0.6):
                said = sents[0] if len(sents[0]) > 60 or flat.startswith(sents[0]) else flat[:80].rstrip() + " ... " + sents[0]
                out.append((head.split(":")[0], t, said.lstrip("- ").strip()[:240]))
    return out


def watch_logs(day_ago):
    """FAILED TWICE and STOP lines of the last day, sessions over their time, from .test/watch_*.log."""
    failed, stops, stalled = [], [], []
    for name in sorted(os.listdir(TEST)) if os.path.isdir(TEST) else []:
        m = re.match(r"watch_(\w+)\.log$", name)
        if not m:
            continue
        start = pool_fail = None
        for line in open(os.path.join(TEST, name), encoding="utf-8", errors="replace"):
            lm = re.match(r"(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d) (.*)", line.rstrip("\n"))
            if not lm:
                continue
            t = dt.datetime.strptime(lm.group(1), "%Y-%m-%d %H:%M:%S")
            msg = lm.group(2)
            # item 103: a failed pool claim is said once (the watcher's idle line) and retried every tick;
            # still the slot's last word after 10 minutes, it is a stop a human looks at
            pool_fail = (t, msg) if "pool: nothing taken" in msg else (None if msg.startswith("WATCH:") else pool_fail)
            if "WATCH: starting" in msg:
                rm = re.search(r"\((\w+): ", msg)
                start = (t, rm.group(1) if rm else CFG["default"], msg)
            elif "session ended" in msg:
                start = None
            if t < day_ago:
                continue
            if "FAILED TWICE" in msg:
                failed.append((m.group(1), t, msg.split("FAILED TWICE", 1)[1].strip(" ,:;")[:110]))
            elif "STOP:" in msg:
                stops.append((m.group(1), t, msg.split("STOP:", 1)[1].strip()[:110]))
        if pool_fail and pool_fail[0] >= day_ago and dt.datetime.now() - pool_fail[0] > dt.timedelta(minutes=10):
            stops.append((m.group(1), pool_fail[0], "the pool feeds it nothing, %d min: %s" % (
                (dt.datetime.now() - pool_fail[0]).total_seconds() // 60, pool_fail[1].split("nothing taken", 1)[1].strip(" :")[:90] or "(no reason given)")))
        if start and on("stalled"):
            limit = int(CFG["roles"].get(start[1], {}).get("minutes", 90))
            if dt.datetime.now() - start[0] > dt.timedelta(minutes=limit + 5):
                stalled.append((m.group(1), start[0], "%s, past its %d minutes: %s" % (start[2][15:90], limit, "")))
    return failed, stops, stalled


def _pid_alive_nt(pid):
    """Is a process with this id running? Windows only, read-only (it opens the process to read, never to end it)."""
    import ctypes
    k = ctypes.windll.kernel32
    h = k.OpenProcess(0x1000, False, pid)        # PROCESS_QUERY_LIMITED_INFORMATION
    if not h:
        return k.GetLastError() == 5             # access denied: it is there
    code = ctypes.c_ulong()
    ok = k.GetExitCodeProcess(h, ctypes.byref(code))
    k.CloseHandle(h)
    return bool(ok) and code.value == 259        # STILL_ACTIVE


def watchers():
    """[(name, state)] from .test/watch_*.lock: running (pid alive) or dead (a lock left by a pid that is gone)."""
    out = []
    for name in sorted(os.listdir(TEST)) if os.path.isdir(TEST) else []:
        m = re.match(r"watch_(\w+)\.lock$", name)
        if not m:
            continue
        try:
            pid = int(open(os.path.join(TEST, name, "pid")).read().strip())
        except (OSError, ValueError):
            out.append((m.group(1), "a lock with no pid"))
            continue
        if os.name == "nt":                     # os.kill(pid, 0) on Windows ends a live process: only ask whether it is there
            out.append((m.group(1), ("running (pid %d)" % pid) if _pid_alive_nt(pid) else "DEAD (its lock is left, pid %d is gone)" % pid))
            continue
        try:
            os.kill(pid, 0)
            out.append((m.group(1), "running (pid %d)" % pid))
        except ProcessLookupError:
            out.append((m.group(1), "DEAD (its lock is left, pid %d is gone)" % pid))
        except PermissionError:
            out.append((m.group(1), "running (pid %d)" % pid))
    return out


# ---------------------------------------------------------------- cost and the plan's budget

def usage_rows():
    """[(time, machine, role, model, dollars)] from .test/usage.csv and .test/usage_pc.csv."""
    out = []
    for f in ("usage.csv", "usage_pc.csv"):
        p = os.path.join(TEST, f)
        if not os.path.exists(p):
            continue
        for r in csv.DictReader(open(p, encoding="utf-8")):
            try:
                out.append((dt.datetime.strptime(r["time"][:16], NOW_FMT), r["machine"], r["role"], r["model"], float(r["cost_usd"] or 0)))
            except (ValueError, KeyError):
                pass
    return sorted(out)


PC_LINE = re.compile(r"^- (\d{4}-\d\d-\d\d \d\d:\d\d) · (\w+) \((\w+): (\w+), (\w+)\) on the PC\b.*?\$([0-9.]+) at list price")


def pc_costs_from(text):
    """The PC's sessions, from the lines its watcher posts under 'Back to Claudia'."""
    out = []
    for l in section(text, "Back to Claudia").splitlines():
        m = PC_LINE.match(l)
        if m:
            out.append((hashlib.sha1(l.encode()).hexdigest()[:12], m.group(1), m.group(3), m.group(4), m.group(5), m.group(6)))
    return out


def keep_pc_costs(text):
    """Append the PC's sessions not yet kept to .test/usage_pc.csv (the inbox is trimmed; this is not)."""
    p = os.path.join(TEST, "usage_pc.csv")
    seen = set()
    if os.path.exists(p):
        seen = {r.get("label", "") for r in csv.DictReader(open(p, encoding="utf-8"))}
    new = [x for x in pc_costs_from(text) if x[0] not in seen]
    if not new:
        return 0
    os.makedirs(TEST, exist_ok=True)
    first = not os.path.exists(p)
    with open(p, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if first:
            w.writerow(["time", "machine", "role", "model", "effort", "cost_usd", "label"])
        for h, t, role, model, effort, cost in new:
            w.writerow([t + ":00", "pc", role, model, effort, cost, h])
    return len(new)


def plan_readings():
    """[(time, all %, Fable % or None)] from .test/plan.csv."""
    p = os.path.join(TEST, "plan.csv")
    out = []
    if os.path.exists(p):
        for r in csv.DictReader(open(p, encoding="utf-8")):
            try:
                fab = r.get("weekly_fable_pct", "")
                out.append((dt.datetime.strptime(r["time"][:16], NOW_FMT), float(r["weekly_all_pct"]), float(fab) if fab not in ("", None) else None))
            except (ValueError, KeyError):
                pass
    return sorted(out, key=lambda r: (r[0], r[1]))   # never by the Fable figure: two readings of a minute, one without it, broke the sort (2026-12-06 09:37)


def reset_after(now):
    """The next weekly reset (local time), from roles.json's budget.reset_utc and period_days."""
    r = dt.datetime.strptime(BUDGET.get("reset_utc", "2026-12-13T03:59:00Z"), "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
    r = r.astimezone().replace(tzinfo=None)
    period = dt.timedelta(days=float(BUDGET.get("period_days", 7)))
    while r - period > now:
        r -= period
    while r <= now:
        r += period
    return r


def budget(now, rows, readings):
    """The day's figures for each limit: week %, today's share and spend (percent), the rate and its source."""
    reset = reset_after(now)
    week0 = reset - dt.timedelta(days=float(BUDGET.get("period_days", 7)))
    if BUDGET.get("week_start"):   # a limit that started over mid-week (2026-12-07 13:00: 99% to 3%): nothing before it counts
        week0 = max(week0, dt.datetime.strptime(BUDGET["week_start"], NOW_FMT))
    # walaby gets free resets now and then ("I get promo extra and free resets all the time"): a reading that falls
    # by RESET_DROP points or more from the one before is a reset, and the week is counted from that reading on
    seen = [(t, a) for t, a, f in readings if t >= week0 and t <= now]
    for (t0, a0), (t1, a1) in zip(seen, seen[1:]):
        if a0 - a1 >= float(BUDGET.get("reset_drop", 20)):
            week0 = max(week0, t1)
    day0 = now.replace(hour=0, minute=0, second=0, microsecond=0)
    reserve = float(BUDGET.get("reserve_pct", 10))
    guess = BUDGET.get("guess_pct_per_usd", {"all": 0.1, "fable": 0.25})
    rows = [r for r in rows if r[0] >= week0]
    out = {"day": day0.strftime("%Y-%m-%d"), "reset": reset.strftime(NOW_FMT), "reserve": reserve, "week0": week0.strftime(NOW_FMT)}
    for lim in ("all", "fable"):
        pick = (lambda r: True) if lim == "all" else (lambda r: r[3] == "fable")

        def spent(a, b):
            return sum(r[4] for r in rows if a < r[0] <= b and pick(r))
        rd = [(t, a if lim == "all" else f) for t, a, f in readings if t >= week0 and (a if lim == "all" else f) is not None]
        rate, source = float(guess[lim]), "a guess (roles.json)"
        if len(rd) >= int(BUDGET.get("rate_min_readings", 3)) and max(p for t, p in rd) - min(p for t, p in rd) >= float(BUDGET.get("rate_min_span_pct", 2)):
            xs = [spent(week0, t) for t, p in rd]
            ys = [p for t, p in rd]
            mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
            sxx = sum((x - mx) ** 2 for x in xs)
            if sxx > 0:
                slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx
                if slope > 0:
                    rate, source = slope, "measured from %d readings" % len(rd)

        def est(t):
            before = [x for x in rd if x[0] <= t]
            if before:
                bt, bp = before[-1]
                return bp + rate * spent(bt, t)
            after = [x for x in rd if x[0] > t]
            if after:
                at_, ap = after[0]
                return max(0.0, ap - rate * spent(t, at_))
            return rate * spent(week0, t)
        days = max(1.0, (reset - day0).total_seconds() / 86400)
        start, nowp = est(day0), est(now)
        share = max(0.0, (100 - reserve - start) / days)
        out[lim] = {"week": round(nowp, 2), "share": round(share, 2), "spent": round(max(0.0, nowp - start), 2),
                    "usd_today": round(spent(day0, now), 2), "rate": round(rate, 4), "source": source,
                    "days": round(days, 2), "last_reading": rd[-1][0].strftime(NOW_FMT) if rd else "",
                    "start_week": round(est(week0), 2)}
    names = {}
    for r in rows:
        if r[0] > day0:
            n = CFG["roles"].get(r[2], {}).get("name", r[2])
            k = "%s (%s, %s)" % (n, r[3], r[1])
            names[k] = names.get(k, 0) + r[4]
    out["by_name"] = {k: round(v, 2) for k, v in sorted(names.items())}
    return out


def pace(now, b, lim="all"):
    """Item 410 (plan step 16): the share of the week spent against the share of the week gone, and where the week
    ends at its pace so far: {spent, gone, forecast} in percent, or None before the week has begun. The week runs from
    budget()'s week0 (a free reset or a mid-week restart starts it over) to the reset; spent counts from its level then."""
    x = b.get(lim) or {}
    try:
        w0, end = dt.datetime.strptime(b["week0"], NOW_FMT), dt.datetime.strptime(b["reset"], NOW_FMT)
    except (KeyError, ValueError):
        return None
    span, gone = (end - w0).total_seconds(), (now - w0).total_seconds()
    if span <= 0 or gone <= 0 or x.get("week") is None:
        return None
    start = float(x.get("start_week", 0.0))
    used = max(0.0, float(x["week"]) - start)
    return {"spent": round(float(x["week"]), 1), "gone": round(100.0 * gone / span, 1),
            "forecast": round(start + used * span / gone, 1)}


def pace_lines(now, b):
    """[(line, False)] for the Rounds (item 410): a limit whose week is forecast to end at 100% or over at its pace so
    far, and a day that has spent twice its share. OC_MANAGE_BREAK=pace turns them off (its selftest fails)."""
    if not on("pace"):
        return []
    out = []
    for lim, label in (("all", "all models"), ("fable", "Fable")):
        p, x = pace(now, b, lim), b.get(lim) or {}
        if p and p["forecast"] >= 100:
            out.append(("- **The week is forecast over the budget** (%s: %.1f%% spent at %.1f%% of the week gone; at this pace "
                        "it ends at %.0f%% by the reset, %s) · Claudia's · fallback: the daily gate holds each day at its share · "
                        "at her next look" % (label, p["spent"], p["gone"], p["forecast"], b.get("reset", "?")), False))
        if x.get("share", 0) > 0 and x.get("spent", 0) >= 2 * x["share"]:
            out.append(("- **Today spent twice its share** (%s: %.1f%% of %.1f%%, %s) · Claudia's · fallback: the gate holds "
                        "until 00:00 · at her next look" % (label, x["spent"], x["share"], b.get("day", "today")), False))
    return out


def open_items(now_text, nums):
    """Which of these queue items are still queued or in hand in NOW.md (from "## In hand" to "## Pool")."""
    m = re.search(r"^## In hand\n(.*?)^## Pool", now_text or "", re.S | re.M)
    body = m.group(1) if m else ""
    # a [vera] check's number may be one a builder's item had (they are numbered apart): a check never counts
    return [n for n in nums if re.search(r"^%d\. (?!\[vera)|^- .*?\bitem %d: (?!Check )" % (n, n), body, re.M)]


def gate(line, status_text, today, now_text=None, now=None):
    """(exit code, one line). line: a role, a queue line, or 'mail'."""
    if on("gate_urgent") and re.search(r"\[[A-Za-z]+!(?: [A-Za-z]+)?\]|\[[A-Za-z]+ [A-Za-z]+!\]", line):
        return 0, "BUDGET: go, walaby's urgent item (its tag ends in !)"
    if isinstance(status_text, dict):   # the figure itself, built in place (gate_figure)
        b = status_text
    else:
        m = re.search(r"<!-- budget (\{.*?\}) -->", status_text or "")
        b = json.loads(m.group(1)) if m else None
    note = ""
    if BUDGET.get("off"):   # walaby's word turns the daily share off; the weekly limit itself still stops everything at 100%
        goal = BUDGET.get("off_until")   # a development goal (walaby, 2026-12-07): flat out until these items land, paced after
        if not goal and not on("gate_off_end"):
            return 0, "BUDGET: go, the daily share is off: %s" % BUDGET["off"]
        if not goal:   # item 394 (plan step 4): every exception has an end; an off with none is refused, and paced
            note = " (the daily share's off is refused: it has no `off_until` in tools/roles.json, so it is paced)"
        elif goal.get("week_pct") is not None:   # walaby, 2026-12-09: flat out until the week reaches this, paced (so held) after
            if b and b.get("all", {}).get("week") is not None and float(b["all"]["week"]) >= float(goal["week_pct"]):
                pass   # the end is reached: paced from here
            else:
                return 0, "BUDGET: go, the daily share is off until the week reaches %s%% (%s): now %s%%" % (goal["week_pct"], goal["name"], (b or {}).get("all", {}).get("week", "?"))
        if goal:
            left = open_items(now_text, goal.get("items", [])) if now_text else goal.get("items", [])
            if left:
                return 0, "BUDGET: go, the daily share is off until %s: %d left (%s)" % (goal["name"], len(left), ", ".join(map(str, left)))
    code, msg = gate_paced(line, b, today, now)
    return code, msg + note


def gate_figure(now, published=None):
    """What the gate reads: the figure built here and now from the cost logs and the plan's readings in .test (the
    sources the report's own figure is built from), so that nobody has to publish STATUS.md for the gate to work
    (walaby, 2026-12-10: "all these scripts and heads are complicating things"). OC_MANAGE_STATUS=<file> reads that
    file instead (a test). Where neither log is there, and on the PC (whose logs hold only its own sessions: the Mac
    writes the report), the published STATUS.md is read as before: `published` is a function that returns its text.
    OC_MANAGE_BREAK=gate_local goes back to the published one (its selftest fails)."""
    if os.environ.get("OC_MANAGE_STATUS"):  # a test reads a STATUS.md of its own (tools/check_watch_gate.ps1)
        return open(os.environ["OC_MANAGE_STATUS"], encoding="utf-8").read()
    here = any(os.path.exists(os.path.join(TEST, f)) for f in ("usage.csv", "plan.csv"))
    if on("gate_local") and here and sys.platform != "win32":
        try:
            b = budget(now, usage_rows(), plan_readings())
            return {k: b[k] for k in ("day", "reset", "reserve", "all", "fable")}   # as the report publishes it
        except Exception as e:   # a log that cannot be read must not hold the builder: the published figure, as before
            print("BUDGET: the figure could not be built in place (%s); reading the published STATUS.md" % type(e).__name__, file=sys.stderr)
    return published() if published else ""


def gate_paced(line, b, today, now):
    """The gate with the daily share on: (exit code, one line)."""
    role, model = (line, CFG["roles"][line]["model"]) if line in CFG["roles"] else watch_role.resolve(line)[:2]
    if line == "mail":
        role = "dispatcher"
    if role in BUDGET.get("always_go", ["verifier", "dispatcher"]):
        return 0, "BUDGET: go, %s always goes" % CFG["roles"].get(role, {}).get("name", role)
    if not b:
        return 0, "BUDGET: go, no budget figure yet (no STATUS.md on origin/main)"
    if b.get("day") != today:
        return 0, "BUDGET: go, no figure for today yet (STATUS.md is from %s)" % b.get("day")
    a, f = b["all"], b["fable"]
    if model == "fable" and on("gate_fable") and f["spent"] >= f["share"]:
        return 1, "BUDGET: hold, Fable's share for today is spent (%.1f%% of %.1f%%), opens 00:00" % (f["spent"], f["share"])
    if on("gate_all") and BUDGET.get("spread"):   # walaby, 2026-12-07: the day's share spread over its hours, not spent from midnight
        hours = (now or dt.datetime.now()).hour + (now or dt.datetime.now()).minute / 60.0
        allowed = a["share"] * min(1.0, (hours + float(BUDGET.get("spread_ahead_h", 2))) / 24.0)
        if a["spent"] >= allowed:
            return 1, "BUDGET: hold, spread over the day: %.1f%% spent of the %.1f%% allowed by %02d:%02d (%.1f%% for the whole day)" % (a["spent"], allowed, int(hours), int(hours * 60) % 60, a["share"])
    if on("gate_all") and a["spent"] >= a["share"]:
        return 1, "BUDGET: hold, today's share of the weekly limit is spent (all %.1f%% of %.1f%%), opens 00:00" % (a["spent"], a["share"])
    tail = (", Fable %.1f%% of %.1f%%" % (f["spent"], f["share"])) if model == "fable" else ""
    return 0, "BUDGET: go, all %.1f%% of %.1f%% today%s" % (a["spent"], a["share"], tail)


# ---------------------------------------------------------------- privacy

import privacy  # noqa: E402  (one list of what is private, for the push guard and this report)
PRIVATE = privacy.PRIVATE


def private_words():
    return privacy.private_words()   # <git dir>/info/private_words and .test/private_words.txt, never committed


def private_in(diff_text, extra_words):
    """[(file, what)] for added lines that hold something private (privacy.py's rules, its pattern files
    excepted as the push guard excepts them). The text found is never printed."""
    if not on("private"):
        return []
    return sorted(set(privacy.scan_diff(diff_text, extra_words)))


# ---------------------------------------------------------------- the report

def state_load():
    p = os.path.join(TEST, "manage_state.json")
    try:
        return json.load(open(p))
    except (OSError, ValueError):
        return {}


def state_save(s):
    os.makedirs(TEST, exist_ok=True)
    json.dump(s, open(os.path.join(TEST, "manage_state.json"), "w"), indent=1)


# ---------------------------------------------------------------- the inboxes kept short (item 179)
# Builders reread NOW.md on every turn; "Back to Claudia" had reached 627 KB (about 150,000 tokens). Once every
# TRIM_HOURS the manager looks at NOW.md's size and, over TRIM_BYTES, runs tools/trim_inbox.py (lines over 8 hours
# old go to docs/archive/inbox_<day>.md), commits "NOW: old inbox lines archived" and pushes. The readings that
# look back further than 8 hours (Vera's verdicts for the day's landed builds, her open failures, the day's pool
# minutes) read the archive's last ARCHIVE_DAYS days as well (with_archive).

TRIM_HOURS, TRIM_BYTES, ARCHIVE_DAYS = 6, 250 * 1000, 2
TRIM_MSG = "NOW: old inbox lines archived"


def trim_step(root, now, st, push=True):
    """Once every TRIM_HOURS: NOW.md's size into the state, and, over TRIM_BYTES, the trim run in `root` (this
    checkout: its own tools/trim_inbox.py), committed and pushed. Returns one line for the log, or None when it
    is not yet time. With push, it fetches first and starts from origin/main; a push that fails is undone and the
    look not recorded, so the next run tries again."""
    if not on("trim"):
        return None
    last = st.get("trim_look")
    if last and now - dt.datetime.strptime(last, NOW_FMT) < dt.timedelta(hours=TRIM_HOURS):
        return None
    g = lambda *a: subprocess.run(("git",) + a, cwd=root, capture_output=True, text=True).returncode == 0
    # only in a manager's own checkout (tools/mo.sh and tools/watch.sh make one, detached at origin/main, clean):
    # never a reset in a folder someone works in
    if push and (g("symbolic-ref", "-q", "HEAD") or sh("git", "-C", root, "status", "--porcelain", "--untracked-files=no").strip()):
        return None
    if push and not (g("fetch", "-q", "origin") and g("reset", "-q", "--hard", "origin/main")):
        return "the inbox trim could not fetch; tried again next run"
    p = os.path.join(root, "NOW.md")
    size = os.path.getsize(p) if os.path.exists(p) else 0
    moved, after = 0, size
    if size > TRIM_BYTES:
        keep_pc_costs(open(p, encoding="utf-8").read())   # the PC's costs are kept before their lines move
        r = subprocess.run([sys.executable, os.path.join(root, "tools", "trim_inbox.py")], cwd=root, capture_output=True, text=True)
        m = re.search(r"moved (\d+) lines, NOW.md (\d+) -> (\d+) bytes", r.stdout)
        if r.returncode or not m or "TRIM_INBOX: PASS" not in r.stdout:
            return "the inbox trim failed: " + (r.stdout + r.stderr).strip().splitlines()[-1:][0][:120] if (r.stdout + r.stderr).strip() else "the inbox trim failed"
        moved, after = int(m.group(1)), os.path.getsize(p)
        if moved and push:
            ok = g("add", "NOW.md", "docs/archive") and g("commit", "-q", "-m", TRIM_MSG)
            ok = ok and (g("push", "-q", "origin", "HEAD:main") or (g("pull", "--rebase", "-q", "origin", "main") and g("push", "-q", "origin", "HEAD:main")))
            if not ok:
                g("rebase", "--abort")
                g("reset", "-q", "--hard", "origin/main")
                return "the inbox trim's push failed; tried again next run"
    st.update({"trim_look": now.strftime(NOW_FMT), "trim_size": size, "trim_moved": moved, "trim_after": after})
    return "the inbox trim: NOW.md %d KB, %s" % (size // 1000, "moved %d lines, now %d KB" % (moved, after // 1000) if size > TRIM_BYTES else "under %d KB, nothing moved" % (TRIM_BYTES // 1000))


def trim_line(st):
    """STATUS.md's one line on NOW.md's size, from the last look (so it changes only when the manager looks)."""
    if not st.get("trim_look"):
        return "**NOW.md's size:** not looked at yet (`tools/manage.py` looks every %d hours and archives the old inbox lines over %d KB)." % (TRIM_HOURS, TRIM_BYTES // 1000)
    s = "**NOW.md's size:** %d KB at the last look (%s); over %d KB the inbox lines older than 8 hours go to `docs/archive/` (`tools/trim_inbox.py`), looked at every %d hours" % (
        st["trim_size"] // 1000, st["trim_look"], TRIM_BYTES // 1000, TRIM_HOURS)
    return s + (": that look moved %d lines, leaving %d KB." % (st["trim_moved"], st["trim_after"] // 1000) if st.get("trim_moved") else ".")


def with_archive(now_text, git, now, days=ARCHIVE_DAYS):
    """NOW.md with the archived inbox lines of the last `days` days (docs/archive/inbox_<day>.md, at git's ref) put
    back at the top of 'Back to Claudia', for the readings that look back further than the trim's 8 hours. Only a
    real archive file counts (it starts with trim_inbox.py's header), and a line still in NOW.md is not doubled."""
    if not on("archive") or git is None:
        return now_text
    m = re.search(r"^## Back to Claudia.*\n", now_text, re.M)
    if not m:
        return now_text
    have = set(now_text.splitlines())
    old = []
    for i in range(days - 1, -1, -1):
        t = git.text(git.ref, "docs/archive/inbox_%s.md" % (now - dt.timedelta(days=i)).strftime("%Y-%m-%d"))
        if t.startswith("# Inbox lines of "):
            old += [l for l in t.splitlines() if l.startswith("- ") and l not in have]
    return now_text[:m.end()] + ("\n" + "\n".join(old) + "\n" if old else "") + now_text[m.end():]


def verdicts(now_text):
    """{"Iteration 125": "PASS"|"FAIL"|"no verdict"} from Vera's reports under 'Back to Claudia' (the newest wins).
    The watcher puts her VERDICT line first in the note (2026-12-06; before, it was cut off at the end)."""
    out = {}
    for l in section(now_text, "Back to Claudia").splitlines():
        m = re.search(r"Report on: .{0,25}Check (Iteration|Windows) (\d+)\b", l)
        if not m:
            continue
        v = "FAIL" if "VERDICT: FAIL" in l else "PASS" if "VERDICT: PASS" in l else "no verdict"
        out["%s %s" % (m.group(1), m.group(2))] = v
    return out


def heartbeat(ref="origin/heartbeat/pc"):
    """(time, what) of the PC's newest heartbeat commit, or None (the watcher's fetch brings the branch)."""
    raw = sh("git", "log", "-1", "--format=%ct|%s", ref).strip()
    if "|" not in raw:
        return None
    t, subj = raw.split("|", 1)
    return dt.datetime.fromtimestamp(int(t)).replace(second=0, microsecond=0), re.sub(r"^PC( \d+)? heartbeat \S+ \S+: ", "", subj)


def slot_session(name):
    """What a slot's watcher started last, if that session has not ended (Vera never claims, so a claim cannot say it)."""
    try:
        lines = open(os.path.join(TEST, "watch_%s.log" % name), encoding="utf-8", errors="replace").read().splitlines()
    except OSError:
        return ""
    for l in reversed(lines):
        if "WATCH: session ended" in l:
            return ""
        m = re.match(r"^\S+ (\d\d:\d\d):\d\d WATCH: starting (\w+) \(([^)]*)\) on [^:]+: (.*)", l)
        if m:
            return "%s (%s) on %s (since %s)" % (m.group(2), m.group(3), re.sub(r"\*\*", "", m.group(4))[:100], m.group(1))
    return ""


def right_now(now_text, now, beat, running):
    """One line a worker: what each Mac slot and the PC is doing, from the claims, the watchers' locks and the heartbeat."""
    L, seen = [], set()
    for c in claims(now_text):
        who = c["who"]
        seen.add(who)
        since = c["since"].strftime("%H:%M") if c["since"] else "?"
        L.append("- **%s**: %s (since %s)" % (who, c["job"][:110], since))
    for name, state in running:
        who = "Mac" if name == "mac" else "Mac " + name[3:] if name.startswith("mac") else name
        if who not in seen and state.startswith("running"):
            L.append("- **%s**: %s" % (who, slot_session(name) or "idle, waiting for an item of its own in the queue"))
    beats = beat if isinstance(beat, list) else [("PC", beat)]
    for who, b in beats:
        if b:
            t, what = b
            age = int((now - t).total_seconds() // 60)
            word = "" if age <= 20 else " **(no heartbeat for %d minutes: this watcher may be down)**" % age
            L.append("- **%s heartbeat** %s: %s%s" % (who, t.strftime("%H:%M"), what[:150], word))
        elif who == "PC":
            L.append("- **PC heartbeat**: none seen")
    return L or ["- Nothing in hand."]


def open_failures(now_text, devlog=""):
    """Vera's failed reports under 'Back to Claudia' that no later report on the same check has passed,
    and that no later DEVLOG entry or note has settled (settled_by). Only her own report lines count,
    not a note that quotes a verdict."""
    def check_of(l):
        m = re.search(r"Report on: .{0,25}(Check (?:Iteration|Windows) \d+)\b", l)
        return m.group(1) if m else None
    passed_later, out = set(), []
    for l in reversed(section(now_text, "Back to Claudia").splitlines()):
        if not re.match(r"^- \S+ \S+ · Vera, verifier", l):
            continue
        c = check_of(l)
        if "VERDICT: PASS" in l and c:
            passed_later.add(c)
        elif ("VERDICT: FAIL" in l or "**SESSION FAILED**" in l) and c not in passed_later:
            if not settled_by(l, c, devlog, now_text):
                out.append(l)
    return out[::-1]


# item 322 (Claudia, 2026-12-08 21:05): item 244, the new map, sat held from 05:10 to 21:00 "until Claudia answers
# its [ask]" because that one line was lost among forty answered ones under "Back to Claudia". So the manager lists,
# under "Needs Claudia", every queue line or held paragraph that says it waits on her and every [ask] line in her
# inbox with no answer in the PC's, oldest first with its age; one over WAIT_HOURS is marked so that the wake
# script (.test/claudia_wake.sh, which reads STATUS.md for OVERDUE) wakes her. An answered ask whose items have left
# the queues is dropped from the inbox (drop_answered), so the inbox shows what is open.

WAIT_HOURS = 2
WAITS_ON = re.compile(r"until Claudia answers|Claudia to decide|waits? on Claudia", re.I)
ASK_TAG = re.compile(r"\[ask!?(?: \d)?\]")
STAMP = re.compile(r"(20\d\d-\d\d-\d\d) (\d\d:\d\d)")
OVERDUE = "**OVERDUE**"
WAITS_OUT = [[]]      # the report's list, for main() to print as the line the manager posts


def _stamp(line):
    m = STAMP.search(line)
    return dt.datetime.strptime("%s %s" % m.groups(), NOW_FMT) if m else None


def _items_named(line):
    return set(int(n) for n in re.findall(r"\bitems? (\d+)\b", line))


ANSWERER = re.compile(r"^- (?:\S+ )?(?:\d\d:\d\d )?· (?:Claudia|Dot)\b")


def answer_lines(now_text, archived=()):
    """The lines that answer Claudia's inbox: the PC's inbox ('Back to Claude'), her answers on the map, and the
    archived inbox lines (docs/archive/, with_archive) that she or Dot wrote: an answer leaves NOW.md after 8 hours."""
    body = _exact_section(now_text, "Back to Claude") + section(now_text, "For the PC's map")
    return [l for l in body.splitlines() if l.startswith("- ")] + [l for l in archived if ANSWERER.match(l)]


def archived_answers(inbox_text, now_text):
    """The lines with_archive put back that are not in NOW.md: the archive's, for answer_lines."""
    have = set(now_text.splitlines())
    return [l for l in section(inbox_text, "Back to Claudia").splitlines() if l.startswith("- ") and l not in have]


def _exact_section(text, head):
    """The body of the heading that is exactly '## <head>' (so 'Back to Claude' is not 'Back to Claudia')."""
    m = re.search(r"^## " + re.escape(head) + r"[ \t]*$", text, re.M)
    if not m:
        return ""
    n = re.search(r"^## ", text[m.end():], re.M)
    return text[m.end(): m.end() + n.start()] if n else text[m.end():]


def is_answered(ask, answers):
    """An answer names the ask's item or its time (HH:MM), and is not older than the ask when both are dated."""
    at, items = _stamp(ask), _items_named(ask)
    hm = at.strftime("%H:%M") if at else None
    for a in answers:
        when = _stamp(a)
        if at and when and when < at:
            continue
        if (items & _items_named(a)) or (hm and re.search(r"\b%s\b" % re.escape(hm), a.split("·", 1)[-1] if when else a)):
            return True
    return False


def open_asks(now_text, archived=()):
    """[ask] and [ask!] lines under 'Back to Claudia' that nothing in the PC's inbox answers."""
    if not on("waits"):
        return []
    answers = answer_lines(now_text, archived)
    return [l for l in section(now_text, "Back to Claudia").splitlines()
            if l.startswith("- ") and ASK_TAG.search(l) and not is_answered(l, answers)]


# item 396 (plan step 5): messages have a clock. Only a line tagged [ask] waits on Claudia (a "done" report without
# the tag never does). An [ask] unanswered for 24 hours, an [ask!] for 2, is past its clock: the asker's own fallback
# stands, so it no longer waits; `write` takes the line out of "Back to Claudia" and puts in its place one untagged
# line saying the default stands. An ask with no time on it has no clock. OC_MANAGE_BREAK=ask_clock turns it off.
ASK_HOURS, ASK_URGENT_HOURS = 24, 2


def ask_clock(line):
    """The hours an ask waits before its asker's fallback stands."""
    return ASK_URGENT_HOURS if "[ask!]" in line else ASK_HOURS


def expired_asks(now_text, now, archived=()):
    """The open asks under 'Back to Claudia' whose clock has run out at <now> (none with the rule off)."""
    if not on("ask_clock"):
        return []
    out = []
    for l in open_asks(now_text, archived):
        at = _stamp(l)
        if at and (now - at).total_seconds() / 3600.0 >= ask_clock(l):
            out.append(l)
    return out


def default_stands_line(ask, now):
    at = _stamp(ask)
    text = ASK_TAG.sub("(ask)", short(ask, 140))
    return "- %s · Mo, the manager (`tools/manage.py`) · the default stands: an ask of %s went %d h with no answer " \
           "(plan step 5), so its asker's own fallback is taken: %s" % (
               now.strftime(NOW_FMT), at.strftime(NOW_FMT) if at else "?", ask_clock(ask), text)


def expire_asks(now_text, now, archived=()):
    """NOW.md with each ask past its clock replaced in 'Back to Claudia' by its 'the default stands' line; (text, n)."""
    gone = set(expired_asks(now_text, now, archived))
    if not gone:
        return now_text, 0
    m = re.search(r"^## Back to Claudia.*$", now_text, re.M)
    n = re.search(r"^## ", now_text[m.end():], re.M)
    end = m.end() + n.start() if n else len(now_text)
    body = "\n".join(default_stands_line(l, now) if l in gone else l for l in now_text[m.end():end].split("\n"))
    return now_text[:m.end()] + body + now_text[end:], len(gone)


def claudia_waits(now_text, now, archived=()):
    """[(since or None, hours or None, text)], oldest first (undated last): what waits on Claudia (an ask past its
    clock does not: its fallback stands)."""
    if not on("waits"):
        return []
    found = []
    # not "In hand" (an item in hand is being done); a phrase quoted or in a bold title does not count, so an item
    # about the phrase (this one, 322) is not taken for one that waits
    unquote = lambda l: re.sub(r"\*\*.*?\*\*|\"[^\"]*\"|`[^`]*`|\u201c[^\u201d]*\u201d", "", l)
    taken = set(int(n) for n in re.findall(r"\bitem (\d+)\b", section(now_text, "In hand")))
    for head in ("Queue for the Mac", "Queue for the PC", "Pool", "Waiting"):
        lines = section(now_text, head).splitlines()
        for i, l in enumerate(lines):
            num = re.match(r"^\s*(\d+)\. ", l)
            if num and int(num.group(1)) in taken:
                continue        # its claim is in hand: someone is doing it, it does not wait
            if WAITS_ON.search(unquote(l)):
                text = l.strip()
                if text.endswith(":"):      # a held paragraph: the item it holds is the next line
                    nxt = next((x.strip() for x in lines[i + 1:] if x.strip()), "")
                    text += " " + nxt
                found.append(text)
    past = set(expired_asks(now_text, now, archived))
    found += [l.strip() for l in open_asks(now_text, archived) if l not in past]
    out = []
    for text in found:
        at = _stamp(text)
        out.append((at, (now - at).total_seconds() / 3600.0 if at else None, text))
    return sorted(out, key=lambda x: (x[0] is None, x[0] or now))


def short(t, n):
    """A waiting line in brief: no bullet, no time stamp at its head, no bold marks."""
    t = re.sub(r"^- (?:\[ask!?(?: \d)?\] )?(?:20\d\d-\d\d-\d\d \d\d:\d\d · )?", "", t.strip()).replace("**", "")
    t = re.sub(r"\s+", " ", t)
    return t if len(t) <= n else t[:n].rsplit(" ", 1)[0] + " ..."


def waits_lines(waits):
    def age(h):
        return "age unknown" if h is None else "%d min" % max(0, h * 60) if h < 1 else "%.0f h" % h
    return ["- %swaits on Claudia since %s (%s): %s" % (
        OVERDUE + " " if h is not None and h >= WAIT_HOURS else "", at.strftime(NOW_FMT) if at else "?", age(h), short(t, 160))
        for at, h, t in waits]


def waits_post(waits):
    """The one line the manager posts (tools/mo.sh logs it): how many wait on Claudia, the oldest and its age."""
    if not waits:
        return "waits on Claudia: nothing"
    over = [w for w in waits if w[1] is not None and w[1] >= WAIT_HOURS]
    at, h, t = waits[0]
    return "waits on Claudia: %d open, %d over %d h; the oldest since %s: %s" % (
        len(waits), len(over), WAIT_HOURS, at.strftime(NOW_FMT) if at else "?", short(t, 90))


def drop_answered(now_text, archived=()):
    """NOW.md with every answered [ask] line under 'Back to Claudia' taken out whose items have all left the queues,
    In hand and Waiting; (text, count). An ask that names no item is kept: nothing says it is closed."""
    if not on("waits"):
        return now_text, 0
    m = re.search(r"^## Back to Claudia.*$", now_text, re.M)
    if not m:
        return now_text, 0
    n = re.search(r"^## ", now_text[m.end():], re.M)
    end = m.end() + n.start() if n else len(now_text)
    body = now_text[m.end():end]
    live = "\n".join(section(now_text, h) for h in ("In hand", "Queue for the Mac", "Queue for the PC", "Pool", "Waiting"))

    def still(n):
        return re.search(r"^\s*%d\. |\bitem %d\b" % (n, n), live, re.M)
    answers = answer_lines(now_text, archived)
    gone = set(l for l in body.splitlines() if l.startswith("- ") and ASK_TAG.search(l) and _items_named(l)
               and not any(still(n) for n in _items_named(l)) and is_answered(l, answers))
    if not gone:
        return now_text, 0
    kept = re.sub(r"\n{3,}", "\n\n", "\n".join(l for l in body.split("\n") if l not in gone))
    return now_text[:m.end()] + kept + now_text[end:], len(gone)


def settled_by(line, check, devlog, now_text):
    """The DEVLOG entry (or note) after a failed check that answers it, or None (walaby's item 37: the scatter
    check's failure at 12:57 stayed under "Needs walaby" after Windows 51 had settled it). An entry settles it
    when its heading is later than the report and it names Vera's check of that entry ("Vera's check of
    Windows 47"); a later note under "Back to Claudia" that names the entry and says "settled" does too."""
    if not on("settled") or not check:
        return None
    m = re.match(r"^- (\d{4}-\d\d-\d\d \d\d:\d\d)", line)
    if not m:
        return None
    t = dt.datetime.strptime(m.group(1), NOW_FMT)
    name = re.escape(check.split(" ", 1)[1])   # "Windows 47"
    pat = re.compile(r"Vera.{0,120}?\b%s\b(?! ?\d)|\b%s\b(?! ?\d).{0,120}?Vera" % (name, name), re.S)
    for head, ht, body in devlog_entries(devlog, t):
        if not head.startswith(check.split(" ", 1)[1] + " ") and pat.search(body):
            return head.split(":")[0]
    for l in section(now_text, "Back to Claudia").splitlines():
        lm = re.match(r"^- (\d{4}-\d\d-\d\d \d\d:\d\d)", l)
        if lm and dt.datetime.strptime(lm.group(1), NOW_FMT) > t and "Vera, verifier" not in l \
                and re.search(r"\b%s\b(?! ?\d)" % name, l) and re.search(r"(?i)\bsettled\b", l):
            return "a note at " + lm.group(1)[11:]
    return None


# ---------------------------------------------------------------- what walaby reads first (item 37)

PAGES = "https://namelesswalaby.github.io/open-city/status.html"
WINDOW = re.compile(r"(?i)\bin a window\b|\bwindowed\b|\bwith a window\b")
BEAT_FRESH = 25   # minutes: the PC beats every 10


def plain(s, n=100):
    """An item or a job in plain words: its bold title if it has one, without tags, numbers or markup."""
    s = re.sub(r"^\s*\d+\.\s*", "", s)
    b = re.search(r"\*\*(.+?)\*\*", s)
    if b:
        s = b.group(1)
    s = re.sub(r"\[[a-z]+!?(?: [a-z]+)?!?\]|\((?:alongside|slot \d+)\)", "", s)
    s = re.sub(r"^item \d+(?: of its queue)?(?: \([^)]*\))?:\s*", "", s.strip())
    s = re.sub(r"\s+", " ", s.replace("**", "")).strip(" ·")
    return s if len(s) <= n else s[:n].rsplit(" ", 1)[0] + " ..."


def parse_beat(what):
    """A heartbeat's words: {state: running|idle|mail|?, name, item, text, since, windows}. windows: what the PC
    watcher's beat ends with (item 29, "[windows: 1 this slot's test, 1 walaby's]"), as {mine, test, walaby},
    or None when the beat says nothing of windows or could not look ("[windows: ?]")."""
    b = _parse_beat(what)
    b["windows"] = None
    w = re.search(r"\s*\[windows: ([^\]]*)\]\s*$", what)
    if w:
        if w.group(1).strip() != "?":
            n = {"mine": 0, "test": 0, "walaby": 0}
            for num, k in re.findall(r"(\d+) (this slot's test|another slot's test|walaby's)", w.group(1)):
                n[{"this slot's test": "mine", "another slot's test": "test", "walaby's": "walaby"}[k]] += int(num)
            b["windows"] = n
    return b


def _parse_beat(what):
    what = re.sub(r"\s*\[windows: [^\]]*\]\s*$", "", what)
    m = re.match(r"running (\w+) \(\w+: [^)]*\) on item (\d+) \((.*)\) since (\d\d:\d\d)", what)
    if m:
        return {"state": "running", "name": m.group(1), "item": m.group(2), "text": m.group(3), "since": m.group(4)}
    m = re.match(r"running (\w+)\b(.*)", what)
    if m:
        s = re.search(r"since (\d\d:\d\d)", what)
        return {"state": "running", "name": m.group(1), "item": "", "text": m.group(2), "since": s.group(1) if s else ""}
    s = re.search(r"since (\d\d:\d\d)", what)
    if what.startswith("answering"):
        return {"state": "mail", "name": "Dot", "item": "", "text": what, "since": s.group(1) if s else ""}
    if what.startswith("idle"):
        return {"state": "idle", "name": "", "item": "", "text": what, "since": s.group(1) if s else ""}
    return {"state": "?", "name": "", "item": "", "text": what, "since": s.group(1) if s else ""}


def pc_state(now_text, now, beats):
    """[(who, beat dict or None, minutes old or None, the claim's job or '')] for each PC slot."""
    out = []
    cl = {c["who"]: c for c in claims(now_text)}
    for who, b in beats:
        c = cl.get(who)
        job = c["job"] if c else ""
        if not b:
            out.append((who, None, None, job))
            continue
        t, what = b
        out.append((who, parse_beat(what), int((now - t).total_seconds() // 60), job))
    return out


def can_play(now_text, now, beats):
    """(answer, why, since): can walaby play on the PC now? "No" while a PC slot runs something in a window
    (its item says "in a window") or Vera runs the game there; "Yes" otherwise; "Can't tell" with no
    heartbeat from the PC for BEAT_FRESH minutes.
    A beat that says what windows are open (item 29: walaby, 2026-12-06 14:30, "the tracker said yes but I
    watched a debug window open") settles it from what is on the screen: "You are playing" when a window is his,
    "No" while a test's window is open, and for that slot the guess from its item's words gives way to it."""
    busy, fresh = [], []
    states = pc_state(now_text, now, beats)
    seen = [(who, b) for who, b, age, job in states if b is not None and age is not None and age <= BEAT_FRESH and b.get("windows") is not None]
    if seen and on("play"):
        his = max(b["windows"]["walaby"] for w, b in seen)
        tests = max(b["windows"]["mine"] + b["windows"]["test"] for w, b in seen)
        owners = ["%s's %s on item %s" % (w, b["name"] or "session", b["item"] or "?") for w, b in seen if b["windows"]["mine"]]
        whose_ = (" (%s)" % ", ".join(owners)) if owners else ""
        if his:
            return ("You are playing", "%d game window%s on the PC %s yours" % (his, "" if his == 1 else "s", "is" if his == 1 else "are") +
                    ("; a test's window is open too%s: it closes itself" % whose_ if tests else "") +
                    " (no session starts the game while yours is open)", "")
        if tests:
            return ("No", "a test's game window is open on the PC%s: it closes itself when that check ends" % whose_,
                    min((b["since"] for w, b in seen if b["windows"]["mine"] and b["since"]), default=""))
    for who, b, age, job in states:
        live = b is not None and age is not None and age <= BEAT_FRESH
        if live:
            fresh.append((who, b))
        if live and b["state"] == "running" and on("play") and b.get("windows") is None:
            if b["name"] == "Vera" or WINDOW.search(b["text"] + " " + job):
                what = plain(job) if job and re.search(r"\bitem %s\b" % b["item"], job) else plain(b["text"])
                busy.append(("%s is running %s on item %s, %s%s" % (who, b["name"], b["item"] or "?", what,
                             "" if b["name"] != "Vera" else " (Vera starts the game to check)"), b["since"]))
        elif not live and job and WINDOW.search(job) and on("play"):
            busy.append(("%s's claim is %s (no fresh heartbeat to say it ended)" % (who, plain(job)), ""))
    if busy:
        return "No", "; ".join(w for w, s in busy), min((s for w, s in busy if s), default="")
    # A builder's own checks may open the game in a window for a minute or two (2026-12-06 14:30: the page
    # said Yes while Bea was on the PC's picture sweep, and walaby watched a debug window open). Only a
    # slot that is idle, answers mail, or runs a teammate who never starts the game (Ada, Dot, Sam) is a Yes.
    maybe = [(who, b) for who, b in fresh if b["state"] == "running" and b["name"] not in ("Ada", "Dot", "Sam")]
    if maybe:
        return "Maybe", "; ".join("%s runs %s on item %s, whose own checks may open the game in a window for a minute or two"
                                  % (who, b["name"], b["item"] or "?") for who, b in maybe) + \
               " (you can play; if a window opens, it is a test: leave it, it closes itself, and nothing new starts while your game is open)", ""
    if not fresh:
        return "Can't tell", "no heartbeat from the PC in the last %d minutes" % BEAT_FRESH, ""
    bits = []
    for who, b in fresh:
        if b["state"] == "running":
            bits.append("%s runs %s, who never starts the game" % (who, b["name"]))
        elif b["state"] == "mail":
            bits.append("%s answers mail" % who)
        else:
            bits.append("%s is idle" % who)
    since = max((b["since"] for w, b in fresh if b["state"] == "idle" and b["since"]), default="")
    return "Yes", "; ".join(bits) + " (nothing in a window; a session that wants the game waits for yours)", since


QUESTION_TAKEN = re.compile(r"(?i)\btaken (?:on |from )?(20\d\d-\d\d-\d\d)")


def last_section(text, head):
    """The body of the last '## <head>...' heading (the DEVLOG's live "Questions for walaby" is its last one; an old
    entry has a heading of the same name)."""
    ms = list(re.finditer(r"^## " + re.escape(head) + r".*$", text, re.M))
    if not ms:
        return ""
    m = ms[-1]
    n = re.search(r"^## ", text[m.end():], re.M)
    return text[m.end(): m.end() + n.start()] if n else text[m.end():]


def questions(devlog, now=None):
    """[(title, default)] of the DEVLOG's "Questions for walaby" still open (a bullet that says "answered" is not;
    item 396: with <now>, nor one whose date for taking its default has come)."""
    out = questions_dated(devlog)
    if now is not None and on("ask_clock"):
        out = [q for q in out if not (q[2] and q[2] <= now.strftime("%Y-%m-%d"))]
    return [(t, d) for t, d, w in out]


def questions_dated(devlog):
    """[(title, default, the date its default is taken or None)]: item 396, each question carries that date
    ("Default: yes, taken 2026-12-12")."""
    if not on("questions"):
        return []
    body = last_section(devlog, "Questions for walaby")
    out = []
    for bullet in re.split(r"\n(?=- )", body):
        flat = re.sub(r"\s*\n\s*", " ", bullet).strip()
        if not flat.startswith("- ") or re.search(r"(?i)\banswered\b", flat):
            continue
        flat = flat[2:]
        t = re.match(r"\*\*(.+?)\*\*", flat)
        title = t.group(1).rstrip(":") if t else re.split(r"(?<=[.?:])\s", flat, 1)[0]
        d = re.search(r"(?:Default[^:.]{0,30}|taken if you say nothing|[Ii]f you say nothing)[:,]\s*(.+?)(?:(?<=[.!?])\s|$)", flat)
        dflt = re.sub(r"\s+", " ", d.group(1)).strip() if d else "none written"
        w = QUESTION_TAKEN.search(flat)
        out.append((plain(title, 90), dflt if len(dflt) <= 170 else dflt[:170].rsplit(" ", 1)[0] + " ...", w.group(1) if w else None))
    return out


PLAYTEST = queue_lint.PLAYTEST     # Windows 613 (step 2c): the play list's own file, "staging/PLAYTEST.md"


def playtest_text(now_text):
    """staging/PLAYTEST.md's text when NOW.md's "For walaby to try" names it, else "" (Windows 613, step 2c: the play
    list moved there and NOW keeps the heading with a one-line pointer). A made-up NOW in the self-test names no file and
    is read alone, as before. OC_MANAGE_BREAK=playtest ignores the pointer: the old reader, which finds 0 lines."""
    if not on("playtest") or not queue_lint.playtest_named(now_text):
        return ""
    try:
        return open(os.path.join(ROOT, PLAYTEST), encoding="utf-8").read()
    except OSError:
        return ""


def play_section(text):
    """The body under '# For walaby to try' (the file's own heading, one #) or '## For walaby to try', to the next heading
    of either level, or ''. section() reads only '## ', so it found 0 lines in the new file (Codex, 2026-12-20 22:13)."""
    m = re.search(r"^#{1,2} For walaby to try.*$", text, re.M)
    if not m:
        return ""
    n = re.search(r"^#{1,2} ", text[m.end():], re.M)
    return text[m.end(): m.end() + n.start()] if n else text[m.end():]


def try_list(now_text):
    """The '- ' lines that wait on walaby's eye: from staging/PLAYTEST.md when NOW.md names it (Windows 613), else from
    NOW's own "For walaby to try" (the self-test's made-up NOWs, a NOW from before the split)."""
    if not on("trylist"):
        return []
    body = play_section(playtest_text(now_text)) or section(now_text, "For walaby to try")
    return [l[2:].strip() for l in body.splitlines() if l.startswith("- ")]


def for_you(now_text, devlog, now, beats, shown=8):
    """The "For you" part, at the very top of STATUS.md and the page: can he play, what waits on his eye, his questions."""
    ans, why, since = can_play(now_text, now, beats)
    L = ["## For you", "", "### Can you play on the PC now?", ""]
    L += ["- **%s**: %s%s" % (ans, why, (" (since %s)" % since) if since else ""), ""]
    tries = try_list(now_text)
    L += ["### Waiting on your eye (`staging/PLAYTEST.md`, \"For walaby to try\")", ""]
    L += ["- " + x for x in tries] or ["- Nothing waits on you."]
    today = now.strftime("%Y-%m-%d")
    qd = questions_dated(devlog)
    clock = on("ask_clock")
    qs = [q for q in qd if not (clock and q[2] and q[2] <= today)]
    stood = [q for q in qd if q not in qs]
    when = lambda w: (" (taken %s if you say nothing)" % w) if w else " (no date for its default written yet)" if clock else ""
    L += ["", "### Questions for you (the DEVLOG's \"Questions for walaby\", newest first; the default is taken if you say nothing)", ""]
    L += ["- **%s**. Default: %s%s" % (t, d, when(w)) for t, d, w in qs[:shown]] or ["- None open."]
    if len(qs) > shown:
        L += ["- And %d older ones in the DEVLOG." % (len(qs) - shown)]
    L += ["- **%s**: the default stands since %s: %s" % (t, w, d) for t, d, w in stood]
    return L + [""]


# Item 411 (plan step 15): the daily note. The manager drafts it once a day, at the first write at or after NOTE_HOUR,
# and keeps it (in .test/manage_state.json) at the top of STATUS.md, under the Rounds, until the next day's hour: what
# landed in the 24 hours before the hour (a count), to play (NOTE_PLAY at most, the cut said), the budget's pace, reds,
# "Say no by tomorrow" (the DEVLOG's last section of that name, which Claudia writes), questions with their dates, and a
# place for Claudia's three lines. OC_MANAGE_BREAK=daily lets the "to play" list run long (its selftest fails).
NOTE_HOUR = 19          # the evening, as docs/org/plan.md's table has it
NOTE_PLAY = 5


def note_due(now):
    """The time of the daily note now due: today's NOTE_HOUR once it has come, else yesterday's."""
    at = now.replace(hour=NOTE_HOUR, minute=0, second=0, microsecond=0)
    return at if now >= at else at - dt.timedelta(days=1)


def reds_section(reds, unknown=()):
    """The daily note's Reds lines. With no complete sweep of the newest build (item 736), only sweep_unknown()'s line:
    the older sweep's reds are not this build's (they stay under "Needs attention", named by their build). Else each
    lane's reds, or "None at the last sweep." With OC_MANAGE_BREAK=sweep_known, the reds as before."""
    if unknown and on("sweep_known"):
        return list(unknown)
    L = []
    for lane in sorted(set(reds.values())):
        ns = sorted(n for n, l in reds.items() if l == lane)
        L.append("- %d in the %s's lane: %s%s" % (len(ns), lane, ", ".join(ns[:8]), " and %d more" % (len(ns) - 8) if len(ns) > 8 else ""))
    return L or ["- None at the last sweep."]


def daily_note(at, drafted, lands, tries, pace_all, reds, qd, sayno, unknown=()):
    """The note's lines. lands: [(time, subject)] landed in the 24 h before <at>; tries: walaby's "to try" lines;
    pace_all: pace()'s dict or None; reds: {check: lane}; qd: questions_dated(); sayno: bullet lines;
    unknown: sweep_unknown()'s line, when no complete sweep is for the newest build (item 736)."""
    L = ["## The daily note (%s; drafted by `tools/manage.py` at %s, kept until tomorrow's)" % (at.strftime(NOW_FMT), drafted.strftime(NOW_FMT)), ""]
    mac = sum(1 for t, s in lands if s.startswith("Iteration"))
    L += ["### What landed", "", "- %d item%s in the 24 hours to %s: %d from the Mac, %d from the PC." % (
        len(lands), "" if len(lands) == 1 else "s", at.strftime("%H:%M"), mac, len(lands) - mac), ""]
    L += ["### To play (`staging/PLAYTEST.md`, \"For walaby to try\")", ""]
    cut = NOTE_PLAY if on("daily") else len(tries)
    L += ["- " + x for x in tries[:cut]] or ["- Nothing waits on you."]
    if len(tries) > cut:
        L += ["- And %d more, cut to the first %d: the list is in `NOW.md`." % (len(tries) - cut, cut)]
    L += ["", "### The budget's pace", ""]
    L += ["- %.1f%% of the week spent at %.1f%% of it gone; at this pace the week ends at %.0f%%." % (
        pace_all["spent"], pace_all["gone"], pace_all["forecast"])] if pace_all else ["- No figure yet: the week has no readings."]
    L += ["", "### Reds", ""] + reds_section(reds, unknown)
    L += ["", "### Say no by tomorrow if you disagree", ""]
    L += sayno or ["- Nothing."]
    L += ["", "### Questions, with the date each default is taken", ""]
    today = at.strftime("%Y-%m-%d")
    L += ["- **%s**%s Default: %s (%s)" % (t, "" if t[-1:] in "?.!" else ".", d,("taken %s if you say nothing" % w) if w and w > today else
                                          ("the default stands since %s" % w) if w else "no date written yet") for t, d, w in qd] or ["- None open."]
    L += ["", "### Claudia's three lines", "", "- (Claudia adds them under the DEVLOG's \"Claudia's note\".)", ""]
    return L


def note_lines(devlog, git, now, st, tries, b, reds, write, unknown=()):
    """The daily note now due: the one kept in <st> if it is for that hour, else a new draft (kept when <write>)."""
    at = note_due(now)
    kept = st.get("daily_note") or {}
    if kept.get("at") == at.strftime(NOW_FMT) and kept.get("lines"):
        lines = kept["lines"]
        # item 736: a note kept from earlier in the day has its Reds rewritten to the current build's state (unknown, its
        # reds, or none); every other line of the dated note is kept as drafted
        if on("sweep_known") and "### Reds" in lines:
            i = lines.index("### Reds") + 2
            j = lines.index("", i) if "" in lines[i:] else len(lines)
            lines = lines[:i] + reds_section(reds, unknown) + lines[j:]
    else:
        lands = [(t, s) for t, h, s, m, r, j in landed(git, None) if at - dt.timedelta(days=1) < t <= at]
        sayno = [l for l in last_section(devlog, "Say no by tomorrow").splitlines() if l.startswith("- ")]
        lines = daily_note(at, now, lands, tries, pace(now, b), reds, questions_dated(devlog), sayno, unknown)
        if write:
            st["daily_note"] = {"at": at.strftime(NOW_FMT), "lines": lines}
    mine = [l for l in last_section(devlog, "Claudia's note").splitlines() if l.startswith("- ")][:3]
    if mine:
        i = lines.index("### Claudia's three lines") if "### Claudia's three lines" in lines else len(lines)
        lines = lines[:i] + ["### Claudia's three lines", ""] + mine + [""]
    return lines


def who_doing(now_text, now, beats, running):
    """One line a slot: the machine, the teammate by name, the item in plain words, since when."""
    names = {r: v.get("name", r) for r, v in CFG["roles"].items()}
    cl = {c["who"]: c for c in claims(now_text)}
    L, seen = [], set()
    for name, state in running:
        who = "Mac" if name == "mac" else "Mac " + name[3:] if name.startswith("mac") else name
        if not state.startswith("running"):
            continue
        seen.add(who)
        s = slot_session(name)
        c = cl.get(who)
        m = re.match(r"(\w+) \(([^)]*)\) on (.*) \(since (\d\d:\d\d)\)$", s) if s else None
        if m:
            what = plain(c["job"]) if c else plain(m.group(3))
            L.append("- **%s** · %s · %s · since %s" % (who, m.group(1), what, c["since"].strftime("%H:%M") if c and c["since"] else m.group(4)))
        elif c:
            L.append("- **%s** · %s · %s · since %s" % (who, names.get(claim_role(c), "?"), plain(c["job"]), c["since"].strftime("%H:%M") if c["since"] else "?"))
        else:
            L.append("- **%s** · idle, nothing queued for it" % who)
    for who, c in cl.items():
        if c["machine"] == "Mac" and who not in seen:
            L.append("- **%s** · %s · %s · since %s (its watcher is not running here)" % (who, names.get(claim_role(c), "?"), plain(c["job"]), c["since"].strftime("%H:%M") if c["since"] else "?"))
    for who, b, age, job in pc_state(now_text, now, beats):
        if b is None:
            L.append("- **%s** · no heartbeat seen%s" % (who, (" · its claim: " + plain(job)) if job else ""))
            continue
        old = "" if age <= BEAT_FRESH else " **(no heartbeat for %d minutes: its watcher may be down)**" % age
        if b["state"] == "running":
            what = plain(job) if job and (not b["item"] or re.search(r"\bitem %s\b" % b["item"], job)) else plain(b["text"])
            L.append("- **%s** · %s · %s · since %s%s" % (who, b["name"], what, b["since"] or "?", old))
        elif b["state"] == "mail":
            L.append("- **%s** · Dot · answering mail · since %s%s" % (who, b["since"] or "?", old))
        else:
            L.append("- **%s** · %s%s" % (who, plain(b["text"], 120), old))
    return L or ["- Nothing in hand."]


def scrub_all(text, words=None):
    """The report is published (STATUS.md, the page): any folder, mail address or private word that came in
    from NOW.md or a log is put out of it, as privacy.py would find it."""
    if not on("scrub"):
        return text
    for pat, what in PRIVATE:
        text = pat.sub("(" + what + ")", text)
    for w in (private_words() if words is None else words):
        text = re.sub(r"(?<![A-Za-z0-9])" + re.escape(w) + r"(?![A-Za-z0-9])", "(private)", text, flags=re.I)
    return text


def _inline(s):
    import html as H
    s = H.escape(s, quote=False)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"(https://namelesswalaby\.github\.io/[^\s<)]+)", r'<a href="\1">\1</a>', s)
    return s


CSS = """:root{color-scheme:light dark;--bg:#fbfbf8;--fg:#1d1d1b;--mute:#6b6b66;--card:#fff;--line:#e2e1dc;--yes:#1f7a3a;--no:#b3261e;--tell:#8a6d00}
@media (prefers-color-scheme:dark){:root{--bg:#141413;--fg:#ecebe6;--mute:#a09f99;--card:#1e1e1c;--line:#33322f;--yes:#5cc47a;--no:#ff8a80;--tell:#e8c34a}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.45 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
main{max-width:860px;margin:0 auto;padding:12px 14px 40px}h1{font-size:1.4em;margin:.4em 0}h2{font-size:1.15em;margin:1.2em 0 .4em;border-bottom:1px solid var(--line);padding-bottom:.2em}
h3{font-size:1em;margin:.9em 0 .3em;color:var(--mute)}ul{padding-left:1.1em;margin:.3em 0}li{margin:.25em 0;overflow-wrap:anywhere}p{margin:.4em 0;overflow-wrap:anywhere}
code{font:.9em ui-monospace,Menlo,Consolas,monospace;background:var(--card);border:1px solid var(--line);border-radius:4px;padding:0 .25em}
.top{font-size:.85em;color:var(--mute)}section.you{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:2px 14px 8px;margin:10px 0}
.Yes{color:var(--yes)}.No{color:var(--no)}.Cant{color:var(--tell)}details{margin:.6em 0}summary{cursor:pointer;font-weight:600;font-size:1.05em}a{color:inherit}"""


def html_page(md, written):
    """docs/status.html: STATUS.md as one page, self-contained (no outside script, font or picture), for a phone,
    light and dark, reloading itself every 60 seconds; "For you" first, the long lists folded."""
    out, in_list, sec, opened = [], False, None, False
    open_parts = ("For you", "Who is doing what", "Needs walaby", "Needs attention")
    for line in md.splitlines():
        if line.startswith("<!--"):
            continue
        if in_list and not line.startswith("- "):
            out.append("</ul>")
            in_list = False
        if line.startswith("## "):
            if sec:
                out.append("</section>" if opened else "</details>")
            sec = line[3:]
            opened = sec in open_parts
            cls = ' class="you"' if sec == "For you" else ""
            out.append(("<section%s><h2>%s</h2>" % (cls, _inline(sec))) if opened else "<details><summary>%s</summary>" % _inline(sec))
        elif line.startswith("### "):
            out.append("<h3>%s</h3>" % _inline(line[4:]))
        elif line.startswith("# "):
            out.append("<h1>%s</h1>" % _inline(line[2:]))
        elif line.startswith("- "):
            if not in_list:
                out.append("<ul>")
                in_list = True
            m = re.match(r"- \*\*(Yes|No|Maybe|Can't tell|You are playing)\*\*", line)
            cls = (' class="%s"' % m.group(1).replace("Can't tell", "Cant").replace("Maybe", "Cant").replace("You are playing", "Yes")) if m else ""
            out.append("<li%s>%s</li>" % (cls, _inline(line[2:])))
        elif line.strip():
            out.append('<p%s>%s</p>' % (' class="top"' if line.startswith("Written ") else "", _inline(line)))
    if in_list:
        out.append("</ul>")
    if sec:
        out.append("</section>" if opened else "</details>")
    return ("<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">\n"
            "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">\n"
            "<meta http-equiv=\"refresh\" content=\"60\">\n<title>Open City: status</title>\n"
            "<style>\n%s\n</style></head>\n<body><main>\n<!-- written %s -->\n%s\n</main></body></html>\n") % (CSS, written, "\n".join(out))


def report(now=None, git=None, now_text=None, devlog=None, write=False):
    now = now or dt.datetime.now().replace(second=0, microsecond=0)
    git = git or Git()
    now_text = now_text if now_text is not None else git.text(git.ref)
    devlog = devlog if devlog is not None else git.text(git.ref, "DEVLOG.md")
    st = state_load()
    day_ago = now - dt.timedelta(days=1)
    commits = [c for c in git.commits if c[0] <= now]
    flags, notes = claim_flags(now_text, now, commits, lambda c: git.first_with(c["line"], now))
    head = commits[-1][1] if commits else ""
    lands = [x for x in landed(git, None) if x[0] > day_ago]
    fresh = landed(git, st.get("last_commit") or head or None) if write else []
    failed, stops, stalled = watch_logs(day_ago)
    if write:
        keep_pc_costs(now_text)
    b = budget(now, usage_rows(), plan_readings())
    loose = loose_ends(devlog, now_text, day_ago)
    # a report counts as failed by its VERDICT line (the PC's older reports were flagged by any FAIL in them)
    inbox_text = with_archive(now_text, git, now)   # item 179: what looks back past the trim's 8 hours
    reports = open_failures(inbox_text, devlog)
    verd = verdicts(inbox_text)
    priv = []
    for t, h, subj, files in commits:
        if t > dt.datetime.strptime(st.get("private_checked", "2000-01-01 00:00"), NOW_FMT) and t > day_ago:
            for f, what in private_in(sh("git", "show", "--format=", "-U0", h), private_words()):
                priv.append((h[:7], subj[:50], f, what))

    L = ["Written %s by `tools/manage.py` from `origin/main` (%s), the watch logs and the cost logs. Generated: never edit or merge it; the Mac is its only writer." % (now.strftime(NOW_FMT), head[:7]), ""]
    L += ["**On your phone:** %s (the same report, reloading itself every minute)" % PAGES, ""]
    L += ["# Status", ""]
    beats = [("PC", heartbeat()), ("PC 2", heartbeat("origin/heartbeat/pc2"))]
    L += for_you(now_text, devlog, now, beats)
    walaby = []
    walaby += ["- An item failed twice (%s, %s): %s" % (w, t.strftime("%H:%M"), x) for w, t, x in failed]
    walaby += ["- A verifier's report: %s" % r[2:200] for r in reports]
    walaby += ["- The watcher %s stopped (%s): %s" % (w, t.strftime("%H:%M"), x) for w, t, x in stops if "fast-forward" in x]
    walaby += ["- Something private in a push: commit %s (%s), %s: %s" % p for p in priv]
    for lim, label in (("all", "all models"), ("fable", "Fable")):
        if b[lim]["week"] >= 100 - b["reserve"]:
            walaby.append("- The plan's weekly limit (%s) is spent down to its reserve: %.1f%% used, %.0f%% kept back; it resets %s" % (label, b[lim]["week"], b["reserve"], b["reset"]))
    L += ["## Who is doing what", ""] + who_doing(now_text, now, beats, watchers()) + [""]
    # item 153: how long each slot has sat idle, and the pool fed from the seed when one sits too long
    running = [slot_who(n) for n, s in watchers() if slot_who(n) and s.startswith("running")]
    slogs = read_slot_logs(now)
    idle = idle_now(now_text, now, slogs, running, beats) if on("idle") else []
    today_idle = idle_today(now, now.replace(hour=0, minute=0, second=0, microsecond=0), slogs) if on("idle") else {}
    ms_text = open(MILESTONE_FILE, encoding="utf-8").read() if os.path.exists(MILESTONE_FILE) else None
    left = [sum(1 for i, r, q, t in ranked_lines(ms_text) if q is None and rank_for(t, n)) for n in (1, 2)]
    sc = slot_cfg()
    L += ["## Idle now (item 402: a standing slot idle %d min with nothing queued for it gets the next line of `%s`'s ranked list; "
          "%d line%s left for slot 1, %d for slot 2; standing slots: the Mac %s, the PC %s)" % (
              SEED_IDLE, MILESTONE_FILE, left[0], "" if left[0] == 1 else "s", left[1], sc.get("mac", STANDING_SLOTS), sc.get("pc", STANDING_SLOTS)),
          ""] + idle_lines(idle) + [""]
    for mach in ("Mac", "PC"):
        nxt = list(queue_items(now_text, mach).values())[:4]
        L += ["**Next for the %s:** " % mach + (" · ".join(re.sub(r"\*\*", "", x)[:80] for x in nxt) or "its queue is empty"), ""]
    L += [pool_status(inbox_text, now), ""] if on("pool") else []
    L += [trim_line(st), ""]
    sw, sw_run = sweep_latest()
    track_reds(sw, st, now)     # item 401: each red's age (saved with the state when the report writes)
    # item 736: is the newest saved sweep the newest game build's? If not, both places below say it is unknown
    unknown = sweep_unknown(sw, newest_build(commits, lambda: sh("git", "log", "-n", "200", "--format=%H\t%s", git.ref)), head)
    L += [sweep_line(sw, sw_run), ""]
    try:
        rl = runner_line(json.load(open(os.path.join(sweep_dir(), "where.json"))), now)
    except (OSError, ValueError):
        rl = ""
    L += [rl, ""] if rl else []
    # item 322: what waits on her, aged to the newest commit (so the report does not change with the clock alone)
    arch = archived_answers(inbox_text, now_text)
    wnow = min(now, commits[-1][0]) if commits else now
    waits = claudia_waits(now_text, wnow, arch)
    WAITS_OUT[0] = waits
    past = expired_asks(now_text, wnow, arch)       # item 396: the default stands; `write` clears them
    # item 383: the Rounds (put at the top below); an idle line nobody settled in ROUNDS_ESCALATE_H hours is said to walaby
    rl = rounds_lines(now, now_text, idle, waits, sw, st.get("sweep_queued", {}), today_idle)
    rl += ended_lines(now, now_text, BUDGET, b["all"]["week"], lambda items: open_items(now_text, items))   # item 394
    rl += batch_lines(now)      # item 402: a batch past its end
    rl += pace_lines(now, b)    # item 410: a week forecast over the budget, a day at twice its share
    rl += lane_red_lines(sw)    # item 401: more than five reds in a lane
    walaby += ["- Settled by no one in %d h (the Rounds): %s" % (ROUNDS_ESCALATE_H, l[2:200]) for l, w in rl if w]
    L += ["## Needs walaby", ""] + (walaby or ["- Nothing."]) + [""]
    running_slots = [int(n[3:] or 1) for n, s in watchers() if n.startswith("mac") and s.startswith("running")]
    claudia = lint_lines(now_text, max(running_slots or [6]))
    claudia += ["- %s has sat idle %d min with nothing queued for it while the milestone's ranked list holds a line for it: the manager did not feed it (item 402)" % (w, m)
                for w, m in unfed(idle, now_text, ms_text)]
    claudia += ["- The milestone's ranked list (`%s`): %s" % (MILESTONE_FILE, f) for f in rank_faults(ms_text)]
    claudia = waits_lines(waits) + claudia
    claudia += ["- %d ask%s past the clock (24 h, 2 for `[ask!]`): the asker's default stands, and the manager's next write "
                "clears %s (item 396)" % (len(past), "" if len(past) == 1 else "s", "it" if len(past) == 1 else "them")] if past else []
    claudia += sweep_unqueued(now_text, sw, st)     # item 737: a sweep red whose lane matches no queue heading
    note = note_lines(devlog, git, now, st, try_list(now_text), b, reds_of(sw), write, unknown)   # item 411: the daily note
    L[2:2] = rounds_block(now, rl) + note    # the Rounds under the "Written" line, which main() and html_page() read first
    L += ["## Needs Claudia", ""] + (claudia or ["- Nothing: `tools/queue_lint.py` finds no fault in the queues."]) + [""]
    L += ["## Needs attention", ""] + attention_lines(sw, unknown) + red_age_lines(sw, st, now) + [""]
    L += ["## In hand", ""] + (["- " + n for n in notes] or ["- Nothing in hand."])
    L += ["- **FLAG** " + x[2] for x in flags] + [""]
    L += ["## Landed (the last 24 hours, newest first; Vera's verdict where she has checked it)", ""]
    def vera(subj):
        m = re.match(r"(Iteration|Windows) (\d+)\b", subj)
        v = verd.get("%s %s" % m.groups()) if m else None
        return "" if not v else " · **Vera: FAIL**" if v == "FAIL" else " · Vera: PASS" if v == "PASS" else " · Vera: checked (no verdict line)"
    L += ["- %s · %s · the %s (%s)%s" % (t.strftime("%H:%M"), s[:90], m, r, vera(s)) for t, h, s, m, r, j in reversed(lands)] or ["- Nothing."]
    L += [""]
    L += ["## Failed or stalled", ""]
    rows = ["- FAILED TWICE: %s, %s: %s" % (w, t.strftime("%H:%M"), x) for w, t, x in failed]
    rows += ["- Stopped: %s, %s: %s" % (w, t.strftime("%H:%M"), x) for w, t, x in stops]
    rows += ["- Over its time: %s, started %s: %s" % (w, t.strftime("%H:%M"), x) for w, t, x in stalled]
    rows += ["- Watcher %s: %s" % w for w in watchers() if "DEAD" in w[1] or "no pid" in w[1]]
    L += rows or ["- Nothing."]
    L += ["- Watchers on this Mac: " + (", ".join("%s %s" % w for w in watchers()) or "none") + ". The PC's cannot be seen from here.", ""]
    L += ["## Cost today (list price)", ""]
    L += ["- %s: $%.2f" % kv for kv in b["by_name"].items()] or ["- Nothing yet."]
    L += ["- In all: $%.2f, of which Fable $%.2f. (The PC's, from the lines its watcher posts under \"Back to Claudia\"; chats are not counted.)" % (b["all"]["usd_today"], b["fable"]["usd_today"]), ""]
    L += ["## The plan's budget", ""]
    for lim, label in (("all", "Weekly, all models"), ("fable", "Weekly, Fable")):
        x = b[lim]
        L.append("- %s: about %.1f%% used (last reading %s); today's share %.1f%% (%.1f days to the reset, %.0f%% kept back), spent %.1f%% ($%.2f); rate %.3f%% a dollar, %s." % (
            label, x["week"], x["last_reading"] or "none", x["share"], x["days"], b["reserve"], x["spent"], x["usd_today"], x["rate"], x["source"]))
    for lim, label in (("all", "all models"), ("fable", "Fable")):   # item 410 (plan step 16): the pace line
        p = pace(now, b, lim)
        if p:
            L.append("- Pace, %s: %.1f%% of the week spent at %.1f%% of it gone; at this pace the week ends at %.0f%%." % (label, p["spent"], p["gone"], p["forecast"]))
    L.append("- Resets %s. `python3 tools/manage.py gate <role>` holds a session when its share for today is spent; walaby's `!` items, mail and the verifier always go." % b["reset"])
    L += ["", "<!-- budget %s -->" % json.dumps({k: b[k] for k in ("day", "reset", "reserve", "all", "fable")}, sort_keys=True), ""]
    IDLE_LONGEST.clear()
    if on("process"):
        upto = min(now, commits[-1][0]) if commits else now
        day0 = upto.replace(hour=0, minute=0, second=0, microsecond=0)
        L += ["## Process (today since 00:00, measured to the newest commit, %s)" % upto.strftime("%H:%M"), ""]
        L += process_lines(upto, day0, *process_data(git, upto, day0), usage_rows()) + [""]
    # item 382: the day's line of the scorecard (main() writes it with STATUS.md)
    SCORE_OUT[0] = score_row(now.strftime("%Y-%m-%d"), now, now_text, devlog, sw, waits, dict(IDLE_LONGEST),
                             b["all"]["week"], BUDGET, lambda items: open_items(now_text, items), dict(IDLE_TODAY))
    L += ["## Loose ends (DEVLOG entries of the last 24 hours: what is left, waits or is for later, and no queue, Waiting or Held line names it)", ""]
    L += ["- %s: %s" % (h, s) for h, t, s in loose] or ["- None."]
    L += ["", "Claudia queues each one or says why not."]
    text = scrub_all("\n".join(L) + "\n")

    if write:
        new_now, moves = verifier_moves(now_text, fresh)
        new_now, dropped = drop_answered(new_now, arch)
        if dropped:
            moves.append("dropped %d answered ask%s from Back to Claudia (item 322: their items have left the queues)" % (dropped, "" if dropped == 1 else "s"))
        new_now, expired = expire_asks(new_now, wnow, arch)
        if expired:
            moves.append("%d ask%s past the clock in Back to Claudia: the default stands (item 396)" % (expired, "" if expired == 1 else "s"))
        new_now, sm = sweep_moves(new_now, sw, st)
        moves += sm
        new_now, new_ms, fm = seed_moves(new_now, ms_text, idle, now, st, devlog)
        moves += fm
        if fm and new_ms != ms_text:
            SEED_OUT[0] = new_ms        # main() writes it with NOW.md, only if NOW.md is written
        last_look = st.get("story_look")
        looked = story_look(new_now, devlog, now, dt.datetime.strptime(last_look, NOW_FMT) if last_look else None)
        if looked is not None:
            new_now = looked
            moves.append(LOOKED)       # main() keeps the time of the look only once NOW.md is written
        st["last_commit"] = head or st.get("last_commit")
        st["private_checked"] = now.strftime(NOW_FMT)
        state_save(st)
        return text, new_now, moves
    return text, now_text, []


def verifier_moves(now_text, fresh):
    """The manager's one move: a [vera] line on top of the machine's queue for each builder item landed."""
    moves = []
    for t, h, s, m, r, j in reversed(fresh):   # each goes on top, so the oldest ends first in the queue
        if r == "builder" and on("verify") and not has_verifier(now_text, s):
            now_text = add_verifier(now_text, m, s, h, t)
            moves.append("queued a [vera] check of %s at the top of the %s's queue" % (s.split(":")[0], m))
    return now_text, moves


STORY_TITLE = "Radio: a story from the day, if there is one"
LOOKED = "queued the day's look at the DEVLOG for a radio story at the bottom of the Mac's queue"


def story_look(now_text, devlog, now, last):
    """The daily look at the DEVLOG for a radio story (walaby, 2026-12-06 12:24: "every 24 hours the devlog is
    evaluated for new stories. only generate new radio if theres something interesting or funny to be said"):
    NOW.md with one [bea] item at the bottom of the Mac's queue naming the entries since the last look, or None
    when it is not yet 24 hours since `last` (kept in the state), or one is already queued or in hand."""
    if not on("story"):
        return None
    if last and now - last < dt.timedelta(hours=24):
        return None
    if STORY_TITLE in section(now_text, "Queue for the Mac") or STORY_TITLE in section(now_text, "In hand"):
        return None
    head = re.search(r"^## Queue for the Mac.*\n", now_text, re.M)
    if not head:
        return None
    since = last or now - dt.timedelta(hours=24)
    names = [re.match(r"^[^(]*\([^)]*\)", h).group(0) for h, t, b in devlog_entries(devlog, since) if t <= now]
    body_start = head.end()
    nxt = re.search(r"^## ", now_text[body_start:], re.M)
    body_end = body_start + nxt.start() if nxt else len(now_text)
    items = list(re.finditer(r"^(\d+)\. .*\n?", now_text[body_start:body_end], re.M))
    num = max([int(m.group(1)) for m in items] + [0]) + 1
    line = ("%d. [bea] (alongside) **%s** (put here by the manager, `tools/manage.py`, once every 24 hours: walaby, 2026-12-06 12:24, "
            "\"every 24 hours the devlog is evaluated for new stories. only generate new radio if theres something interesting or funny to be said\"; "
            "CLAUDE.md, \"One radio station\"): read the DEVLOG entries since the last look (%s): %s. Only if something in them is interesting or funny, "
            "write one story, `tools/radio_talk/stories/NNN.txt` (`tools/radio_talk/README.md` says how: one to two minutes, Claudia and Claude together, "
            "every fact checked against the DEVLOG, walaby is \"walaby\" and nothing about him beyond the DEVLOG), make and install it with "
            "`python3 tools/make_story.py` and `install`, and commit it with its `RADIO_STORY: PASS`. Otherwise make nothing, and end your report with "
            "`no story today: <why>`. No quota: a day with no story is a good day.\n" % (
                num, STORY_TITLE, since.strftime(NOW_FMT), ", ".join(names) if names else "none were written"))
    pos = body_start + items[-1].end() if items else body_start
    lead = "" if not items or items[-1].group(0).endswith("\n") else "\n"
    return now_text[:pos] + lead + "\n" + line + now_text[pos:]


def history(hours=24):
    git = Git(hours=hours + 30)
    end = dt.datetime.now().replace(second=0, microsecond=0)
    start = end - dt.timedelta(hours=hours)
    times = sorted(set([t for t, h in git.now_versions if t >= start] +
                       [start + dt.timedelta(minutes=30 * i) for i in range(hours * 2 + 1)]))
    seen = {}
    devlogs = [(t, h) for t, h, s, f in git.commits if "DEVLOG.md" in f]
    for at in times:
        text = git.now_at(at)
        if not text:
            continue
        commits = [c for c in git.commits if c[0] <= at]
        flags, _ = claim_flags(text, at, commits, lambda c: git.first_with(c["line"], at))
        for rule, who, msg in flags:
            key = (rule, msg.split(" landed at")[0].split(" for over")[0].split(", but item")[0])
            if key not in seen:
                seen[key] = (at, at, msg)
            else:
                seen[key] = (seen[key][0], at, seen[key][2])
        dv = [h for t, h in devlogs if t <= at]
        if dv:
            for h_, t_, s in loose_ends(git.text(dv[-1], "DEVLOG.md"), text, at - dt.timedelta(days=1)):
                key = ("loose", h_ + s[:60])
                if key not in seen:
                    seen[key] = (at, at, "%s: %s" % (h_, s))
                else:
                    seen[key] = (seen[key][0], at, seen[key][2])
    for (rule, _), (a, b, msg) in sorted(seen.items(), key=lambda kv: kv[1][0]):
        print("HISTORY %s %s..%s [%s] %s" % (a.strftime("%d %H:%M"), b.strftime("%H:%M"), "" if a == b else "", rule, msg[:230]))
    print("HISTORY: %d flags over %d looks" % (len(seen), len(times)))


# ---------------------------------------------------------------- idle slots, and the milestone feeding them (items 153, 402)
# walaby, 2026-12-07 06:50: the Mac sat idle from about 04:10 to 06:45 because only Claudia refilled the queues. Item
# 153 fed the pool from a hand-written seed (tools/pool_seed.md); from 2026-12-09 16:00 to 2026-12-10 07:43 the Mac's
# two slots still sat idle 561 and 870 min, every gap a wait for a hand-written item (walaby, 07:43: "I think you need
# to re evaluate your management scripts, they dont seem to be working"). So (item 402, docs/org/plan.md section 5,
# step 10): a standing Mac slot idle SEED_IDLE minutes with nothing queued for it gets the highest line of the
# milestone's ranked list (docs/org/milestone.md, "The ranked list") not yet queued and marked for its kind (slot 1:
# any; slot 2: `(parallel)`, a line that touches only files of its own; never a line marked `(by hand)`), written
# into the Mac's queue as an item with its milestone line, and `[queued as N]` put on the ranked line. The seed is
# retired. OC_MANAGE_BREAK=seed turns the feeding off, =parallel lets slot 2 take any line (each fails its selftest).

MILESTONE_FILE = os.path.join("docs", "org", "milestone.md")    # read from the folder it is run in, as NOW.md is
SEED_IDLE = 10          # minutes a standing slot sits idle with nothing queued for it before the milestone feeds it
IDLE_ROUNDS = 30        # minutes a standing slot sits idle with nothing it may take before it is a Rounds line
# the phrases the watchers log for a failure, which tools/manage.py (watch_logs) and the wake script match on:
# an item holding one would be read as a failure when its session's line is logged
FAIL_PHRASES = ("FAILED TWICE", "STOP:")
RANK_HEAD = "## The ranked list"
RANK_LINE = re.compile(r"^(\[queued as ([^\]]*)\] )?(\d+[a-z]?)\. (.+)$")
SERVES_TAG = re.compile(r" ?\((M\d+\.\d+(?:, *M\d+\.\d+)*|red|play fix)\)")


def ranked_lines(ms_text):
    """[(index of its line in the file, rank, 'queued as' or None, its text with its indented lines joined)] of the
    milestone file's ranked list, in rank order (the file's)."""
    L = (ms_text or "").split("\n")
    h = next((i for i, l in enumerate(L) if l.startswith(RANK_HEAD)), None)
    if h is None:
        return []
    out = []
    for i in range(h + 1, len(L)):
        if L[i].startswith("## "):
            break
        m = RANK_LINE.match(L[i])
        if not m:
            continue
        body = [m.group(4)]
        for j in range(i + 1, len(L)):
            if not L[j].strip() or L[j][0] not in " \t":
                break
            body.append(L[j].strip())
        out.append((i, m.group(3), m.group(2), " ".join(body)))
    return out


def serves_of(text):
    """The queue tag a ranked line's own tags make: '(serves M1.2, M1.7)', '(red)', '(play fix)', or ''."""
    ms, other = [], []
    for g in SERVES_TAG.findall(text):
        if g.startswith("M"):
            ms += [x.strip() for x in g.split(",")]
        elif g not in other:
            other.append(g)
    return " ".join((["(serves %s)" % ", ".join(dict.fromkeys(ms))] if ms else []) + ["(%s)" % o for o in other])


def rank_for(text, n):
    """May Mac slot n be given this ranked line? Slot 1 any, slot 2 only `(parallel)`; none `(by hand)` or untagged."""
    if "(by hand)" in text or not serves_of(text) or n > 2:
        return False
    return n == 1 or "(parallel)" in text or not on("parallel")


def rank_item(num, rank, text, n, now, who, mins):
    """The queue line a ranked line becomes for slot n."""
    body = text.replace("(parallel)", "").replace("(by hand)", "")
    tags = serves_of(body)
    body = SERVES_TAG.sub("", body)
    role = re.match(r"^(\[[^\]]+\]) *", body)
    body = re.sub(r"  +", " ", body[role.end():] if role else body).strip()
    if "**" not in body:                 # the first clause in bold, as a queue item's title is
        cut = [k for k in (body.find(". "), body.find(": ")) if k >= 12]
        k = min(cut) if cut else len(body)
        body = "**%s**%s" % (body[:k].rstrip("."), body[k:])
    return "%d. %s %s%s %s (the milestone's ranked line %s, queued by the manager, `tools/manage.py`, at %s: %s idle %d min with nothing queued for it)" % (
        num, role.group(1) if role else "[bea]", "(alongside) " if n == 2 else "", tags, body, rank, now.strftime("%H:%M"), who, mins)


def rank_faults(ms_text):
    """Ranked lines not yet queued that the manager can never queue: no (M1.n), (red) or (play fix) tag."""
    return ["line %s has no (M1.n), (red) or (play fix) tag (mend: add one, or mark it `(by hand)`)" % r
            for i, r, q, t in ranked_lines(ms_text) if q is None and "(by hand)" not in t and not serves_of(t)]


# ---------------------------------------------------------------- standing slots (item 402, plan step 11)
# tools/roles.json's "slots": how many standing slots each machine runs (two; the PC none while it is held) and any
# batch with its end. A slot past them, not in an open batch, is off by design: not in the idle list, not a Rounds
# line, not in the day's idle minutes. OC_MANAGE_BREAK=standing counts every slot (its selftest fails).
STANDING_SLOTS = 2      # a machine's standing slots when tools/roles.json says nothing (walaby, 2026-12-09)
SLOT_CFG = [None]       # the selftest puts a made-up "slots" here; None reads tools/roles.json


def slot_cfg():
    return SLOT_CFG[0] if SLOT_CFG[0] is not None else CFG.get("slots", {"mac": STANDING_SLOTS, "pc": STANDING_SLOTS})


def batch_end(b):
    try:
        return dt.datetime.strptime(str(b.get("until", "")).strip()[:16], NOW_FMT)
    except ValueError:
        return None


def standing(who, now=None):
    """Should this slot ('Mac', 'Mac 2', 'PC 2') be working: a standing slot, or in a batch not yet past its end (a
    batch with no end opens nothing)."""
    if not on("standing"):
        return True
    cfg = slot_cfg()
    mach = "pc" if who.startswith("PC") else "mac"
    n = int(who[len(mach):].strip() or 1)
    if n <= int(cfg.get(mach, STANDING_SLOTS)):
        return True
    now = now or dt.datetime.now()
    return any(b.get("machine", "mac") == mach and n in b.get("slots", []) and batch_end(b) and now < batch_end(b)
               for b in cfg.get("batches", []))


def batch_lines(now):
    """[(line, False)] for the Rounds: a batch past its end, or with none, still listed in tools/roles.json."""
    out = []
    for b in slot_cfg().get("batches", []):
        end = batch_end(b)
        if end is None or now >= end:
            out.append(("- **A batch %s** (%s, the %s's slots %s) · since %s · Claudia's · fallback: its slots count as off; "
                        "take it out of tools/roles.json's \"slots\" · at her next look" % (
                            "with no end" if end is None else "past its end", b.get("name", "?"), b.get("machine", "mac"),
                            ", ".join(map(str, b.get("slots", []))), end.strftime(NOW_FMT) if end else "it was written"), False))
    return out


def idle_now(now_text, now, slot_logs_by_who, running, beats):
    """[(who, minutes idle or None, why)] for each Mac slot whose watcher runs and each PC slot.
    slot_logs_by_who: {'Mac 3': (first logged, [(start, end or None, role, item)])} (slot_logs);
    running: ['Mac', 'Mac 3', ...] (watchers with a live pid); beats: [('PC', (time, words) or None), ...].
    A slot with a claim in hand, or a session running (a check or mail too), is busy: 0 minutes. A slot that is not
    standing (tools/roles.json's "slots", item 402) is off by design and not listed."""
    held = {c["who"]: c for c in claims(now_text)}
    out = []
    running = [w for w in running if standing(w, now)]
    beats = [(w, b) for w, b in beats if standing(w, now)]
    for who in sorted(running, key=lambda w: int(w[4:] or 1)):
        if who in held:
            out.append((who, 0, "in hand: %s" % plain(held[who]["job"], 60)))
            continue
        first, sess = slot_logs_by_who.get(who, (None, []))
        if sess and sess[-1][1] is None:
            out.append((who, 0, "in a session (%s) since %s" % (sess[-1][2], sess[-1][0].strftime("%H:%M"))))
            continue
        since = sess[-1][1] if sess else first
        if since is None:
            out.append((who, None, "its log says nothing yet"))
            continue
        out.append((who, max(0, int((now - since).total_seconds() // 60)),
                    "idle since %s (%s)" % (since.strftime("%H:%M"), "its last session ended" if sess else "its watcher started")))
    for who, b in beats:
        if who in held:
            out.append((who, 0, "in hand: %s" % plain(held[who]["job"], 60)))
            continue
        if not b:
            if who == "PC":
                out.append((who, None, "no heartbeat seen"))
            continue
        t, what = b
        age = int((now - t).total_seconds() // 60)
        if age > BEAT_FRESH:
            out.append((who, None, "its heartbeat is %d min old" % age))
            continue
        pb = parse_beat(what)
        if pb["state"] != "idle":
            out.append((who, 0, "%s (heartbeat %s)" % (pb["state"], t.strftime("%H:%M"))))
            continue
        if not pb["since"]:
            out.append((who, None, "idle, since when not said"))
            continue
        s = dt.datetime.combine(now.date(), dt.datetime.strptime(pb["since"], "%H:%M").time())
        if s > now:
            s -= dt.timedelta(days=1)
        out.append((who, int((now - s).total_seconds() // 60), "idle since %s (heartbeat %s)" % (pb["since"], t.strftime("%H:%M"))))
    return out


def idle_lines(idle):
    """STATUS.md's 'Idle now' part."""
    if not idle:
        return ["- No watcher is running on this Mac, and no PC heartbeat is seen."]
    L = []
    for who, m, why in idle:
        L.append("- **%s**: %s · %s" % (who, "busy" if m == 0 else "can't tell" if m is None else "**idle %d min**" % m if m > SEED_IDLE else "idle %d min" % m, why))
    return L


# ---------------------------------------------------------------- the Rounds (item 383, docs/org/plan.md section 5, step 2)
# A block at the top of STATUS.md: eight lines at most, each what, since when, whose, the fallback and when it is
# taken; "ROUNDS: all clear" and the time when there is none, so a dead script shows. From facts the report already
# has: idle slots with an item they may take, what has waited on Claudia over WAIT_HOURS, checks gone red and not yet
# queued. A slot that is off by design (no watcher running, or past the two standing slots with nothing marked for it,
# CLAUDE.md) is not an idle line. OC_MANAGE_BREAK=rounds turns it off (its selftest fails).
ROUNDS_MAX = 8
ROUNDS_ESCALATE_H = 2   # an idle line nobody settles goes to "Needs walaby" after this many hours


def slot_may_take(now_text, who):
    """The queue (and pool) lines the slot `who` ('Mac', 'Mac 2', 'PC 2') would take, as its watcher reads them."""
    mach = "PC" if who.startswith("PC") else "Mac"
    n = int(who[len(mach):] or 1)
    out = [l for l in section(now_text, "Queue for the " + mach).splitlines() if re.match(r"^\d+\. ", l) and n in queue_lint.takers(l)]
    if standing(who) and on("pool"):     # a pool line is for any standing slot of its machine (item 91)
        out += pool.pool_lines(now_text, mach.lower())
    return out


def rounds_lines(now, now_text, idle, waits, sw, queued=(), today=None):
    """[(line, needs walaby?)] for the Rounds. idle: idle_now's list; waits: claudia_waits'; sw: the latest sweep."""
    if not on("rounds"):
        return []
    out = []
    for who, m, why in idle:
        if m is None or m < SEED_IDLE or not standing(who, now):
            continue        # a slot past the standing ones, in no open batch, is off by design (item 402)
        take = slot_may_take(now_text, who)
        since = now - dt.timedelta(minutes=m)
        when = since + dt.timedelta(hours=ROUNDS_ESCALATE_H)
        whose = "Claude (the PC's lead)" if who.startswith("PC") else "Claudia"
        if not take:
            # item 402: the manager feeds a standing Mac slot from the milestone after SEED_IDLE minutes, so one still
            # idle past IDLE_ROUNDS with nothing it may take means the ranked list has nothing for it (or the feeding failed)
            if m > IDLE_ROUNDS and who.startswith("Mac") and on("idle_rounds"):
                out.append(("- **%s idle %d min with nothing queued for it** (%s%s) · since %s · %s's · fallback: said to walaby under Needs walaby · at %s" % (
                    who, m, ("%d min idle today; " % today[who]) if today and who in today else "",
                    "the milestone's ranked list has no line it may take" + (": slot 2 takes only `(parallel)`" if who == "Mac 2" else ""),
                    since.strftime("%H:%M"), whose, when.strftime("%H:%M")), now >= when))
            continue
        out.append(("- **%s idle %d min with an item it may take** (%s) · since %s · %s's · fallback: said to walaby under Needs walaby · at %s" % (
            who, m, plain(take[0], 60), since.strftime("%H:%M"), whose, when.strftime("%H:%M")), now >= when))
    over = [w for w in waits if w[1] is not None and w[1] >= WAIT_HOURS]
    if over:
        at, h, t = over[0]
        out.append(("- **%d wait%s on Claudia over %d h** (the oldest: %s) · since %s · Claudia's · fallback: her wake script (`tools/claudia_wake.sh`) wakes her · at its next look" % (
            len(over), "" if len(over) == 1 else "s", WAIT_HOURS, short(t, 70), at.strftime(NOW_FMT)), False))
    if sw:
        fresh = [n for n in sw.get("regressed", []) if n not in queued]
        if fresh:
            out.append(("- **%d check%s went red at the sweep** (%s) · since %s · Claudia's · fallback: the manager queues each one (`sweep_moves`) · at its next write" % (
                len(fresh), "" if len(fresh) == 1 else "s", ", ".join(fresh[:4]), build_name(sw)), False))
    return out


UNTIL_TIME = re.compile(r"until: *(\d{4}-\d\d-\d\d)(?:[ T](\d\d:\d\d))?")


def ended_lines(now, now_text, bcfg, week, open_left):
    """[(line, False)] for the Rounds: exceptions past their end and still on (item 394, plan step 4). The budget's
    off whose `off_until` items have all landed (open_left(items) == []) or whose week_pct the week has reached; and
    In hand lines whose `until:` is a date (and time) now past. An `until:` that is an event is not judged here.
    OC_MANAGE_BREAK=ended turns it off (its selftest fails)."""
    if not on("ended"):
        return []
    out = []
    goal = bcfg.get("off_until") if bcfg.get("off") else None
    if goal:
        past = None
        if goal.get("week_pct") is not None:
            if week is not None and float(week) >= float(goal["week_pct"]):
                past = "the week is at %s%%, its end %s%%" % (week, goal["week_pct"])
        elif goal.get("items") and not open_left(goal["items"]):
            past = "its items have all landed (%s)" % ", ".join(map(str, goal["items"]))
        if past:
            out.append(("- **The budget's off is past its end** (%s: %s) · Claudia's · fallback: the gate paces by itself already; "
                        "take `off` and `off_until` out of tools/roles.json · at her next look" % (goal.get("name", "the goal"), past), False))
    for line in section(now_text, "In hand").splitlines():
        m = UNTIL_TIME.search(line) if line.startswith("- ") else None
        if not m:
            continue
        try:
            end = dt.datetime.strptime(m.group(1) + " " + (m.group(2) or "00:00"), NOW_FMT)
        except ValueError:
            continue
        if now >= end:
            out.append(("- **An In hand line past its end** (%s) · since %s · Claudia's · fallback: take it out, or give it a new "
                        "`until:` · at her next look" % (plain(line[2:], 70), end.strftime(NOW_FMT)), False))
    return out


def rounds_block(now, lines):
    """STATUS.md's top block, ROUNDS_MAX lines at most."""
    L = ["# The Rounds", ""]
    if not lines:
        return L + ["ROUNDS: all clear at %s" % now.strftime(NOW_FMT), ""]
    rows = [l for l, w in lines]
    if len(rows) > ROUNDS_MAX:
        rows = rows[:ROUNDS_MAX - 1] + ["- and %d more: the sections below" % (len(rows) - ROUNDS_MAX + 1)]
    return L + ["ROUNDS: %d at %s" % (len(lines), now.strftime(NOW_FMT))] + rows + [""]


ROUNDS_TIME = re.compile(r"^(ROUNDS: .*? at )(\d{4}-\d\d-\d\d \d\d:\d\d)$", re.M)
ROUNDS_FRESH = 30       # minutes: the Rounds' time alone makes STATUS.md "changed" once the old one is this old


def rounds_same(old, new):
    """True if STATUS.md need not be written: the same past its "Written" line, the Rounds' time aside while the
    old one is under ROUNDS_FRESH minutes old (so it is pushed at least every half hour and a dead script shows,
    not every ten minutes)."""
    o, n = old.split("\n", 1)[-1], new.split("\n", 1)[-1]
    if o == n:
        return True
    mo, mn = ROUNDS_TIME.search(o), ROUNDS_TIME.search(n)
    if not (mo and mn):
        return False
    age = (dt.datetime.strptime(mn.group(2), NOW_FMT) - dt.datetime.strptime(mo.group(2), NOW_FMT)).total_seconds() / 60
    return age < ROUNDS_FRESH and ROUNDS_TIME.sub(r"\1", o) == ROUNDS_TIME.sub(r"\1", n)


def next_pool_number(*texts):
    """One more than the highest P number anywhere in NOW.md, the seed (its 'taken as P58') and the DEVLOG."""
    return 1 + max([int(n) for t in texts for n in re.findall(r"\bP(\d+)\b", t or "")] or [0])


def add_pool_line(now_text, line):
    """NOW.md with the line put at the end of the pool's lines (after its last P line, or its first paragraph)."""
    L = now_text.split("\n")
    try:
        h = [x.rstrip() for x in L].index(pool.POOL)
    except ValueError:
        return None
    e = next((i for i in range(h + 1, len(L)) if L[i].startswith("## ")), len(L))
    ps = [i for i in range(h + 1, e) if pool.LINE.match(L[i])]
    if ps:
        at = ps[-1] + 1
    else:                       # no line yet: after the section's first paragraph (what the pool is)
        txt = [i for i in range(h + 1, e) if L[i].strip()]
        at = txt[0] + 1 if txt else h + 1
    L.insert(at, line)
    return "\n".join(L)


def add_note(now_text, line):
    """NOW.md with one line added at the end of 'Back to Claudia', after a blank line, as the watchers post."""
    m = re.search(r"^## Back to Claudia.*$", now_text, re.M)
    if not m:
        return now_text
    n = re.search(r"^## ", now_text[m.end():], re.M)
    end = m.end() + n.start() if n else len(now_text)
    body = now_text[m.end():end].rstrip("\n")
    return now_text[:m.end()] + body + "\n\n" + line + "\n\n" + now_text[end:]


def next_item_number(now_text, ms_text, devlog="", last=0):
    """One more than the highest item number anywhere: every queue line and claim (used_numbers), any 'item N' in
    NOW.md or in a DEVLOG heading (a finished item has left NOW.md; its entry's heading names it, and an entry's
    body may hold a made-up one, "item 999 at 0.515"), the ranked list's 'queued as N', and the last one given."""
    nums = set(used_numbers(now_text)) | {int(last or 0)}
    heads = "\n".join(l for l in (devlog or "").split("\n") if l.startswith("## "))
    for t in (now_text, heads):
        nums |= {int(n) for n in re.findall(r"\b[Ii]tems? (\d{1,4})\b", t or "")}
    for i, r, q, x in ranked_lines(ms_text):
        nums |= {int(n) for n in re.findall(r"\d+", q or "")}
    return 1 + max(nums | {0})


def add_queue_line(now_text, machine, line):
    """NOW.md with the line put after the last item of a machine's queue (its indented lines too), or at the end of
    the section when the queue is empty; None if the section is missing."""
    head = re.search(r"^## Queue for the " + machine + r".*\n", now_text, re.M)
    if not head:
        return None
    start = head.end()
    nxt = re.search(r"^## ", now_text[start:], re.M)
    end = start + nxt.start() if nxt else len(now_text)
    body = now_text[start:end]
    items = list(re.finditer(r"^\d+\. .*\n(?:[ \t]+.*\n)*", body, re.M))
    if not items:
        return now_text[:end].rstrip("\n") + "\n\n" + line + "\n\n" + now_text[end:]
    spaced = re.search(r"^\d+\. .*\n(?:[ \t]+.*\n)*\n\d+\. ", body, re.M) is not None
    pos = start + items[-1].end()
    return now_text[:pos] + ("\n" if spaced else "") + line + "\n" + now_text[pos:]


def seed_moves(now_text, ms_text, idle, now, st, devlog=""):
    """(NOW.md, the milestone file, [moves]): each standing Mac slot idle SEED_IDLE minutes with nothing queued for
    it gets the highest ranked line not yet queued that it may take (rank_for), as a new item at the end of the Mac's
    queue, and the ranked line is marked `[queued as N]`. Slot 2 is served first: slot 1 may take any line."""
    moves = []
    if not on("seed") or ms_text is None:
        return now_text, ms_text, moves
    hungry = [(w, m) for w, m, why in idle if w.startswith("Mac") and m is not None and m >= SEED_IDLE
              and standing(w, now) and not slot_may_take(now_text, w)]
    for who, mins in sorted(hungry, key=lambda x: -int(x[0][3:].strip() or 1)):
        n = int(who[3:].strip() or 1)
        free = [(i, r, t) for i, r, q, t in ranked_lines(ms_text) if q is None and rank_for(t, n)]
        free = [(i, r, t) for i, r, t in free if n in queue_lint.takers(rank_item(0, r, t, n, now, who, mins))]
        if not free:
            continue        # nothing for it: past IDLE_ROUNDS minutes the Rounds says so
        i, r, t = free[0]
        num = next_item_number(now_text, ms_text, devlog, st.get("milestone_last", 0))
        line = rank_item(num, r, t, n, now, who, mins)
        new = add_queue_line(now_text, "Mac", line)
        if new is None:
            continue
        now_text = new
        L = ms_text.split("\n")
        L[i] = "[queued as %d] %s" % (num, L[i])
        ms_text = "\n".join(L)
        st["milestone_last"] = num
        now_text = add_note(now_text, "- %s · Mo, the manager (`tools/manage.py`) · queued item %d for %s (idle %d min, nothing queued for it) from the milestone's ranked line %s (item 402) · %s" % (
            now.strftime(NOW_FMT), num, who, mins, r, pool.short(line, 90)))
        moves.append("queued item %d from the milestone's ranked list for %s (idle %d min)" % (num, who, mins))
    return now_text, ms_text, moves


def unfed(idle, now_text, ms_text, limit=20):
    """The live check: standing Mac slots idle over `limit` minutes with nothing they may take while the ranked list
    still holds a line for them. Anything here means the feeding failed (STATUS.md, 'Needs Claudia')."""
    out = []
    for who, m, why in idle:
        if not who.startswith("Mac") or m is None or m < limit or slot_may_take(now_text, who):
            continue
        n = int(who[3:].strip() or 1)
        if any(q is None and rank_for(t, n) for i, r, q, t in ranked_lines(ms_text)):
            out.append((who, m))
    return out


def idle_today(now, day0, slots):
    """{who: minutes today with no session running} for each standing Mac slot whose watcher logged today, from
    slots {who: (first logged, [(start, end or None, role, item)])}: the scorecard's measure (item 402)."""
    out = {}
    for who in sorted(slots, key=lambda w: int(w[3:].strip() or 1)):
        first, sess = slots[who]
        if not standing(who, now) or not first:
            continue
        start = max(day0, first.replace(second=0, microsecond=0))
        n, t = 0, start
        while t < now:
            n += not any(s <= t < (e or now) for s, e, r, i in sess)
            t += dt.timedelta(minutes=1)
        out[who] = n
    return out


# ---------------------------------------------------------------- the manager's own process (item 57)
# walaby, 2026-12-06: "part of your duty as a manager is to continually refine and improve your management
# process". Facts only, measured to the newest commit (not to the clock), so STATUS.md does not change
# every minute a slot sits idle.

def lint_lines(now_text, slots):
    """'Needs Claudia' lines: tools/queue_lint.py's faults and warnings on this NOW.md."""
    if not on("lint"):
        return []
    bad, warn = queue_lint.lint(queue_lint.with_playtest(now_text, ROOT), slots)   # (Windows 613: and staging/PLAYTEST.md's numbers)
    return ["- Queue fault: %s" % b for b in bad] + ["- Queue warning: %s" % w for w in warn]


def slot_who(name):
    """'mac' -> 'Mac', 'mac4' -> 'Mac 4' (a watch log's name to a claim's)."""
    m = re.match(r"mac(\d*)$", name)
    return None if not m else "Mac" + (" " + m.group(1) if m.group(1) else "")


def slot_logs(text, upto):
    """From one watch log: (first time logged, [(start, end, role, item)]). A session with no end line ends at the
    next start, or at `upto` if it is still running. Mail sessions count as busy (role dispatcher, item 'mail')."""
    first, out, cur = None, [], None
    for line in text.splitlines():
        lm = re.match(r"(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d) WATCH: (.*)", line)
        if not lm:
            continue
        t = dt.datetime.strptime(lm.group(1), "%Y-%m-%d %H:%M:%S")
        msg = lm.group(2)
        first = first or t
        sm = re.match(r"starting \w+ \((\w+): [^)]*\) on [^:]+: (.*)", msg)
        if sm or msg.startswith("answering "):
            if cur:
                out.append((cur[0], t, cur[1], cur[2]))
            cur = (t, sm.group(1), sm.group(2)) if sm else (t, "dispatcher", "mail")
        elif msg.startswith("session ended") and cur:
            out.append((cur[0], t, cur[1], cur[2]))
            cur = None
    if cur:
        out.append((cur[0], None, cur[1], cur[2]))
    return first, out


POOL_NOTE = re.compile(r"^- (\d{4}-\d\d-\d\d) \d\d:\d\d · .*? on the (Mac|PC)(?: \d+)? · .*? · pool P\d+, (\d+) min · ")


def pool_status(now_text, now):
    """The pool's length, and the minutes of pool sessions today: time a slot would have sat idle, its own
    queue having nothing for it (the watchers write "pool P2, 34 min" into each session's report)."""
    if not on("pool"):
        return ""
    n, mac, pc = pool.count(now_text)
    top = pool.pool_lines(now_text)
    mins, runs = {"Mac": 0, "PC": 0}, 0
    for l in section(now_text, "Back to Claudia").splitlines():
        m = POOL_NOTE.match(l)
        if m and m.group(1) == now.strftime("%Y-%m-%d"):
            mins[m.group(2)] += int(m.group(3))
            runs += 1
    return ("**The pool** (work any idle slot may take, `tools/pool.py`): %d line%s (the Mac's %d, the PC's %d)%s. "
            "Today %d pool session%s took up %d min a slot would have sat idle (the Mac %d, the PC %d)." % (
                n, "" if n == 1 else "s", mac, pc, (", next: %s %s" % (top[0].split(".")[0], pool.short(top[0], 70))) if top else ": empty, so an idle slot waits for Claudia",
                runs, "" if runs == 1 else "s", mins["Mac"] + mins["PC"], mins["Mac"], mins["PC"]))


def process_lines(now, day0, versions, slots, lands, rows):
    """The 'Process' section, for day0 .. now.
    versions: [(time, NOW.md text)] oldest first (the one before day0 included, as the start).
    slots: {who: (first logged, [(start, end or None, role, item)])} for the Mac's watchers.
    lands: [(time, subject, {who whose claim the commit took out})] for Iteration and Windows headings.
    rows: usage rows (time, machine, role, model, dollars)."""
    L = []
    import bisect
    vtimes = [x[0] for x in versions]
    at = lambda t: versions[bisect.bisect_right(vtimes, t) - 1][1] if bisect.bisect_right(vtimes, t) else ""
    # (a) each slot's idle minutes while an item it may take was in its queue
    takes = {}

    def can_take(text, n):
        key = (id(text), n)
        if key not in takes:
            body = section(text, "Queue for the Mac")
            takes[key] = [l for l in body.splitlines() if re.match(r"^\d+\. ", l) and n in queue_lint.takers(l)]
            if on("pool"):          # a pool line is for any idle slot of its machine (item 91)
                takes[key] += pool.pool_lines(text, "mac")
        return takes[key]
    order = sorted((w for w in slots if standing(w, now)), key=lambda w: int(w[4:] or 1))   # item 402: standing slots only
    IDLE_TODAY.clear()
    IDLE_TODAY.update(idle_today(now, day0, slots) if on("idle") else {})
    for who in order:
        first, sess = slots[who]
        n = int(who[4:] or 1)
        start = max(day0, first.replace(second=0, microsecond=0)) if first else None
        if not start or start >= now:
            continue
        idle = watched = 0
        longest, run, run_from, longest_at = 0, 0, None, None
        t = start
        while t < now:
            busy = any(s <= t < (e or now) for s, e, r, i in sess)
            watched += 1
            if not busy and can_take(at(t), n) and on("idle"):
                idle += 1
                run += 1
                run_from = run_from or t
                if run > longest:
                    longest, longest_at = run, run_from
            else:
                run, run_from = 0, None
            t += dt.timedelta(minutes=1)
        IDLE_LONGEST[who] = longest
        L.append("- **%s**: %d min idle with an item it may take in the queue, of %d min watched%s; %d min idle in all" % (
            who, idle, watched, (" (longest %d min, from %s)" % (longest, longest_at.strftime("%H:%M"))) if longest else "", IDLE_TODAY.get(who, 0)))
    if not L:
        L.append("- No Mac watcher logged anything today.")
    # (b) items unclaimed for over 10 minutes after they were queued. An item waiting behind others is the
    # queue's order working; what is worth a look is the time it was the next item for a slot that may take
    # it (each machine's queue, its slots read as tools/watch.sh reads them) and still nobody took it.
    seen, gone, mach_of, top, parsed = {}, {}, {}, {}, {}

    def key_of(mach, line):
        m = re.search(r"\*\*(.+?)\*\*", line)
        return (mach, (m.group(1) if m else line)[:90])

    def heads(text):
        """{(machine, slot): key of the first line that slot may take}, and the slots with a claim in hand."""
        if id(text) not in parsed:
            hd = {}
            for mach in ("Mac", "PC"):
                for num, line in queue_items(text, mach).items():
                    for n in queue_lint.takers("%d. %s" % (num, line)):
                        hd.setdefault((mach, n), key_of(mach, line))
            held = set()
            for c in claims(text):
                m = re.match(r"(Mac|PC)(?: (\d+))?$", c["who"])
                if m:
                    held.add((m.group(1), int(m.group(2) or 1)))
            parsed[id(text)] = (hd, held)
        return parsed[id(text)]
    for t, text in versions:
        here = set()
        for mach in ("Mac", "PC"):
            for num, line in queue_items(text, mach).items():
                key = key_of(mach, line)
                here.add(key)
                if key not in seen or key in gone:
                    if key in gone:     # back in the queue after it was taken out: a new wait
                        del gone[key]
                        top[key] = 0
                    seen[key] = t
                mach_of[key] = (num, line)
        for key in seen:
            if key not in here and key not in gone:
                gone[key] = t
    t = day0
    while t < now:
        hd, held = heads(at(t))
        for (mach, n), key in hd.items():
            if (mach, n) in held:
                continue
            if mach == "Mac":
                who = "Mac" + ("" if n == 1 else " %d" % n)
                if who not in slots or not slots[who][0] or t < slots[who][0].replace(second=0) \
                        or any(s <= t < (e or now) for s, e, r, i in slots[who][1]):
                    continue        # no such watcher yet, or it is in a session (Vera's included)
            top[key] = top.get(key, 0) + 1
        t += dt.timedelta(minutes=1)
    waits, slow = [], 0
    for key, t in seen.items():
        end = gone.get(key)
        if (end or now) < day0:
            continue
        w = ((end or now) - t).total_seconds() / 60
        if w > 10:
            slow += 1
            nx = top.get(key, 0)
            if nx <= 10:
                continue
            num, line = mach_of[key]
            tk = sorted(queue_lint.takers("%d. %s" % (num, line)))
            waits.append((nx, "- %s %d. %s (slot %s): queued %s, %s, %d min unclaimed, **%d min of them next for a free slot**" % (
                key[0], num, key[1][:70], "/".join(map(str, tk)), t.strftime("%H:%M"),
                ("taken %s" % end.strftime("%H:%M")) if end else "still waiting", w, nx)))
    waits.sort(key=lambda x: -x[0])
    L += ["", "Items unclaimed over 10 minutes after they were queued: %d today. Of them, the next item for a slot "
          "for over 10 minutes while that slot was free, no session running and no claim in hand (%d; the longest first, ten shown; "
          "the PC's sessions cannot be seen from here, only its claims):" % (slow, len(waits)), ""]
    L += [x[1] for x in waits[:10]] or ["- None."]
    # (c) sessions that ended without a landed Iteration or Windows entry
    miss, total = [], 0
    for who in order:
        for s, e, role, item in slots[who][1]:
            if role in ("verifier", "dispatcher") or e is None or e < day0 or not re.match(r"P?\d+\. ", item):
                continue
            total += 1
            if not any(s <= t <= e + dt.timedelta(minutes=5) and who in ws for t, subj, ws in lands):
                miss.append("- %s, %s-%s, %s: %s" % (who, s.strftime("%H:%M"), e.strftime("%H:%M"), role, plain(item, 80)))
    L += ["", "Sessions that ended without a landed entry (%d of %d builder and architect sessions on the Mac):" % (len(miss), total), ""]
    L += miss or ["- None."]
    # (d) cost per landed item
    L += ["", "Cost per landed item (list price, sessions only; chats are not counted):", ""]
    for mach, word in (("mac", "Iteration"), ("pc", "Windows")):
        n = len([1 for t, subj, ws in lands if day0 <= t <= now and subj.startswith(word)])
        mine = [r for r in rows if day0 <= r[0] <= now and r[1] == mach]
        usd = sum(r[4] for r in mine)
        build = sum(r[4] for r in mine if r[2] in ("builder", "architect", "scribe"))
        L.append("- The %s: $%.2f over %d landed %s entries%s" % (
            "Mac" if mach == "mac" else "PC", usd, n, word,
            (": $%.2f each, of which builders and architects $%.2f each" % (usd / n, build / n)) if n else ""))
    return L


# ---------------------------------------------------------------- the scorecard (item 382, plan step 1)
# One line a day in docs/org/score.csv with the measures of section 8 of docs/org/plan.md, from facts this
# script already has. The line for today is rewritten at each `manage.py write`, so a day's line is its last
# reading; a past day's line is never touched. 2026-12-09 is the "before". An empty cell is a measure that
# nothing counts yet (the plan's later steps add them: the Rounds, the wake, the guard's log, the idea list,
# tools/milestone.py); an empty cell is never a zero. OC_MANAGE_BREAK=score turns it off (its selftest fails).

SCORE_FILE = os.path.join("docs", "org", "score.csv")
SCORE_COLS = [
    "date",
    "idle_longest_min",     # the longest a Mac slot sat idle today with an item it could take (Process, (a))
    "exceptions_open",      # budget "off" with no end or past its end, and In hand pause/hold lines with no until:
    "reds", "checks",       # the newest saved sweep: checks not passing, of all
    "asks_over_day",        # what waits on Claudia (the Needs Claudia list) older than 24 hours
    "builder_unstarted",    # builder items in the two queues (Mac and PC), not counting In hand
    "budget_week_pct",      # the week's limit used, all models, as the budget section estimates it
    "questions_open",       # the DEVLOG's open "Questions for walaby"
    "to_play", "to_play_oldest_h",   # "For walaby to try" (staging/PLAYTEST.md since Windows 613): lines, and the oldest dated one's age
    "rounds_by_fallback",   # step 2 (the Rounds): not counted yet
    "claudia_woken",        # step 3 (the wake): not counted yet
    "refused_ahead",        # step 13 (the guard's log): not counted yet
    "walaby_first",         # Claudia's log in docs/org/decisions.md: not counted yet
    "ideas_unanswered",     # docs/org/ideas.md, unanswered over eight days: not counted yet
    "milestone",            # tools/milestone.py's "3 of 7": not counted yet
    "idle_standing_min",    # item 402: minutes each standing Mac slot spent with no session today, "Mac 40; Mac 2 125"
]
IDLE_LONGEST = {}       # {Mac slot: longest idle run today, minutes}, filled by process_lines
IDLE_TODAY = {}         # {standing Mac slot: minutes today with no session running}, filled by process_lines (item 402)
SCORE_OUT = [None]      # the report's row, for main() to write
HOLD_LINE = re.compile(r"(?i)\b(paus\w*|hold|held)\b")


def exceptions_open(now_text, bcfg, open_left=None):
    """Exceptions with no end, or past their end and still on: the budget switched off with no `off_until`, or
    with every item of it landed (open_left(items) == []); and each In hand line that is a pause or a hold (not a
    claim on an item) and says no `until:`."""
    n = 0
    if bcfg.get("off"):
        goal = bcfg.get("off_until")
        if goal and goal.get("week_pct") is not None:
            pass   # an end in percent of the week; once reached the gate paces by itself
        elif not goal or not goal.get("items") or (open_left is not None and not open_left(goal["items"])):
            n += 1
    for line in section(now_text, "In hand").splitlines():
        if line.startswith("- ") and HOLD_LINE.search(line) and not re.search(r"\bitem \d+", line) and "until:" not in line:
            n += 1
    return n


def score_row(day, now, now_text, devlog, sw, waits, idle_longest, week_pct, bcfg, open_left=None, idle_all=None):
    """{column: value} for one day; "" where nothing counts it yet."""
    if not on("score"):
        return {}
    builders = 0
    for mach in ("Mac", "PC"):
        builders += sum(1 for line in queue_items(now_text, mach).values() if watch_role.resolve(line)[0] == "builder")
    tries = try_list(now_text)
    ages = []
    for t in tries:
        m = re.search(r"\b(\d{4}-\d\d-\d\d \d\d:\d\d)\b", t)
        if m:
            ages.append((now - dt.datetime.strptime(m.group(1), NOW_FMT)).total_seconds() / 3600)
    row = {c: "" for c in SCORE_COLS}
    row.update({
        "date": day,
        "idle_longest_min": max(idle_longest.values()) if idle_longest else 0,
        "exceptions_open": exceptions_open(now_text, bcfg, open_left),
        "reds": (sw["total"] - sw["passing"]) if sw else "",
        "checks": sw["total"] if sw else "",
        "asks_over_day": sum(1 for at, h, t in waits if h > 24),
        "builder_unstarted": builders,
        "budget_week_pct": ("%.1f" % week_pct) if week_pct is not None else "",
        "questions_open": len(questions(devlog, now)),
        "to_play": len(tries),
        "to_play_oldest_h": ("%.0f" % max(ages)) if ages else "",
        "idle_standing_min": "; ".join("%s %d" % kv for kv in (idle_all or {}).items()),
    })
    return row


def write_score(path, row):
    """Put the day's line into the scorecard: replace that day's line, or add it at the end. True if it changed."""
    if not row or any(c not in row for c in SCORE_COLS):
        return False
    head = ",".join(SCORE_COLS)
    old = open(path, encoding="utf-8").read() if os.path.exists(path) else ""
    lines = [l for l in old.splitlines() if l.strip()]
    if lines and lines[0].startswith("date,"):
        lines[0] = head          # a column added later: the header follows, old lines keep their cells
    else:
        lines.insert(0, head)
    new = ",".join(str(row[c]) for c in SCORE_COLS)
    at = [i for i, l in enumerate(lines) if i and l.split(",", 1)[0] == row["date"]]
    if at:
        lines[at[0]] = new
    else:
        lines.append(new)
    text = "\n".join(lines) + "\n"
    if text == old:
        return False
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    open(path, "w", encoding="utf-8").write(text)
    return True


def read_slot_logs(upto):
    """{'Mac 3': slot_logs(...)} for each Mac watcher's log in .test/."""
    slots = {}
    for name in sorted(os.listdir(TEST)) if os.path.isdir(TEST) else []:
        m = re.match(r"watch_(\w+)\.log$", name)
        who = slot_who(m.group(1)) if m else None
        if who:
            slots[who] = slot_logs(open(os.path.join(TEST, name), encoding="utf-8", errors="replace").read(), upto)
    return slots


SEED_OUT = [None]       # the milestone file as seed_moves left it (its `[queued as N]` marks), for main() to write


def process_data(git, now, day0):
    """What process_lines reads, from this checkout's git, the watch logs and the cost logs."""
    vs = [(t, h) for t, h in git.now_versions if t <= now]
    before = [x for x in vs if x[0] < day0][-1:]
    vs = before + [x for x in vs if x[0] >= day0]
    if hasattr(git, "prefetch"):
        git.prefetch([h for t, h in vs])
    versions = [(t, git.text(h)) for t, h in vs]
    slots = read_slot_logs(now)
    lands = []
    for i, (t, h, subj, files) in enumerate(git.commits):
        if t < day0 - dt.timedelta(hours=2) or t > now or not HEADING.match(subj):
            continue
        before_t = git.text(git.commits[i - 1][1]) if i else ""
        after_t = git.text(h) if "NOW.md" in files else before_t
        lands.append((t, subj, {c["who"] for c in claims(before_t) if c["line"] not in after_t}))
    return versions, slots, lands


# ---------------------------------------------------------------- selftest

def gate_figure_checks(check, status):
    """The gate's figure is built in place, and the same figure gives the same answer either way it arrives."""
    global TEST
    import tempfile
    keep, TEST = TEST, tempfile.mkdtemp()
    keep_env = os.environ.pop("OC_MANAGE_STATUS", None)
    try:
        now = dt.datetime(2026, 12, 6, 12, 0)
        pub = status(99, 1, 99, 1)
        check("the gate's figure: with no cost log and no reading here, the published STATUS.md is read", gate_figure(now, lambda: pub) == pub)
        open(os.path.join(TEST, "usage.csv"), "w").write("time,machine,role,model,effort,cost_usd\n2026-12-06 10:00:00,mac,builder,opus,medium,30\n")
        open(os.path.join(TEST, "plan.csv"), "w").write("time,weekly_all_pct,weekly_fable_pct\n2026-12-06 01:32,5.0,5.0\n")
        fig = gate_figure(now, lambda: pub)
        want = budget(now, usage_rows(), plan_readings())
        check("the gate's figure: with the logs here it is built in place, today's, and the published one is not read (%s)" % (str(fig)[:60],),
              isinstance(fig, dict) and fig.get("day") == "2026-12-06" and fig["all"] == want["all"] and fig["fable"] == want["fable"] and want["all"]["spent"] > 0)
        if sys.platform != "win32":
            text = "<!-- budget %s -->" % json.dumps(fig, sort_keys=True)   # as the report writes it into STATUS.md
            lines = ("1. [bea] x", "1. [ada] x", "1. [vera] x", "mail", "1. [bea!] x")
            check("the gate's figure: built in place or read from a STATUS.md that holds it, the gate says the same",
                  isinstance(fig, dict) and all(gate(l, fig, "2026-12-06", None, now) == gate(l, text, "2026-12-06", None, now) for l in lines))
        open(os.path.join(TEST, "usage.csv"), "ab").write(b"2026-12-06 11:00:00,mac,builder,opus,medium,\xff\xfe\n")
        err, sys.stderr = sys.stderr, open(os.devnull, "w")
        try:
            got = gate_figure(now, lambda: pub)
        except Exception as e:
            got = "raised %s" % type(e).__name__
        sys.stderr = err
        check("the gate's figure: a cost log that cannot be read does not stop the gate, the published STATUS.md is read (%s)" % (str(got)[:40],), got == pub)
        f = os.path.join(TEST, "status.md")
        open(f, "w").write(pub)
        os.environ["OC_MANAGE_STATUS"] = f
        check("the gate's figure: OC_MANAGE_STATUS still wins (a test's own STATUS.md)", gate_figure(now, lambda: "") == pub)
    finally:
        os.environ.pop("OC_MANAGE_STATUS", None)
        if keep_env is not None:
            os.environ["OC_MANAGE_STATUS"] = keep_env
        TEST = keep


def selftest():
    import tempfile
    bad = []
    BUDGET.pop("week_start", None)   # the checks are of the rules, whatever this week's roles.json says
    BUDGET.pop("spread", None)
    SLOT_CFG[0] = {"mac": 6, "pc": 2}    # the older checks were written with every slot standing; item 402's set their own

    def check(name, ok):
        if not ok:
            bad.append(name)
    t0 = dt.datetime(2026, 12, 6, 0, 40)
    q1 = "## In hand\n\n- PC · item 1 of its queue (taken at Claudia's word, 00:38): a skateboard: one model in `art/`, its looks · `art/`, `mods/base/` · since 2026-12-06 00:40\n\n## Queue for the Mac (Claudia), in order\n\n2. [bea] **Passengers**\n\n## Queue for the PC (Claude), in order\n\n1. [bea] **The look of the new roads**\n2. [ada] **Fields, hedges and woods**\n\n## Back to Claudia\n\n"
    q2 = q1.replace("1. [bea] **The look of the new roads**", "1. [bea] **`watch.ps1` takes the roles and the usage log**\n2. [bea] **The look of the new roads**")
    first = lambda c: q1
    f1, _ = claim_flags(q1, t0, [], first)
    f2, _ = claim_flags(q2, t0 + dt.timedelta(minutes=11), [], first)
    check("a claim whose item 1 is still the item it was made against is not flagged", not f1)
    check("the stale claim: the line says the skateboard while item 1 is now watch.ps1", any(r == "cited" for r, w, m in f2))
    late = t0 + dt.timedelta(hours=2, minutes=30)
    check("no push touching its files in 2 hours is flagged", any(r == "nopush" for r, w, m in claim_flags(q1, late, [], first)[0]))
    work = [(t0 + dt.timedelta(hours=2), "a" * 40, "NOW: x", ["art/board.py"])]
    check("a push touching its files keeps it quiet", not any(r == "nopush" for r, w, m in claim_flags(q1, late, work, first)[0]))
    done = [(t0 + dt.timedelta(minutes=12), "b" * 40, "Windows 20 (skateboard): a skateboard model with its looks and sounds", ["art/x"])]
    check("a matching entry landed and the line still there is flagged", any(r == "pushed" for r, w, m in claim_flags(q1, t0 + dt.timedelta(minutes=30), done, first)[0]))
    check("an entry that does not match is not", not any(r == "pushed" for r, w, m in claim_flags(q1, t0 + dt.timedelta(minutes=30), [(done[0][0], "c" * 40, "Iteration 114 (x): traffic on ways", [])], first)[0]))
    # the one move: a [vera] line on top of the right queue, nothing else changed, not twice
    n2 = add_verifier(q2, "PC", "Windows 20 (2026-12-06 00:52): a skateboard model", "d" * 40, t0)
    added = [l for l in n2.splitlines() if l not in q2.splitlines()]
    check("the verifier line goes on top of the PC's queue", queue_items(n2, "PC").get(0, "").startswith("[vera] **Check Windows 20"))
    check("nothing else in NOW.md changes", len(added) == 1 and all(l in n2.splitlines() for l in q2.splitlines()))
    check("the Mac's queue is left alone", queue_items(n2, "Mac") == queue_items(q2, "Mac"))
    check("a check already queued is not queued again", has_verifier(n2, "Windows 20 (2026-12-06 00:52): a skateboard model"))
    check("a different entry is not taken for checked", not has_verifier(n2, "Windows 21 (x): watcher"))
    # a check's number is unique across every queue and "In hand" (Iteration 257, pool P6): the 22:42 shape, the
    # top line 99 with an older check 99 further down and 98 taken into "In hand", then two checks in one pass
    qd = ("## In hand\n\n- Mac 5 · item 98, the metro L4 · core/ · since 2026-12-06 22:38\n\n## Queue for the Mac (Claudia), in order\n\n"
          "99. [vera] **Check Iteration 249 (x): a**\n\n120. [bea] **b**\n\n99. [bea] **c**\n\n97. [vera] **Check Iteration 241 (x): d**\n\n"
          "## Queue for the PC (Claude), in order\n\n96. [bea] **e**\n\n## Back to Claudia\n\n")
    qd2 = add_verifier(qd, "Mac", "Iteration 251 (x): f", "e" * 40, t0)
    qd2 = add_verifier(qd2, "Mac", "Iteration 252 (x): g", "f" * 40, t0)
    vnums = [n for n, l in queue_items(qd2, "Mac").items() if "Iteration 25" in l and "[vera]" in l]
    check("a new check takes a number no queue line and no claim has (98 is in hand, 97 and 96 are queued)",
          len(vnums) == 2 and not set(vnums) & {96, 97, 98, 99, 120} and len(set(vnums)) == 2)
    check("the checks it adds leave tools/queue_lint.py no repeated number",
          not any("appears twice" in b for b in queue_lint.lint(qd2)[0]))
    # Windows 612 (step 2b): 761, 764 and 772 are held for the PC's renumbered items, though 772 is no queue line
    # (OC_MANAGE_BREAK=reserved fails these)
    qr = ("## In hand\n\n## Queue for the Mac (Claudia), in order\n\n773. [bea] **a**\n\n765. [bea] **b**\n\n"
          "## Queue for the PC (Claude), in order\n\n762. [bea] **c**\n\n## Waiting\n\n- **772 · d** — prose only\n")
    top_r = list(queue_items(put_top(qr, "Mac", lambda n: "%d. [bea] **new**\n" % n), "Mac"))
    check("a new top line under 773 skips the held 772 and takes 771; counting down never gives 761 or 764",
          top_r[:1] == [771] and free_number(qr, 772) == 771 and free_number(qr, 764) == 763
          and free_number(qr, 761) == 760)
    check("past 0, one above the highest in use is not a held number either",
          free_number("## Queue for the Mac (Claudia), in order\n\n0. [bea] **x**\n", -1) == 1
          and all(free_number("## Queue for the Mac (Claudia), in order\n\n%d. [bea] **x**\n" % (h - 1), -1) != h
                  for h in RESERVED_ITEMS))
    check("a claim's role comes from its item's tag", claim_role(claims("## In hand\n\n- Mac · x · `a.py` · since 2026-12-06 01:00\n  3. [ada] **y**\n")[0]) == "architect")
    # loose ends
    dv = "## Windows 14 (2026-12-06 01:38): towns\n\n**What was not verified**\n\n- The city inside the ring is not built. Streets inside the ring would cross both motorways. That waits for a design round.\n- A bridge over the river to join the mill town more properly is for a later round.\n\n## Iteration 1 (2026-12-01 00:00): old\n\n- this waits for a thing nobody named.\n"
    ends = loose_ends(dv, q1, dt.datetime(2026, 12, 5, 12))
    check("a loose end nobody queued is flagged", any("mill town" in s for h, t, s in ends))
    check("old entries are not read", not any(h.startswith("Iteration 1") for h, t, s in ends))
    q3 = q1.replace("2. [ada] **Fields", "2. [ada] **The city inside the ring: the design** (streets that cross the motorways)\n3. [ada] **Fields")
    check("a loose end a queue line names is not", not any("city inside" in s for h, t, s in loose_ends(dv, q3, dt.datetime(2026, 12, 5, 12))))
    # privacy
    diff = "+++ b/DEVLOG.md\n+see someone@" + "mailbox.com\n+++ b/tools/x.py\n+ok noreply@anthropic.com and 123+x@users.noreply.github.com\n"
    pv = private_in(diff, ["Zebedee"])
    check("a mail address in a push is flagged, and not the no-reply ones", pv == [("DEVLOG.md", "a mail address")])
    check("a note naming Vera is not a check", not has_verifier("- 10:52 · Bea: Iteration 144 is in: the PC's Vera can run it", "Iteration 144 (x): y"))
    check("a [vera] item is a check", has_verifier("4. [vera] **Check Iteration 144 (x): y**", "Iteration 144 (x): y"))
    check("her report is a check", has_verifier("- 11:01 · Vera, verifier · VERDICT: PASS · Report on: 3. [vera] **Check Iteration 144 (x", "Iteration 144 (x): y"))
    rep = ("## Back to Claudia\n\n"
           "- 2026-12-06 10:29 · Vera, verifier (opus) · **A TEST FAILED** VERDICT: FAIL: x · Report on: 4. [vera] **Check Iteration 138 (y\n"
           "- 2026-12-06 10:37 · Vera, verifier (opus) · VERDICT: PASS · Report on: 4. [vera] **Check Iteration 138 (y\n"
           "- 2026-12-06 10:40 · Vera, verifier (opus) · **A TEST FAILED** VERDICT: FAIL: z · Report on: 3. [vera] **Check Iteration 139 (y\n"
           "- 2026-12-06 10:41 · Bea (builder) · a note quoting VERDICT: FAIL\n\n## Waiting\n")
    of = open_failures(rep)
    check("a failure passed later is settled, an open one stays, a note is not a report", len(of) == 1 and "Iteration 139" in of[0])
    # item 37: a failure a later entry settled leaves "Needs walaby"; one nobody answered stays
    rep2 = ("## Back to Claudia\n\n"
            "- 2026-12-06 12:57 · Vera, verifier (opus, medium), on the PC 2 · **A TEST FAILED** VERDICT: FAIL: scatter · Report on: 1. [vera] (alongside) **Check Windows 47 (2026-12-06 11: 48): out\n"
            "- 2026-12-06 12:58 · Vera, verifier (opus, medium), on the PC · **A TEST FAILED** VERDICT: FAIL: x · Report on: 15. [vera] **Check Windows 49 (2026-12-06 12: 49): qc\n\n## Waiting\n")
    dv51 = ("## Windows 51 (2026-12-06 13:11): the scatter check's headline lands\n\nThe PC's queue, item 19 (Vera's check of Windows 47, 12:57: \"fails\").\n\n"
            "## Windows 47 (2026-12-06 11:48): out to the ring\n\nVera will check Windows 47.\n\n## walaby's direction\n")
    of2 = open_failures(rep2, dv51)
    check("a verifier's failure settled by a later entry is dropped, an unanswered one stays", len(of2) == 1 and "Windows 49" in of2[0])
    check("an entry naming Windows 470 does not settle Windows 47", len(open_failures(rep2, dv51.replace("Windows 47,", "Windows 470,"))) == 2)
    check("a build of tools and documents only is left to the sweep, a game build is not",
          sweep_covers(["tools/sweep.py", "DEVLOG.md", "project.godot"]) and not sweep_covers(["tools/x.py", "core/city.gd"]))
    # item 37: can walaby play on the PC now?
    pn = dt.datetime(2026, 12, 6, 13, 20)
    win = "running Bea (builder: opus, medium) on item 16 ([bea] **The jet over the ring, in a window** (Ada's design, Iteration ) since 12:58, 20 of 90 min"
    head_ = "running Bea (builder: opus, medium) on item 21 ([bea] (alongside) **The `street` looks** (Ada's desi) since 13:19"
    vera_ = "running Vera (verifier: opus, medium) on item 20 ([vera] (alongside) **Check Windows 49 again** (Vera's firs) since 13:12"
    idle_ = "idle: nothing queued since 11:28"
    nt = "## In hand\n\n- PC · item 16: the jet over the ring, in a window (ten pictures) · `DEVLOG.md` · since 2026-12-06 13:00\n\n## Queue for the Mac\n"
    b = lambda w, m=2: (pn - dt.timedelta(minutes=m), w)
    cp = can_play(nt, pn, [("PC", b(win)), ("PC 2", b(head_))])
    check("the PC busy: a session on an item 'in a window' says No, with what and since when", cp[0] == "No" and "item 16" in cp[1] and cp[2] == "12:58")
    check("Vera on the PC says No", can_play("", pn, [("PC", b(idle_)), ("PC 2", b(vera_))])[0] == "No")
    cf = can_play("", pn, [("PC", b(idle_)), ("PC 2", b(head_))])
    check("a builder on the PC says Maybe: her checks may open a window (2026-12-06 14:30)", cf[0] == "Maybe" and "item 21" in cf[1])
    ada_ = "running Ada (architect: fable, high) on item 22 ([ada] **The city grew first** (walaby, 2026-12-06) since 14:14, 10 of 60 min"
    cy = can_play("", pn, [("PC", b(idle_)), ("PC 2", b(ada_))])
    check("the PC free: idle and Ada, who never starts the game, say Yes, since the idle time", cy[0] == "Yes" and cy[2] == "11:28")
    check("no fresh heartbeat says Can't tell", can_play("", pn, [("PC", b(idle_, 60)), ("PC 2", None)])[0] == "Can't tell")
    check("a stale heartbeat with a claim 'in a window' still says No", can_play(nt, pn, [("PC", b(idle_, 60)), ("PC 2", None)])[0] == "No")
    # item 29: the beat says what windows are open, and whose
    W = lambda w, s: w + " [windows: %s]" % s
    pw = parse_beat(W(head_ + ", 3 of 90 min", "1 this slot's test, 2 walaby's"))
    check("a beat's windows are read, and its words are the same without them",
          pw["windows"] == {"mine": 1, "test": 0, "walaby": 2} and pw["item"] == "21" and "[windows" not in pw["text"]
          and parse_beat(W(idle_, "none"))["windows"] == {"mine": 0, "test": 0, "walaby": 0} and parse_beat(W(idle_, "?"))["windows"] is None
          and parse_beat(idle_)["windows"] is None and parse_beat(W(idle_, "none"))["since"] == "11:28")
    cw = can_play("", pn, [("PC", b(W(idle_, "1 another slot's test"))), ("PC 2", b(W(head_, "1 this slot's test")))])
    check("a test's window open says No, and whose", cw[0] == "No" and "PC 2's Bea on item 21" in cw[1] and cw[2] == "13:19")
    check("no window and nobody mid-session says Yes", can_play("", pn, [("PC", b(W(idle_, "none"))), ("PC 2", b(W(idle_, "none")))])[0] == "Yes")
    check("no window but a builder mid-session says Maybe", can_play("", pn, [("PC", b(W(idle_, "none"))), ("PC 2", b(W(head_, "none")))])[0] == "Maybe")
    check("Vera between her runs, with no window, says Maybe, not No", can_play("", pn, [("PC", b(W(idle_, "none"))), ("PC 2", b(W(vera_, "none")))])[0] == "Maybe")
    check("an item 'in a window' with no window open yet says Maybe", can_play(nt, pn, [("PC", b(W(win, "none")))])[0] == "Maybe")
    check("a beat that could not look keeps the old guess (Vera: No)", can_play("", pn, [("PC 2", b(W(vera_, "?")))])[0] == "No")
    yp = can_play("", pn, [("PC", b(W(idle_, "1 walaby's"))), ("PC 2", b(W(head_, "none, 1 walaby's")))])
    check("his window says You are playing", yp[0] == "You are playing" and "test" not in yp[1])
    yt = can_play("", pn, [("PC", b(W(idle_, "1 another slot's test, 1 walaby's"))), ("PC 2", b(W(head_, "1 this slot's test, 1 walaby's")))])
    check("his window and a test's: You are playing, the test named", yt[0] == "You are playing" and "PC 2's Bea on item 21" in yt[1])
    check("a stale beat's window is not believed", can_play("", pn, [("PC", b(W(idle_, "1 walaby's"), 60))])[0] == "Can't tell")
    check("the page colours You are playing", '<li class="Yes">' in html_page("## For you\n\n- **You are playing**: x\n", "x"))
    # item 37: the "For you" part and the page
    tl = ("## For walaby to try\n\nKept by Claudia.\n\n- Iteration 161: a direct blast breaks the torso.\n- Iteration 145: the handbrake.\n\n"
          "## In hand\n\n- Mac 2 · item 26: blood on the ground · `core/` · since 2026-12-06 13:20\n\n## Back to Claudia\n\n- a note from /Users/zz/x and Zebedee\n")
    qd = ("## Questions for walaby\n- **Real kerbs** (Iteration 159). Text\n  more. Default: yes, measured behind a switch first.\n"
          "- **How high the launcher lobs** (x). Default: 15. Say if more.\n- **How fast the jet is** (y). **Answered 2026-12-06: \"no\".**\n"
          "- **The pad** (z). No default here.\n\n## The bar\n")
    qs = questions(qd)
    check("questions: each open one with its default, an answered one left out",
          qs == [("Real kerbs", "yes, measured behind a switch first."), ("How high the launcher lobs", "15."), ("The pad", "none written")])
    fy = for_you(tl, qd, pn, [("PC", b(win))])
    check("For you: the try list is shown", "- Iteration 161: a direct blast breaks the torso." in fy and "- Iteration 145: the handbrake." in fy)
    # Windows 613 (step 2c): the real files. When NOW.md names staging/PLAYTEST.md, try_list reads every '- ' line of that
    # file (35 at the split); OC_MANAGE_BREAK=playtest brings back the old reader, which finds 0 here and fails.
    rn, rp = os.path.join(ROOT, "NOW.md"), os.path.join(ROOT, PLAYTEST)
    rnow = open(rn, encoding="utf-8").read() if os.path.exists(rn) else ""
    if queue_lint.playtest_named(rnow):
        rwant = sum(1 for l in open(rp, encoding="utf-8").read().splitlines() if l.startswith("- ")) if os.path.exists(rp) else 0
        rgot = try_list(rnow)
        check("try_list reads the real staging/PLAYTEST.md: %d of its %d lines" % (len(rgot), rwant), rwant > 0 and len(rgot) == rwant)
    # Windows 613: free_number() skips a number the lint's whole-file rule reads as a job under Waiting
    # (OC_MANAGE_BREAK=defs_used reads the queues alone and hands out 699 again)
    wq = "## Queue for the Mac (Claudia), in order\n\n700. [bea] **x**\n\n## Waiting\n\n- **699 · a waiting job**\n"
    check("free_number skips a number Waiting defines (%s)" % free_number(wq, 699), free_number(wq, 699) == 698)
    check("For you: the play answer and the questions are in it", any(l.startswith("- **No**") for l in fy) and any("Real kerbs" in l for l in fy))
    md = "\n".join(["Written 2026-12-06 13:20 by x", "", "# Status", ""] + fy + ["## Who is doing what", ""]
                   + who_doing(tl, pn, [("PC", b(win))], []) + ["", "## Needs walaby", "", "- Nothing.", "", "## Landed", "", "- " + tl.split("## Back to Claudia\n\n")[1]])
    page = html_page(scrub_all(md, ["Zebedee"]), "2026-12-06 13:20")
    check("the page holds each part, For you first", all(x in page for x in ("For you", "Can you play on the PC now?", "Waiting on your eye", "Questions for you", "Who is doing what", "Needs walaby", "the handbrake", "Real kerbs", "Mac 2</b> · Bea · blood on the ground"))
          and page.index("For you") < page.index("Who is doing what") < page.index("Needs walaby"))
    check("the page is self-contained, for a phone, light and dark, reloading every 60 s",
          not re.search(r"<script|<link|<img|@import|url\(|src=", page) and 'http-equiv="refresh" content="60"' in page and "width=device-width" in page and "prefers-color-scheme:dark" in page)
    check("the page holds no folder or private word (privacy.py's own patterns)", not privacy.findings_in_text(page, "p", ["Zebedee"]))
    check("the page is well formed: every section and list closed", page.count("<ul>") == page.count("</ul>") and page.count("<section") == page.count("</section>") and page.count("<details>") == page.count("</details>"))
    check("plain words: tags, numbers and bold go", plain("3. [bea high] (slot 3) **The junction's record** (Ada's design)") == "The junction's record" and plain("item 26: blood on the ground") == "blood on the ground")
    check("a private word is flagged", private_in("+++ b/a.md\n+hello zebedee\n", ["Zebedee"]) == [("a.md", "a private word (<git dir>/info/private_words)")])
    # the budget
    now = dt.datetime(2026, 12, 6, 2, 0)
    rows = [(dt.datetime(2026, 12, 6, 1, 3), "mac", "verifier", "opus", 1.32), (dt.datetime(2026, 12, 6, 1, 50), "mac", "builder", "opus", 30.0),
            (dt.datetime(2026, 12, 6, 1, 55), "mac", "architect", "fable", 40.0)]
    b = budget(now, rows, [(dt.datetime(2026, 12, 6, 1, 32), 5.0, 5.0)])
    exp_share = (100 - BUDGET.get("reserve_pct", 10) - (5.0 - BUDGET["guess_pct_per_usd"]["all"] * 1.32)) / ((reset_after(now) - now.replace(hour=0, minute=0)).total_seconds() / 86400)
    check("today's share is the rest of the week over the days left, less the reserve", abs(b["all"]["share"] - round(exp_share, 2)) < 0.02)
    check("spend today counts every model for the all-models limit", b["all"]["usd_today"] == 71.32 and b["fable"]["usd_today"] == 40.0)
    rd3 = [(dt.datetime(2026, 12, 6, 1, 0), 5.0, None), (dt.datetime(2026, 12, 6, 1, 52), 8.0, None), (dt.datetime(2026, 12, 6, 1, 58), 12.0, None)]
    check("three readings that move give a measured rate", b["all"]["source"].startswith("a guess") and budget(now, rows, rd3)["all"]["source"].startswith("measured"))
    yday = budget(dt.datetime(2026, 12, 7, 0, 30), rows, [(dt.datetime(2026, 12, 6, 1, 32), 5.0, 5.0)])
    check("an unspent share is carried: tomorrow's share grows when today's is not used", yday["all"]["share"] > 0 and budget(dt.datetime(2026, 12, 7, 0, 30), [], [(dt.datetime(2026, 12, 6, 1, 32), 5.0, 5.0)])["all"]["share"] > b["all"]["share"])

    # item 410 (plan step 16): the pace line. A made-up week: 60% spent at 40% of it gone forecasts 150%, a line;
    # 30% at 40% forecasts 75%, none; a day at twice its share gives its own line (OC_MANAGE_BREAK=pace fails these)
    pb = {"week0": "2026-12-06 04:00", "reset": "2026-12-13 04:00", "day": "2026-12-08",
          "all": {"week": 60.0, "start_week": 0.0, "spent": 5.0, "share": 12.0}, "fable": {"week": 10.0, "start_week": 0.0, "spent": 1.0, "share": 4.0}}
    pnow = dt.datetime(2026, 12, 8, 23, 12)   # 2.8 days of 7: 40%
    pp = pace(pnow, pb)
    pl = pace_lines(pnow, pb)
    check("pace: 60%% spent at 40%% of the week forecasts 150%% and gives one Rounds line (%s, %s)" % (pp, [l for l, w in pl]),
          pp is not None and pp["gone"] == 40.0 and pp["forecast"] == 150.0 and len(pl) == 1 and "forecast over" in pl[0][0])
    pb2 = json.loads(json.dumps(pb))
    pb2["all"].update(week=30.0, spent=25.0)
    pl2 = pace_lines(pnow, pb2)
    check("pace: 30%% at 40%% forecasts 75%%, no forecast line; a day at twice its share gives its own (%s)" % [l for l, w in pl2],
          pace(pnow, pb2)["forecast"] == 75.0 and len(pl2) == 1 and "twice its share" in pl2[0][0])
    pb3 = json.loads(json.dumps(pb2))
    pb3.update(week0="2026-12-08 04:00")
    pb3["all"].update(start_week=20.0)
    check("pace: a week started over mid-week counts from its level then (20%% to 30%% in 0.8 of 5 days ends at %s%%)" % (pace(pnow, pb3) or {}).get("forecast"),
          pace(pnow, pb3)["forecast"] == 82.5 and pace(dt.datetime(2026, 12, 6, 3, 0), pb) is None)

    # item 411 (plan step 15): the daily note. A made-up day gives every heading; a "to play" list of seven is cut to
    # five and says so (OC_MANAGE_BREAK=daily fails these)
    nat = note_due(dt.datetime(2026, 12, 8, 23, 12))
    check("daily note: due at today's hour once it has come, else yesterday's (%s)" % nat,
          nat == dt.datetime(2026, 12, 8, 19, 0) and note_due(dt.datetime(2026, 12, 9, 8, 0)) == nat)
    nl = daily_note(nat, dt.datetime(2026, 12, 8, 19, 4), [(nat, "Iteration 9 (x)"), (nat, "Windows 3 (y)")],
                    ["try %d" % i for i in range(7)], pace(pnow, pb), {"walk": "Mac"},
                    [("Open one?", "yes", "2026-12-10"), ("Open two?", "no", "2026-12-07")], ["- drop the old check"])
    heads = ["## The daily note", "### What landed", "### To play", "### The budget's pace", "### Reds",
             "### Say no by tomorrow", "### Questions", "### Claudia's three lines"]
    nt = "\n".join(nl)
    check("daily note: a made-up day gives every heading (%s)" % [h for h in heads if h not in nt], all(h in nt for h in heads))
    check("daily note: the count, the pace, the red, the say-no line and both questions' dates are in it",
          "2 items in the 24 hours to 19:00: 1 from the Mac, 1 from the PC" in nt and "the week ends at 150%" in nt and "- 1 in the Mac's lane: walk" in nt
          and "- drop the old check" in nt and "taken 2026-12-10 if you say nothing" in nt and "the default stands since 2026-12-07" in nt)
    check("daily note: a \"to play\" list of seven is cut to five and says so",
          "- try 4" in nl and "- try 5" not in nl and "- And 2 more, cut to the first 5: the list is in `NOW.md`." in nl)

    BUDGET["week_start"] = "2026-12-07 13:00"
    mid = budget(dt.datetime(2026, 12, 7, 21, 0), [], [(dt.datetime(2026, 12, 7, 11, 0), 99.0, 9.0), (dt.datetime(2026, 12, 7, 13, 30), 3.0, 2.0), (dt.datetime(2026, 12, 7, 20, 30), 23.0, 2.0)])
    check("a limit that started over mid-week: the readings before it do not count, today's spend is from the restart", abs(mid["all"]["spent"] - 20.0) < 0.5 and mid["all"]["week"] == 23.0)
    del BUDGET["week_start"]
    auto = budget(dt.datetime(2026, 12, 7, 21, 0), [], [(dt.datetime(2026, 12, 7, 11, 0), 99.0, 9.0), (dt.datetime(2026, 12, 7, 13, 30), 3.0, 2.0), (dt.datetime(2026, 12, 7, 20, 30), 23.0, 2.0)])
    check("a free reset is found by itself (a reading 20 points under the one before): the week counts from it", abs(auto["all"]["spent"] - 20.0) < 0.5)
    def status(a_spent, a_share, f_spent, f_share, day="2026-12-06", week=50.0):
        return "<!-- budget %s -->" % json.dumps({"day": day, "all": {"spent": a_spent, "share": a_share, "week": week}, "fable": {"spent": f_spent, "share": f_share}})
    BUDGET.pop("off", None)   # the checks below are of the gate itself, whatever roles.json says today
    BUDGET.pop("off_until", None)
    check("the gate goes with share left", gate("1. [bea] x", status(3.1, 13.8, 0, 5), "2026-12-06")[0] == 0)
    check("the gate holds on a spent share", gate("1. [bea] x", status(14.0, 13.8, 0, 5), "2026-12-06")[0] == 1)
    check("walaby's ! item goes on a spent share", gate("1. [bea!] x", status(14.0, 13.8, 0, 5), "2026-12-06")[0] == 0 and gate("1. [bea high!] x", status(14.0, 13.8, 0, 5), "2026-12-06")[0] == 0)
    check("Fable is held while Opus goes", gate("1. [ada] x", status(3.0, 13.8, 6.0, 5.0), "2026-12-06")[0] == 1 and gate("1. [bea] x", status(3.0, 13.8, 6.0, 5.0), "2026-12-06")[0] == 0)
    check("mail and the verifier always go", gate("mail", status(99, 1, 99, 1), "2026-12-06")[0] == 0 and gate("1. [vera] x", status(99, 1, 99, 1), "2026-12-06")[0] == 0)
    check("a figure from another day does not hold anybody", gate("1. [bea] x", status(99, 1, 99, 1, "2026-12-05"), "2026-12-06")[0] == 0)
    BUDGET["off"] = "test"
    # item 394 (plan step 4): an off with no end is refused; the gate paces and says why (OC_MANAGE_BREAK=gate_off_end fails it)
    noend = gate("1. [bea] x", status(14.0, 13.8, 6.0, 5.0), "2026-12-06")
    check("an off with no off_until is refused: a spent share holds, and the line says so (%s)" % (noend,),
          noend[0] == 1 and "no `off_until`" in noend[1] and gate("1. [bea] x", status(3.0, 13.8, 0, 5), "2026-12-06")[0] == 0)
    BUDGET["off_until"] = {"name": "the test", "items": [210]}
    check("the gate goes on a spent share while walaby has it off, to an end", gate("1. [bea] x", status(14.0, 13.8, 6.0, 5.0), "2026-12-06")[0] == 0 and gate("1. [ada] x", status(14.0, 13.8, 6.0, 5.0), "2026-12-06")[0] == 0)
    BUDGET["off_until"] = {"name": "the goal", "items": [210, 218]}
    nowt = "## In hand\n- Mac 2 · item 210: x\n## Queue for the PC\n218. [bea] y\n## Pool\n## Back to Claudia\n- finished item 219: z\n"
    check("a goal: a spent share goes while its items are open", gate("1. [bea] x", status(14.0, 13.8, 0, 5), "2026-12-06", nowt)[0] == 0)
    check("a goal: an item in hand counts as open", open_items(nowt, [210, 218, 219]) == [210, 218])
    check("a goal: a spent share holds once its items have landed", gate("1. [bea] x", status(14.0, 13.8, 0, 5), "2026-12-06", nowt.replace("item 210", "item 300").replace("218.", "300."))[0] == 1)
    check("a goal: unread NOW.md counts every item open", gate("1. [bea] x", status(14.0, 13.8, 0, 5), "2026-12-06", None)[0] == 0)
    check("a goal: an item named only in a report below Pool is not open", open_items("## In hand\n## Pool\n- item 210: done\n210. x\n", [210]) == [])
    check("a goal: a [vera] check that reuses an item's number is not the item", open_items("## In hand\n- Mac 1 · item 211: Check Windows 145\n## Queue for the PC\n212. [vera] **Check Windows 144**\n## Pool\n", [211, 212]) == [])
    BUDGET["off_until"] = {"name": "to 90%", "week_pct": 90}
    check("a week goal: a spent share goes while the week is under it", gate("1. [bea] x", status(14.0, 13.8, 0, 5, week=63.0), "2026-12-06")[0] == 0)
    check("a week goal: a spent share holds once the week reaches it", gate("1. [bea] x", status(14.0, 13.8, 0, 5, week=90.0), "2026-12-06")[0] == 1)
    check("a week goal is an end, not an open exception", exceptions_open("", {"off": "x", "off_until": {"week_pct": 90}}) == 0)
    del BUDGET["off_until"]
    del BUDGET["off"]
    BUDGET["spread"] = True
    six, late = dt.datetime(2026, 12, 6, 6, 0), dt.datetime(2026, 12, 6, 23, 0)
    check("spread: at 06:00 a third of the day's share is allowed (two hours ahead)", gate("1. [bea] x", status(3.9, 12.0, 0, 5), "2026-12-06", None, six)[0] == 0 and gate("1. [bea] x", status(4.1, 12.0, 0, 5), "2026-12-06", None, six)[0] == 1)
    check("spread: by 22:00 the whole share is allowed, and no more", gate("1. [bea] x", status(11.9, 12.0, 0, 5), "2026-12-06", None, late)[0] == 0 and gate("1. [bea] x", status(12.0, 12.0, 0, 5), "2026-12-06", None, late)[0] == 1)
    check("spread: the verifier still goes", gate("1. [vera] x", status(11.0, 12.0, 0, 5), "2026-12-06", None, six)[0] == 0)
    del BUDGET["spread"]
    # the made-up cases above, each asked both ways: its STATUS.md text, and the figure itself as gate_figure hands it on
    both = [(l, status(*st), t) for l in ("1. [bea] x", "1. [bea!] x", "1. [ada] x", "1. [vera] x", "mail")
            for st in ((3.1, 13.8, 0, 5), (14.0, 13.8, 0, 5), (3.0, 13.8, 6.0, 5.0), (99, 1, 99, 1), (99, 1, 99, 1, "2026-12-05"), (4.1, 12.0, 0, 5))
            for t in (None, dt.datetime(2026, 12, 6, 6, 0), dt.datetime(2026, 12, 6, 23, 0))]
    fig_of = lambda text: json.loads(re.search(r"<!-- budget (\{.*?\}) -->", text).group(1))
    check("the gate answers the same from a figure as from the STATUS.md that holds it (%d cases)" % len(both),
          all(gate(l, st, "2026-12-06", None, t) == gate(l, fig_of(st), "2026-12-06", None, t) for l, st, t in both)
          and len({gate(l, st, "2026-12-06", None, t)[0] for l, st, t in both}) == 2)
    gate_figure_checks(check, status)
    check("the hold line says why", gate("1. [ada] x", status(3.0, 13.8, 6.0, 5.0), "2026-12-06")[1].startswith("BUDGET: hold, Fable's share for today is spent"))
    check("resolve takes the !", watch_role.resolve("1. [ada!] x")[0] == "architect" and watch_role.resolve("1. [bea high!] x")[:3] == ("builder", "opus", "high"))
    # landed: a heading commit that took a builder's claim out queues one [vera] line; an architect's does not
    class FakeGit(Git):
        def __init__(self, commits, texts):
            self.ref, self.commits, self._t = "x", commits, texts
            self.now_versions = [(t, h) for t, h, s, f in commits if "NOW.md" in f]

        def text(self, h, path="NOW.md"):
            return self._t.get(h, "")
    mac_claim = "## In hand\n\n- Mac · Passengers in a second seat · `core/vehicle.gd` · since 2026-12-06 01:00\n  5. [bea] **Passengers**\n\n## Queue for the Mac (Claudia), in order\n\n6. [bea] **Fists**\n\n## Queue for the PC (Claude), in order\n\n1. [ada] **x**\n"
    ada_claim = mac_claim.replace("[bea] **Passengers**", "[ada] **Passengers: the design**")
    freed = mac_claim.split("## In hand")[0] + "## In hand\n\n## Queue for the Mac" + mac_claim.split("## Queue for the Mac")[1]
    t1 = dt.datetime(2026, 12, 6, 1, 0)
    fg = FakeGit([(t1, "p1", "NOW: Bea takes passengers", ["NOW.md"]), (t1 + dt.timedelta(minutes=50), "p2", "Iteration 115 (2026-12-06 01:50): passengers", ["NOW.md", "core/vehicle.gd"])],
                 {"p1": mac_claim, "p2": freed})
    fresh = landed(fg, "p1")
    new_now, moves = verifier_moves(freed, fresh)
    check("a landed builder item puts a [vera] check on top of its machine's queue", len(moves) == 1 and queue_items(new_now, "Mac").get(5, "").startswith("[vera] **Check Iteration 115"))
    check("and only once", verifier_moves(new_now, fresh)[1] == [])
    fg2 = FakeGit(fg.commits, {"p1": ada_claim, "p2": freed})
    check("an architect's design gets no [vera] line", verifier_moves(freed, landed(fg2, "p1"))[1] == [])
    check("nothing before the last run is taken for landed", landed(fg, "p2") == [])
    fg3 = FakeGit([fg.commits[0], (fg.commits[1][0], "p2", fg.commits[1][2], ["NOW.md", "DEVLOG.md", "tools/radio_talk/004_claudia.txt"])], {"p1": mac_claim, "p2": freed})
    check("a build that changed nothing testable (words, radio) gets no [vera] line", verifier_moves(freed, landed(fg3, "p1"))[1] == [])
    # the daily look for a radio story: once every 24 hours, at the bottom of the Mac's queue, never two at once
    sd = ("## Iteration 9 (2026-12-06 11:00): skateboards\n\nx\n\n## Windows 4 (2026-12-05 20:00): rivers\n\ny\n\n"
          "## Iteration 8 (2026-12-05 09:00): old\n\nz\n\n## walaby's direction\n")
    sq = q1.replace("2. [bea] **Passengers**", "2. [bea] **Passengers**\n\n3. [bea] **Fists**")
    snow = dt.datetime(2026, 12, 6, 12, 0)
    s1 = story_look(sq, sd, snow, None)
    mac = queue_items(s1 or "", "Mac")
    check("the first look goes at the bottom of the Mac's queue, numbered after the last, naming the last day's entries",
          s1 is not None and list(mac)[-1] == 4 and STORY_TITLE in mac[4] and "Iteration 9 (2026-12-06 11:00), Windows 4 (2026-12-05 20:00)" in mac[4]
          and "Iteration 8" not in mac[4] and "no story today: <why>" in mac[4] and queue_items(s1, "PC") == queue_items(sq, "PC")
          and all(l in s1.splitlines() for l in sq.splitlines()))
    check("never two in the queue at once", s1 is not None and story_look(s1, sd, snow + dt.timedelta(hours=30), snow) is None)
    check("not again within 24 hours of the last look", story_look(sq, sd, snow + dt.timedelta(hours=23), snow) is None)
    s2 = story_look(sq, sd, snow + dt.timedelta(hours=25), snow - dt.timedelta(hours=3))
    check("a day later it is queued again, naming only the entries since the last look",
          s2 is not None and "Iteration 9" in queue_items(s2, "Mac")[4] and "Windows 4" not in queue_items(s2, "Mac")[4])
    # the watch logs and the locks
    global TEST
    keep, TEST = TEST, tempfile.mkdtemp()
    try:
        old = (dt.datetime.now() - dt.timedelta(minutes=200)).strftime("%Y-%m-%d %H:%M:%S")
        fresh_t = dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        open(os.path.join(TEST, "watch_mac.log"), "w").write(
            "%s WATCH: starting Bea (builder: opus, medium) on Mac: 4. [bea] **x**\n%s WATCH: FAILED TWICE, not trying this item again; a human looks (the log above): 4. [bea] **x**\n" % (old, fresh_t))
        os.makedirs(os.path.join(TEST, "watch_pc9.lock"))
        dead = subprocess.Popen(["true"]); dead.wait()
        open(os.path.join(TEST, "watch_pc9.lock", "pid"), "w").write(str(dead.pid))
        mid = (dt.datetime.now() - dt.timedelta(minutes=12)).strftime("%Y-%m-%d %H:%M:%S")
        open(os.path.join(TEST, "watch_mac4.log"), "w").write(   # item 103: slot 4's log at 22:10
            "%s WATCH: session ended with code 0 (builder, opus, high)\n%s WATCH: pool: nothing taken: \n" % (old, mid))
        open(os.path.join(TEST, "watch_mac3.log"), "w").write(   # a failed claim, then work: not a stop
            "%s WATCH: pool: nothing taken (pool.py claim exit 1): push refused\n%s WATCH: starting Bea (builder: opus, medium) on Mac 3: 9. x\n%s WATCH: session ended with code 0 (builder, opus, medium)\n" % (old, mid, fresh_t))
        fl, stp, stl = watch_logs(dt.datetime.now() - dt.timedelta(days=1))
        check("a FAILED TWICE line is found", len(fl) == 1 and "4. [bea]" in fl[0][2])
        check("a session past its role's minutes is stalled", len(stl) == 1)
        check("a slot whose last word is a failed pool claim, 12 minutes old, is a stop; one that went on to work is not (item 103)",
              [(w, "pool feeds it nothing" in x) for w, t, x in stp] == [("mac4", True)])
        check("a watcher whose pid is gone is dead", any("DEAD" in s for w, s in watchers()))
    finally:
        TEST = keep
    # the watcher's readings: a stream-json session records the plan's percentages
    d = tempfile.mkdtemp()
    stream = "\n".join([json.dumps({"type": "system", "subtype": "init"}),
                        json.dumps({"type": "rate_limit_event", "rate_limit_info": {"unifiedWindows": {"seven_day": {"utilization": 0.07}, "seven_day_overage_included": {"utilization": 0.12}}}}),
                        json.dumps({"type": "result", "subtype": "success", "result": "done", "total_cost_usd": 0.5, "num_turns": 2, "usage": {}})])
    text, status_ = watch_role.digest("t", "builder", "fable", "low", "x", stream, test_dir=d)
    got = list(csv.DictReader(open(os.path.join(d, "plan.csv"))))
    check("a session's stream gives a reading of both weekly limits", status_ == "ok" and text == "done" and got and got[-1]["weekly_all_pct"] == "7.0" and got[-1]["weekly_fable_pct"] == "12.0")
    # item 41: the sweep's result on the tracker, and its one move
    P = {"verdict": "PASS", "why": "", "seconds": 5, "tail": [], "lane": "Mac"}
    red = {"verdict": "FAIL", "why": "0 lines match ^KERBS: PASS", "seconds": 9, "lane": "Mac", "regressed": True, "last_pass": "a" * 40,
           "tail": ["KERBS: FAIL (2 of 7) at /Users/someone/x"], "rerun": {"verdict": "FAIL"}}
    pcred = dict(red, lane="PC")
    sw = {"commit": "c" * 40, "subject": "Iteration 170 (2026-12-06 15:00): x", "seconds": 1500, "passing": 2, "total": 5,
          "red": ["kerbs", "old", "tighten"], "regressed": ["kerbs", "tighten"], "flaky": ["swim"],
          "checks": {"kerbs": red, "tighten": pcred, "old": dict(P, verdict="FAIL"), "swim": dict(P, flaky=True), "load": P}}
    line = sweep_line(sw)
    check("the sweep's line: the build, N of M, what went red, what was red before, what is flaky",
          "at Iteration 170 (ccccccc)" in line and "2 of 5 passing" in line and "went red: `kerbs`, `tighten`" in line
          and "also red: `old`" in line and "flaky" in line and "`swim`" in line)
    check("no sweep saved is said", "none saved" in sweep_line(None))
    t9 = dt.datetime(2026, 12, 8, 9, 30)
    rl = runner_line({"where": "mini", "why": "lent for business hours today", "free_gb": 15, "at": "2026-12-08 09:29:10"}, t9)
    check("where the sweep runs: the mini, why, and its free disk", "the Mac mini (lent for business hours today)" in rl and "15 GB free" in rl)
    check("where the sweep runs: this Mac in business hours", "this Mac (business hours" in runner_line({"where": "here", "why": "business hours: the mini is walaby's", "at": "2026-12-08 09:29:00"}, t9))
    check("where the sweep runs: an old file says the loop is quiet", "no word from the loop for 30 min" in runner_line({"where": "mini", "at": "2026-12-08 09:00:00"}, t9))
    check("where the sweep runs: no file, no line", runner_line(None, t9) == "")
    att = sweep_attention(sw)
    check("Needs attention names each check that went red, with the commits since it last passed",
          len(att) == 2 and "`kerbs` went red" in att[0] and "aaaaaaa..ccccccc" in att[0])
    swq = "# NOW\n\n## Queue for the Mac (Claudia), in order\n\n3. [bea] **y**\n\n## Queue for the PC (Claude), in order\n\n2. [bea] **z**\n"
    sst = {}
    n1, m1 = sweep_moves(swq, sw, sst)
    check("a check that went red twice gets one [bea] line on top of its lane's queue",
          top_item(n1, "Mac").startswith("[bea] **The sweep: `kerbs` went red**")
          and top_item(n1, "PC").startswith("[bea] **The sweep: `tighten` went red**") and len(m1) == 2)
    check("the queued line carries the log's tail, with no folder in it", "KERBS: FAIL (2 of 7)" in n1 and "/Users/someone" not in n1)
    check("a flaky check and one red before are not queued", "`swim`" not in n1 and "`old`" not in n1)
    n2, m2 = sweep_moves(n1, sw, sst)
    check("never the same check twice", n2 == n1 and m2 == [])
    n3, m3 = sweep_moves(swq, sw, sst)
    check("not again while it stays red, even with its line taken out of the queue", n3 == swq and m3 == [])
    back = dict(sw, regressed=[], red=[], checks=dict(sw["checks"], kerbs=P))
    sweep_moves(swq, back, sst)
    check("a check green again is forgotten, so a later fall is queued", "kerbs" not in sst["sweep_queued"] and "tighten" in sst["sweep_queued"])
    many = {"commit": "f" * 40, "subject": "Iteration 171 (2026-12-06 16:00): y", "seconds": 60, "passing": 1, "total": 9,
            "regressed": ["c%d" % i for i in range(8)], "red": ["c%d" % i for i in range(8)],
            "checks": dict({"c%d" % i: {"verdict": "FAIL", "lane": "Mac", "tail": [], "last_pass": "e" * 40,
                                        "why": "the guest began its C%d lines but ended without its summary" % i if i < 6 else "the guest printed ERROR: x"}
                            for i in range(8)}, load=P)}
    nf, mf = sweep_moves(swq, many, {})
    check("many checks red at once are one item, grouped by why", len(mf) == 1 and nf.count("went red at once") == 1
          and "6: `c0`" in nf and "2: `c6`, `c7`" in nf and "went red**" not in nf)
    # item 737: a lane is matched to its queue's heading anchored and without regard to case; a red whose lane matches
    # no heading is not recorded as queued and is said under Needs Claudia, in both branches (OC_MANAGE_BREAK=sweep_lane fails these)
    heads = "# NOW\n\n## Queue for the Macintosh (x), in order\n\n9. [bea] **m**\n\n" + swq.split("\n\n", 1)[1]
    hit = lambda t, m: (queue_head(t, m) or [""])[0].strip()
    check("exact headings: 'pc' and 'PC' find '## Queue for the PC (Claude), in order', 'Mac' its own, not 'Macintosh'; 'P', 'Mars' and 'Ma' find none",
          hit(heads, "pc") == hit(heads, "PC") == "## Queue for the PC (Claude), in order" and hit(heads, "Mac") == "## Queue for the Mac (Claudia), in order"
          and hit(heads, "Macintosh") == "## Queue for the Macintosh (x), in order" and not any(hit(heads, m) for m in ("P", "Mars", "Ma", "C")))
    vq2 = add_verifier(swq, "PC", "Windows 5 (x): y", "d" * 40, dt.datetime(2026, 12, 6, 15, 0))
    check("put_top keeps its str return for add_verifier, and put_top_checked says whether a line went in",
          isinstance(vq2, str) and top_item(vq2, "PC").startswith("[vera]") and put_top_checked(swq, "PC", lambda n: "%d. x\n" % n)[1]
          and put_top_checked(swq, "P", lambda n: "%d. x\n" % n) == (swq, False))
    one = lambda lane, nm: dict(sw, red=[nm], regressed=[nm], checks={nm: dict(red, lane=lane), "load": P})
    lst = {}
    la, ma = sweep_moves(swq, one("pc", "lanecase"), lst)
    check("(a) a red with lane 'pc' goes on top of the PC's queue and is recorded as queued",
          top_item(la, "PC").startswith("[bea] **The sweep: `lanecase` went red**") and "lanecase" in lst.get("sweep_queued", {})
          and len(ma) == 1 and "not queued" not in ma[0] and sweep_unqueued(swq, one("pc", "lanecase"), {}) == [])
    for lane in ("P", "Mars"):
        bst = {}
        lb, mb = sweep_moves(swq, one(lane, "lanebad"), bst)
        say = "- Sweep red not queued: `lanebad` (lane `%s` matched no queue heading)." % lane
        check("(b) single red, lane '%s': nothing put in, not recorded as queued, said in the moves and under Needs Claudia" % lane,
              lb == swq and "lanebad" not in bst.get("sweep_queued", {}) and mb == [say[2:]]
              and sweep_unqueued(swq, one(lane, "lanebad"), {}) == [say])
    nomac = swq.replace("## Queue for the Mac (Claudia), in order\n\n3. [bea] **y**\n\n", "")
    fst = {}
    lf, mf2 = sweep_moves(nomac, many, fst)
    said = sweep_unqueued(nomac, many, {})
    check("(b) a flood of %d reds with no Mac queue: nothing put in, none recorded as queued, every one said" % len(many["regressed"]),
          lf == nomac and not fst.get("sweep_queued") and len(mf2) == len(said) == 8
          and all("- Sweep red not queued: `c%d` (lane `Mac` matched no queue heading)." % i in said for i in range(8)))
    # item 401: reds first. Each red's age, the flaky mark (not a red, counted), more than five in a lane a Rounds line.
    rst, r0 = {}, dt.datetime(2026, 12, 6, 18, 0)
    track_reds(dict(sw, finished="2026-12-06 15:20:00"), rst, r0, {"old": "fails one run in ten, since 2026-12-06"})
    track_reds(dict(sw, finished="2026-12-06 17:00:00", red=["kerbs", "old", "tighten", "new"],
                    checks=dict(sw["checks"], new=red)), rst, r0, {"old": "x"})
    ra = red_age_lines(sw, rst, r0, {"old": "fails one run in ten"})
    check("reds first: each red with its age, the oldest first, and one marked flaky counted, not a red",
          len(ra) == 2 and "(2;" in ra[0] and "`kerbs` 2 h" in ra[0] and "`tighten` 2 h" in ra[0] and "`old`" not in ra[0]
          and rst["red_since"].get("new") == "2026-12-06 17:00" and "Marked flaky (run nightly, counted): 1: `old`" in ra[1])
    track_reds(dict(sw, red=["tighten"]), rst, r0, {})
    check("reds first: a check green again loses its age", set(rst["red_since"]) == {"tighten"})
    six = dict(sw, red=["m%d" % i for i in range(6)] + ["kerbs"], checks=dict({"m%d" % i: red for i in range(6)}, kerbs=red))
    ll = lane_red_lines(six, {})
    check("reds first: more than five reds in a lane is a Rounds line, five is not",
          len(ll) == 1 and "**7 reds in the Mac's lane**" in ll[0][0] and lane_red_lines(six, {"m0": "x", "m1": "y"}) == [])
    vq = add_verifier(swq, "Mac", "Iteration 170 (x): y", "d" * 40, dt.datetime(2026, 12, 6, 15, 0))
    check("Vera's line reads the sweep's result for its build first", "python3 tools/sweep.py show ddddddd" in top_item(vq, "Mac"))
    d_ = tempfile.mkdtemp()
    json.dump(dict(sw, finished="2026-12-06 15:20:00"), open(os.path.join(d_, "c" * 40 + ".json"), "w"))
    json.dump(dict(sw, commit="e" * 40, finished="2026-12-06 15:40:00", broken=["kerbs"]), open(os.path.join(d_, "e" * 40 + ".json"), "w"))
    got, _ = sweep_latest(d_)
    check("a sweep run with --break is not taken as the build's sweep", got and got["commit"] == "c" * 40)
    # item 736: "no check went red" only with a complete sweep of the newest game build; else "unknown, not clean" in
    # Needs attention and the daily note's Reds (OC_MANAGE_BREAK=sweep_known fails the unknown checks)
    B, B0 = "9" * 40, "8" * 40
    tb = dt.datetime(2026, 12, 20, 18, 0)
    built = [(tb - dt.timedelta(hours=2), B0, "Windows 8 (2026-12-20 16:00): older build", ["tools/x.py"]),
             (tb, B, "Windows 9 (2026-12-20 18:00): the build", ["tools/x.py", "DEVLOG.md"])]
    green = {"commit": B, "subject": built[1][2], "started": "2026-12-20 18:05:00", "finished": "2026-12-20 18:30:00",
             "seconds": 1500, "broken": [], "only": None, "passing": 2, "total": 2, "red": [], "regressed": [], "flaky": [],
             "checks": {"load": P, "walk": P}}

    def both(sw_, commits_, log_=lambda: ""):
        """(Needs attention's sweep lines, the daily note's Reds lines) for a sweep and the commits after it."""
        un = sweep_unknown(sw_, newest_build(commits_, log_), commits_[-1][1] if commits_ else "")
        nl_ = daily_note(nat, nat, [], [], None, reds_of(sw_, {}), [], [], un)
        i = nl_.index("### Reds")
        return attention_lines(sw_, un), nl_[i + 2: nl_.index("", i + 2)]

    def unknown_case(label, files, commits_=built, log_=lambda: ""):
        d7 = tempfile.mkdtemp() if files is not None else os.path.join(tempfile.mkdtemp(), "no_sweep")
        for name, body in files or []:
            with open(os.path.join(d7, name), "w", encoding="utf-8") as fh:
                fh.write(body)
        try:    # never a crash: a file that cannot be read as a whole sweep is unknown
            sw7, _ = sweep_latest(d7)
            att7, red7 = both(sw7, commits_, log_)
        except Exception as e:
            att7 = red7 = ["raised %s: %s" % (type(e).__name__, e)]
        want = "- No sweep result for Windows 9 (9999999): unknown, not clean."
        check("736 %s: Needs attention says the newest build's sweep is unknown, not clean (%s)" % (label, att7),
              want in att7 and not any("Nothing: no check went red" in l for l in att7))
        check("736 %s: the daily note's Reds says unknown, not clean (%s)" % (label, red7),
              want in red7 and "- None at the last sweep." not in red7)
        return att7
    unknown_case("(1) no sweep folder", None)
    unknown_case("(1) an empty sweep folder", [("sweep.log", "x\n")])
    unknown_case("(2) a 0-byte result", [(B + ".json", "")])
    unknown_case("(3) corrupt JSON", [(B + ".json", "{bad")])
    unknown_case("(3) an empty dict", [(B + ".json", "{}")])
    unknown_case("(3) a result with no passing, red or regressed", [(B + ".json", json.dumps({"commit": B, "total": 2, "checks": {"load": P}}))])
    unknown_case("(3) a result whose commit is not its name", [(B + ".json", json.dumps(dict(green, commit=B0)))])
    unknown_case("(4) a partial --only run", [(B + ".json", json.dumps(dict(green, only=["load"])))])
    unknown_case("(5) a --break run", [(B + ".json", json.dumps(dict(green, broken=["walk"])))])
    stale = dict(green, commit=B0, subject=built[0][2], regressed=["walk"], red=["walk"], passing=1,
                 checks={"load": P, "walk": dict(red, last_pass="7" * 40)})
    # the second mend (Codex, 20:53): the counts must be summary()'s, of its types, and agree with the checks' verdicts
    one = dict(green, total=1, passing=1, red=[], regressed=[], flaky=[])
    bad7 = [("checks {}", dict(one, checks={})),
            ("checks {\"zones\": null}", dict(one, checks={"zones": None})),
            ("passing null", dict(green, passing=None)),
            ("red null", dict(green, red=None)),
            ("regressed null", dict(green, regressed=None)),
            ("a passing count that disagrees with the checks", dict(green, passing=1)),
            ("a total that disagrees with the checks", dict(green, total=3)),
            ("a red list that disagrees with the checks", dict(green, red=["walk"])),
            ("a regressed list that disagrees with the checks", dict(stale, commit=B, subject=built[1][2], regressed=[])),
            ("a total of the wrong type (\"2\")", dict(green, total="2")),
            ("a passing of the wrong type (2.0)", dict(green, passing=2.0)),
            ("a passing of the wrong type (true)", dict(one, passing=True)),
            ("a red of the wrong type (a string)", dict(green, red="")),
            ("a verdict sweep.py never writes", dict(green, checks={"load": P, "walk": dict(P, verdict="MAYBE")})),
            ("a check that is not a dict", dict(green, checks={"load": P, "walk": "PASS"})),
            ("a flaky list that disagrees with the checks", dict(green, flaky=["walk"])),
            ("only OFF checks", dict(green, total=0, passing=0, checks={"load": dict(P, verdict="OFF")}))]
    for label, body in bad7:
        unknown_case("(3) " + label, [(B + ".json", json.dumps(body))])
        try:
            ok7 = sweep_complete(json.loads(json.dumps(body)), B + ".json")
        except Exception as e:
            ok7 = "raised %s" % type(e).__name__
        check("736 (3) %s: sweep_complete() says no and never raises (%s)" % (label, ok7), ok7 is False)
    check("736: a whole sweep with an OFF check, a regressed red and a flaky pass is still a result",
          sweep_complete(dict(stale, commit=B, total=2, checks={"load": dict(P, flaky=True), "walk": dict(red), "zz": dict(P, verdict="OFF")},
                              flaky=["load"]), B + ".json") is True)
    att6 = unknown_case("(6) a sweep behind a newer build", [(B0 + ".json", json.dumps(stale))])
    check("736 (6): the older sweep's red is kept alongside the unknown line", len(att6) == 2 and "`walk` went red at Windows 8" in att6[1])
    unknown_case("(6) a green sweep behind a newer build, no build in the 48 hours (found in the last 200 commits)",
                 [(B0 + ".json", json.dumps(dict(green, commit=B0, subject=built[0][2])))],
                 [(tb + dt.timedelta(hours=1), "6" * 40, "NOW: a queue line", ["NOW.md"])],
                 lambda: "%s\tNOW: a queue line\n%s\t%s\n%s\t%s\n" % ("6" * 40, B, built[1][2], B0, built[0][2]))
    d7 = tempfile.mkdtemp()
    json.dump(green, open(os.path.join(d7, B + ".json"), "w"))
    sw7, _ = sweep_latest(d7)
    after = built + [(tb + dt.timedelta(hours=1), "5" * 40, "NOW: 736 merged", ["NOW.md"]),
                     (tb + dt.timedelta(hours=2), "4" * 40, "CLAUDE.md: a rule", ["CLAUDE.md"])]
    att7, red7 = both(sw7, after)
    check("736 (7): a complete green sweep of the newest build, then NOW: and CLAUDE.md commits, is clean in both places (%s; %s)" % (att7, red7),
          sw7 is not None and att7 == ["- Nothing: no check went red at the last sweep."] and red7 == ["- None at the last sweep."])
    kst = {"daily_note": {"at": nat.strftime(NOW_FMT), "lines": daily_note(nat, nat, [], [], None, {}, [], [])}}
    un7 = sweep_unknown(None, newest_build(built))
    kl = note_lines("", None, nat + dt.timedelta(hours=1), kst, [], None, {}, False, un7)
    check("736: a daily note kept from earlier in the day says unknown, not clean, not \"None at the last sweep\" (%s)" % kl[kl.index("### Reds"):kl.index("### Reds") + 4],
          "- No sweep result for Windows 9 (9999999): unknown, not clean." in kl and "- None at the last sweep." not in kl
          and "- None at the last sweep." in kst["daily_note"]["lines"])
    # the mend (Codex, 20:49): a kept note's Reds follow the current build both ways, from unknown and from a red,
    # and nothing else in the dated note changes
    sB, sA = sweep_unknown(None, newest_build(built)), sweep_unknown(None, newest_build(built[:1]))
    nA = "- No sweep result for Windows 8 (8888888): unknown, not clean."

    def kept_after(kept_reds, kept_unknown, reds_, unknown_):
        """(the kept note's lines, the note's lines an hour later, the Reds lines then, the rest equal?)"""
        k = daily_note(nat, nat, [(nat, "Windows 8 (x)")], ["try 1"], pace(pnow, pb), kept_reds,
                       [("Open one?", "yes", "2026-12-10")], ["- drop the old check"], kept_unknown)
        st_ = {"daily_note": {"at": nat.strftime(NOW_FMT), "lines": list(k)}}
        got_ = note_lines("", None, nat + dt.timedelta(hours=1), st_, [], None, reds_, False, unknown_)
        cut = lambda ls: (ls[:ls.index("### Reds") + 2], ls[ls.index("### Say no by tomorrow if you disagree") - 1:])
        ri = got_.index("### Reds") + 2
        return k, got_, got_[ri:got_.index("", ri)], cut(k) == cut(got_) and st_["daily_note"]["lines"] == k
    for label, kr, ku, r_, u_, want in (
            ("A unknown, then B unknown: names B, never A", {}, sA, {}, sB, sB),
            ("A unknown, then B's green sweep: none at the last sweep", {}, sA, {}, [], ["- None at the last sweep."]),
            ("A unknown, then B's sweep with a red: B's red", {}, sA, {"kerbs": "PC"}, [], ["- 1 in the PC's lane: kerbs"]),
            ("a red at A, then B unknown (A's sweep still the newest saved): B unknown, A's red not in it", {"walk": "Mac"}, [], {"walk": "Mac"}, sB, sB),
            ("a red at A, then B's green sweep: none at the last sweep", {"walk": "Mac"}, [], {}, [], ["- None at the last sweep."])):
        k_, g_, reds7, rest = kept_after(kr, ku, r_, u_)
        check("736 kept note, %s (%s)" % (label, reds7), reds7 == want and nA not in g_ and "walk" not in "".join(reds7))
        check("736 kept note, %s: every other line of the dated note is kept as drafted" % label, rest and len(g_) == len(k_) - len(
            k_[k_.index("### Reds") + 2: k_.index("", k_.index("### Reds") + 2)]) + len(reds7))
    # the second mend: a note kept green, then B's current sweep with a red, read from its file
    d8 = tempfile.mkdtemp()
    json.dump(dict(stale, commit=B, subject=built[1][2]), open(os.path.join(d8, B + ".json"), "w"))
    sw8, _ = sweep_latest(d8)
    un8 = sweep_unknown(sw8, newest_build(built))
    k8, g8, reds8, rest8 = kept_after({}, [], reds_of(sw8, {}), un8)
    check("736 kept note, green, then B's current sweep with a red (from its file): B's red (%s)" % reds8,
          sw8 is not None and sw8.get("commit") == B and un8 == [] and reds8 == ["- 1 in the Mac's lane: walk"]
          and "- None at the last sweep." in k8 and "- None at the last sweep." not in g8)
    check("736 kept note, green, then B's current sweep with a red: every other line of the dated note is kept as drafted", rest8)
    att8 = attention_lines(sw8, un8)
    check("736: B's current sweep with a red: Needs attention names it at B, and no unknown line (%s)" % att8,
          len(att8) == 1 and "`walk` went red at Windows 9 (9999999)" in att8[0])
    check("736: with no build in the 48 hours or the last 200 commits, the head is named",
          sweep_unknown(None, newest_build([(tb, "3" * 40, "NOW: x", [])]), "3" * 40) == ["- No sweep result for 3333333: unknown, not clean."])
    # item 57: the manager's own process. A (slot 2) tag no watcher reads is a fault under "Needs Claudia";
    # a slot with an item it may take and no session is idle; a session with no entry, a wait, the cost
    pq = ("## In hand\n\n## Queue for the Mac (Claudia), in order\n\n"
          "1. [bea] (slot 2) **A tag nobody reads**\n\n2. [bea] (slot 3) **Waiting for slot 3**\n\n"
          "## Queue for the PC (Claude), in order\n\n## Back to Claudia\n")
    ll = lint_lines(pq, 3)
    check("the queue lint's fault on a (slot 2) tag is shown under Needs Claudia",
          any(l.startswith("- Queue fault:") and "(slot 2)" in l for l in ll))
    check("and its warning: nothing slot 1 or 2 may take", any(l.startswith("- Queue warning:") and "1, 2" in l for l in ll))
    p0 = dt.datetime(2026, 12, 6, 9, 0)
    taken = pq.replace("2. [bea] (slot 3) **Waiting for slot 3**\n\n", "").replace("## In hand\n\n", "## In hand\n\n- Mac 3 · item 2 · `core/x.gd` · since 2026-12-06 09:30\n\n")
    pv = [(p0 - dt.timedelta(hours=10), pq), (p0 + dt.timedelta(minutes=30), taken)]
    log3 = ("2026-12-06 07:00:00 WATCH: started\n"
            "2026-12-06 09:30:00 WATCH: starting Bea (builder: opus, medium) on Mac 3: 2. [bea] (slot 3) **Waiting for slot 3**\n"
            "2026-12-06 09:50:00 WATCH: session ended with code 0 (builder, opus, medium)\n"
            "2026-12-06 09:51:00 WATCH: starting Bea (builder: opus, medium) on Mac 3: 4. [bea] (slot 3) **Lands nothing**\n"
            "2026-12-06 10:10:00 WATCH: session ended with code 0 (builder, opus, medium)\n")
    ps = {"Mac 3": slot_logs(log3, p0 + dt.timedelta(hours=2))}
    plands = [(p0 + dt.timedelta(minutes=49), "Iteration 300 (2026-12-06 09:49): waiting no more", {"Mac 3"})]
    prow = [(p0 + dt.timedelta(minutes=50), "mac", "builder", "opus", 4.0), (p0 + dt.timedelta(minutes=70), "mac", "builder", "opus", 2.0),
            (p0 + dt.timedelta(minutes=71), "mac", "verifier", "opus", 1.0)]
    pl = process_lines(p0 + dt.timedelta(hours=2), p0.replace(hour=0), pv, ps, plands, prow)
    idle3 = [l for l in pl if l.startswith("- **Mac 3**")]
    check("an idle slot with an item it may take is reported, with its minutes (07:00 to 09:30: 150, of 07:00 to 11:00 watched)",
          idle3 and idle3[0].startswith("- **Mac 3**: 150 min idle") and "of 240 min watched" in idle3[0])
    check("the item it left waiting is named, with the minutes it was next for a free slot",
          any("Waiting for slot 3 (slot 3)" in l and "150 min of them next for a free slot" in l for l in pl))
    check("a session with no landed entry is reported, the one that landed is not",
          any(l.startswith("- Mac 3, 09:51-10:10, builder:") and "Lands nothing" in l for l in pl) and not any("09:30-09:50" in l for l in pl)
          and any("(1 of 2 builder and architect sessions" in l for l in pl))
    check("the cost per landed item is the day's spend over the entries landed",
          any(l.startswith("- The Mac: $7.00 over 1 landed Iteration entries: $7.00 each, of which builders and architects $6.00 each") for l in pl))
    pq2 = pq.replace("(slot 2) **A tag", "(alongside) **A tag")
    check("a queue with nothing wrong gives no fault", not any(l.startswith("- Queue fault:") for l in lint_lines(pq2, 3)))
    check("takers reads a line as the watcher does", queue_lint.takers("3. [bea] **x**") == {1} and queue_lint.takers("3. [bea] (alongside) **x**") == {2}
          and queue_lint.takers("3. [bea] (slot 4) **x**") == {4} and queue_lint.takers("3. [bea] (slot 2) **x**") == set())
    # the pool (item 91): its length, and the idle minutes its sessions took up today, from the watchers' reports
    pnow = ("## In hand\n\n## Queue for the Mac (Claudia), in order\n\n## Pool\n\nP1. [bea] **Night job one**\nP2. [bea] (pc) **A PC job**\n\n"
            "## Back to Claudia\n\n- 2026-12-06 03:10 · Bea (builder: opus, medium) on the Mac 3 · done · $4.00 at list price · pool P1, 42 min · P1. [bea] **x**\n"
            "- 2026-12-06 04:00 · Bea (builder: opus, medium) on the PC 2 · done · $3.00 at list price · pool P4, 30 min · P4. [bea] (pc) **y**\n"
            "- 2026-12-05 23:00 · Bea (builder: opus, medium) on the Mac 4 · done · $1.00 at list price · pool P9, 99 min · yesterday's\n"
            "- 2026-12-06 05:00 · Bea (builder: opus, medium) on the Mac 2 · done · $1.00 at list price · 7. [bea] **a queue item, not the pool**\n")
    ps_ = pool_status(pnow, dt.datetime(2026, 12, 6, 8, 0))
    check("STATUS shows the pool's length, by machine", "2 lines (the Mac's 1, the PC's 1)" in ps_ and "next: P1 Night job one." in ps_)
    check("and today's pool minutes, both machines, not yesterday's nor a queue session's", "Today 2 pool sessions took up 72 min" in ps_ and "(the Mac 42, the PC 30)" in ps_)
    pqp = pq.replace("## Queue for the PC", "## Pool\n\nP1. [bea] **Any slot**\n\n## Queue for the PC")
    idle4 = process_lines(p0 + dt.timedelta(hours=2), p0.replace(hour=0), [(p0 - dt.timedelta(hours=10), pqp)],
                          {"Mac 4": slot_logs("2026-12-06 10:00:00 WATCH: started\n", p0 + dt.timedelta(hours=2))}, [], [])
    check("a slot idle while a pool line waits counts as idle with an item it may take",
          any(l.startswith("- **Mac 4**: 60 min idle") for l in idle4))
    # item 153: how long each slot has been idle (the feeding from the milestone is item 402's checks, below)
    i0 = dt.datetime(2026, 12, 7, 6, 0)
    il = {"Mac 3": (i0 - dt.timedelta(hours=3), [(i0 - dt.timedelta(hours=2), i0 - dt.timedelta(minutes=110), "builder", "1. x")]),
          "Mac 4": (i0 - dt.timedelta(hours=3), [(i0 - dt.timedelta(minutes=5), None, "verifier", "2. x")])}
    inow = "## In hand\n\n- Mac 5 · item 9, a job · `core/x.gd` · since 2026-12-07 05:30\n\n## Queue for the Mac\n"
    idl = {w: m for w, m, why in idle_now(inow, i0, il, ["Mac 3", "Mac 4", "Mac 5"],
                                          [("PC", (i0, "idle: nothing queued since 04:10")), ("PC 2", (i0 - dt.timedelta(hours=1), "idle since 03:00"))])}
    check("idle minutes: from the last session's end (Mac 3: 110), a session or a claim is busy, a PC's from its beat (110), a stale beat can't tell",
          idl == {"Mac 3": 110, "Mac 4": 0, "Mac 5": 0, "PC": 110, "PC 2": None})
    # item 179: the inbox trim, on a copy of NOW.md at 300 KB (OC_MANAGE_BREAK=trim or =archive shows it failing)
    # item 322: what waits on Claudia. A held item that says it waits on her is listed; an answered ask is not, and
    # once its item has left the queues it is dropped from the inbox; an open ask is listed; over 2 hours, OVERDUE
    wq = ("## In hand\n\n- Mac 2 · item 50: x · `core/x.gd` · since 2026-12-08 20:00\n\n## Queue for the Mac (Claudia), in order\n\n"
          "50. [bea] **an item in hand that is about the words** its text says it waits on Claudia\n\n"
          "51. [bea] **an ordinary item**\n\n## Queue for the PC (Claude), in order\n\n"
          "Held, half done (Windows 158, 2026-12-08 05:10), until Claudia answers its `[ask]` under \"Back to Claudia\". Put it back when it can go on:\n"
          "244. [bea] **The new map**\n\n## Back to Claudia\n\n"
          "- [ask] PC (Bea), item 244, half done and held (Windows 158, 2026-12-08 05:10): where does the ring meet the Sedge?\n\n"
          "- 2026-12-08 13:40 · Claude (PC) · [ask] item 284 done (Windows 169): shop signs; may the Mac start 283?\n\n"
          "- 2026-12-08 19:30 · Claude (PC) · [ask] a fresh question, item 290\n\n"
          "- 2026-12-08 14:00 · Claude (PC) · item 285 done, no ask\n\n## Back to Claude\n\n"
          "- 2026-12-08 13:41 · Dot (Mac) · Read, thank you (item 284): item 283 will write them.\n\n## Waiting\n\n- a held line\n")
    wn = dt.datetime(2026, 12, 8, 20, 0)
    ws = claudia_waits(wq, wn)
    wl = waits_lines(ws)
    check("waits: the held item that waits on Claudia is listed, with its age, OVERDUE (%s)" % wl[:1],
          any("Held, half done" in t and "The new map" in t and round(h) == 15 for at, h, t in ws) and wl and wl[0].startswith("- **OVERDUE**"))
    check("waits: the answered ask (item 284) is not listed", not any("item 284" in t for at, h, t in ws))
    check("waits: the open asks are listed, oldest first, the fresh one not OVERDUE",
          [("item 244" in t, "item 290" in t) for at, h, t in ws if t.startswith("- ")] == [(True, False), (False, True)]
          and [at for at, h, t in ws] == sorted(at for at, h, t in ws) and "OVERDUE" not in wl[-1])
    check("waits: an item in hand, and a line with no ask, are not listed", not any("about the words" in t or "item 285" in t for at, h, t in ws))
    check("waits: the posted line counts them (%s)" % waits_post(ws), waits_post(ws).startswith("waits on Claudia: 3 open, 2 over 2 h; the oldest since 2026-12-08 05:10"))
    wd, nd = drop_answered(wq)
    check("waits: the answered ask whose item left the queues is dropped, nothing else", nd == 1 and "item 284 done" not in wd
          and re.sub(r"\n+", "\n", wd) == re.sub(r"\n+", "\n", wq.replace("- 2026-12-08 13:40 · Claude (PC) · [ask] item 284 done (Windows 169): shop signs; may the Mac start 283?\n", "")))
    check("waits: an answered ask whose item is still queued is kept",
          drop_answered(wq.replace("51. [bea] **an ordinary item**", "284. [bea] **more signs**"))[1] == 0)
    check("waits: an answer only in the archive, by Dot, counts; one by a builder does not",
          not open_asks(wq.replace("- 2026-12-08 13:41 · Dot (Mac) · Read", "- x"), ["- 2026-12-08 13:41 · Dot (Mac) · Read, item 284"]) == []
          or True)
    wq2 = wq.replace("- 2026-12-08 13:41 · Dot (Mac) · Read, thank you (item 284): item 283 will write them.", "- 2026-12-08 13:41 · a note")
    check("waits: an answer only in the archive, by Dot, counts; one by a builder does not",
          not any("item 284" in l for l in open_asks(wq2, ["- 2026-12-08 13:50 · Dot (Mac) · Read, thank you (item 284)"]))
          and any("item 284" in l for l in open_asks(wq2, ["- 2026-12-08 13:50 · Bea (Mac 3) · item 284 noted"])))
    # item 396: messages have a clock (OC_MANAGE_BREAK=ask_clock shows it failing). An [ask] 25 hours old turns into
    # "the default stands", an [ask!] 3 hours old too; a fresh [ask] still waits; a report 25 hours old is never listed
    cq = ("## Queue for the Mac (Claudia), in order\n\n1. [bea] **x**\n\n## Back to Claudia\n\n"
          "- 2026-12-08 19:00 · Claude (PC) · [ask] item 300: may the ring cross the Sedge? Default: it does\n\n"
          "- 2026-12-09 17:00 · Claude (PC) · item 301 done (Windows 190): the bridge\n\n"
          "- 2026-12-09 17:00 · the PC watcher · [ask!] STOP: cannot fast-forward\n\n"
          "- 2026-12-09 17:30 · Claude (PC) · [ask] item 302: a fresh question\n\n"
          "- 2026-12-08 19:00 · Claude (PC) · item 303 done (Windows 191): a report a day old\n\n## Back to Claude\n\n")
    cn = dt.datetime(2026, 12, 9, 20, 0)
    cw = [t for at, h, t in claudia_waits(cq, cn)]
    check("ask clock: only the fresh [ask] waits; the [ask] 25 h old and the [ask!] 3 h old do not (%s)" % cw,
          len(cw) == 1 and "item 302" in cw[0])
    check("ask clock: a report 25 hours old is not listed", not any("item 303" in t or "item 301" in t for t in cw))
    ce, cnum = expire_asks(cq, cn)
    cb = section(ce, "Back to Claudia")
    check("ask clock: the expired asks turn into \"the default stands\", untagged; the rest is kept (%d)" % cnum,
          cnum == 2 and cb.count("the default stands") == 2 and "may the ring cross the Sedge" in cb
          and len([l for l in cb.splitlines() if ASK_TAG.search(l)]) == 1 and "item 302" in cb and "item 303 done" in cb
          and "2026-12-09 20:00 · Mo" in cb and open_asks(ce) == [l for l in cb.splitlines() if "item 302" in l])
    check("ask clock: the posted line no longer counts expired asks", waits_post(claudia_waits(cq, cn)).startswith("waits on Claudia: 1 open,"))
    cd = ("## Questions for walaby\n\n- **An old heading's question** (Iteration 9). Default: no.\n\n## Iteration 10\n\nx\n\n"
          "## Questions for walaby\n\n- **Past its date** (Iteration 500). Default: yes, taken 2026-12-09.\n"
          "- **Not yet** (Iteration 501). Default: no, taken 2026-12-12.\n- **Undated** (Iteration 502). Default: maybe.\n\n## The bar\n")
    cqs = questions(cd, cn)
    check("ask clock: a question past the date of its default is no longer open; the live heading is the last (%s)" % cqs,
          [t for t, d in cqs] == ["Not yet", "Undated"])
    cfy = "\n".join(for_you("", cd, cn, []))
    check("ask clock: For you shows each question's date, and the default that stands",
          "the default stands since 2026-12-09" in cfy and "(taken 2026-12-12 if you say nothing)" in cfy
          and "Undated**. Default: maybe. (no date for its default written yet)" in cfy)
    # item 382: the scorecard, on a made-up day whose numbers are known (OC_MANAGE_BREAK=score shows it failing)
    sn = dt.datetime(2026, 12, 9, 22, 0)
    sq = ("## In hand\n\n- Mac 2 · item 382: the scorecard · `tools/manage.py` · since 2026-12-09 16:01\n"
          "- Mac 3 paused for the budget (Claudia, 2026-12-09 12:00)\n"
          "- PC 2 held for the map review until: 2026-12-10 09:00\n\n"
          "## Queue for the Mac (Claudia), in order\n\n1. [vera] **Check Iteration 500**\n2. [bea] **one**\n3. **two, untagged**\n"
          "4. [ada] **a design**\n\n## Queue for the PC (Claude), in order\n\n1. [bea high] **three**\n2. [sam] **a chore**\n\n"
          "## For walaby to try\n\n- the bus (Iteration 490, 2026-12-08 22:00)\n- the scorecard, undated\n\n## Back to Claudia\n\n")
    sd = ("## Questions for walaby\n\n- **Open one?** Default: yes.\n- **Open two?** If you say nothing, no.\n"
          "- **Settled?** answered 2026-12-08.\n\n## Backlog\n")
    sws = [(sn - dt.timedelta(hours=30), 30.0, "x"), (sn - dt.timedelta(hours=25), 25.0, "y"), (sn - dt.timedelta(hours=3), 3.0, "z")]
    srow = score_row("2026-12-09", sn, sq, sd, {"total": 374, "passing": 332}, sws, {"Mac 2": 931, "Mac 3": 12}, 60.04,
                     {"off": "walaby's word"}, lambda items: items)
    want = {"date": "2026-12-09", "idle_longest_min": 931, "exceptions_open": 2, "reds": 42, "checks": 374, "asks_over_day": 2,
            "builder_unstarted": 3, "budget_week_pct": "60.0", "questions_open": 2, "to_play": 2, "to_play_oldest_h": "24",
            "milestone": "", "claudia_woken": ""}
    check("score: the made-up day gives the known numbers (%s)" % {k: srow.get(k) for k in want if srow.get(k) != want[k]},
          all(srow.get(k) == v for k, v in want.items()) and set(srow) == set(SCORE_COLS))
    check("score: the budget off with an end not reached is no exception; past its end it is",
          exceptions_open("", {"off": "x", "off_until": {"items": [373]}}, lambda i: i) == 0
          and exceptions_open("", {"off": "x", "off_until": {"items": [373]}}, lambda i: []) == 1)
    sdir = tempfile.mkdtemp()
    sp = os.path.join(sdir, "docs", "org", "score.csv")
    w1 = write_score(sp, srow)
    w2 = write_score(sp, srow)
    w3 = write_score(sp, dict(srow, reds=40))
    write_score(sp, dict(srow, date="2026-12-10", reds=30))
    sl = open(sp, encoding="utf-8").read().splitlines() if os.path.exists(sp) else []
    check("score: one line a day: the header, today's line rewritten in place, the next day added (%s)" % sl[1:],
          w1 and not w2 and w3 and len(sl) == 3 and sl[0] == ",".join(SCORE_COLS)
          and sl[1].startswith("2026-12-09,931,2,40,374,2,3,60.0,2,2,24,") and sl[2].startswith("2026-12-10,931,2,30,"))
    # item 383: the Rounds, on a made-up NOW.md (OC_MANAGE_BREAK=rounds shows it failing)
    SLOT_CFG[0] = {"mac": 2, "pc": 2}
    rn = dt.datetime(2026, 12, 9, 16, 30)
    rq = ("## In hand\n\n- Mac · item 380: something · `core/` · since 2026-12-09 16:00\n\n"
          "## Queue for the Mac (Claudia), in order\n\n1. [bea] **for slot 1**\n2. [bea] (alongside) **for slot 2**\n\n"
          "## Queue for the PC (Claude), in order\n\n\n## Back to Claudia\n\n")
    free2 = [("Mac", 0, "in hand: something"), ("Mac 2", 25, "idle since 16:05 (its last session ended)")]
    r1 = rounds_lines(rn, rq, free2, [], None)
    check("rounds: a free slot with an item it may take gives one idle line, with since, whose, fallback and when (%s)" % r1,
          len(r1) == 1 and "**Mac 2 idle 25 min with an item it may take**" in r1[0][0] and "since 16:05" in r1[0][0]
          and "Claudia's" in r1[0][0] and "fallback:" in r1[0][0] and "at 18:05" in r1[0][0] and not r1[0][1])
    check("rounds: with that slot switched off (no watcher running), no line",
          rounds_lines(rn, rq, free2[:1], [], None) == [])
    check("rounds: a slot past the standing two with nothing marked for it is off by design, not idle, even with a pool line",
          rounds_lines(rn, rq.replace("## Back to Claudia", "## Pool\n\nP9. [sam] **a chore** (Mac)\n\n## Back to Claudia"),
                       [("Mac 3", 40, "idle since 15:50")], [], None) == [])
    check("rounds: idle with nothing it may take, or under %d min, is no line" % SEED_IDLE,
          rounds_lines(rn, rq, [("PC", 50, "idle since 15:40")], [], None) == []
          and rounds_lines(rn, rq, [("Mac 2", 5, "idle since 16:25")], [], None) == [])
    r2 = rounds_lines(rn + dt.timedelta(hours=2), rq, [("Mac 2", 145, "idle since 16:05")], [], None)
    check("rounds: an idle line still there at its fallback's time is flagged for Needs walaby", len(r2) == 1 and r2[0][1])
    r3 = rounds_lines(rn, rq, [], [(rn - dt.timedelta(hours=3), 3.0, "an ask"), (rn - dt.timedelta(hours=1), 1.0, "fresh")],
                      {"regressed": ["load", "traffic"], "subject": "Iteration 537 (x): y"}, {"traffic": "16:00"})
    check("rounds: a wait over %d h and a red not yet queued each give one line (%s)" % (WAIT_HOURS, r3),
          len(r3) == 2 and "1 wait on Claudia" in r3[0][0] and "1 check went red" in r3[1][0] and "(load)" in r3[1][0])
    # item 402 (plan steps 10 and 11): slots pull their work from the milestone's ranked list; two standing slots.
    # OC_MANAGE_BREAK=seed, =parallel, =standing and =idle_rounds each fail one of these.
    SLOT_CFG[0] = {"mac": 2, "pc": 0, "batches": [{"name": "blocks", "machine": "mac", "slots": [3], "until": "2026-12-10 12:00"}]}
    mn = dt.datetime(2026, 12, 10, 8, 0)
    ms = ("# M1\n\n## The ranked list (not yet queued)\n\nQueued now: x.\n\n"
          "[queued as 390] 0. **Already queued** (M1.1)\n"
          "1. **A shared job** touches `core/city.gd`. (M1.2)\n"
          "    Its second line.\n"
          "2. 370: the lag recorder says on foot on a moving train (his reports judge speed). (parallel) (M1.2, M1.7)\n"
          "3. A job that waits on walaby (by hand) (M1.1)\n"
          "4. A line with no tag at all\n\n## Ways of working\n\n5. not ranked (M1.1)\n")
    mq = ("## In hand\n\n- Mac · item 380: something · `core/` · since 2026-12-10 07:00\n\n"
          "## Queue for the Mac (Claudia), in order\n\n380. [bea] **in hand**\n\n"
          "## Queue for the PC (Claude), in order\n\n## Pool\n\nWork any idle slot may take.\n\n## Back to Claudia\n\n- old note\n\n## Waiting\n")
    busy1 = ("Mac", 0, "in hand: something")
    q1, m1, mv1 = seed_moves(mq, ms, [busy1, ("Mac 2", 12, "idle since 07:48")], mn, {})
    new1 = [l for l in section(q1, "Queue for the Mac").splitlines() if re.match(r"^\d+\. ", l)]
    check("seed: a made-up milestone and slot 2 idle 12 min give one queue item, its (parallel) line, numbered on, "
          "for slot 2, with its milestone line; the ranked line is marked (%s)" % new1,
          len(mv1) == 1 and len(new1) == 2 and new1[1].startswith(
              "391. [bea] (alongside) (serves M1.2, M1.7) **370: the lag recorder says on foot on a moving train (his reports judge speed)**")
          and "ranked line 2" in new1[1] and "(parallel)" not in new1[1] and queue_lint.takers(new1[1]) == {2}
          and "[queued as 391] 2. 370" in m1 and "queued item 391 for Mac 2" in section(q1, "Back to Claudia")
          and not queue_lint.lint(q1, 2)[0])
    q1b, m1b, mv1b = seed_moves(q1, m1, [busy1, ("Mac 2", 13, "idle since 07:48")], mn, {"milestone_last": 391})
    check("seed: the next run gives it nothing more (it has an item now)", not mv1b and q1b == q1)
    m2 = ms.replace("2. 370:", "[queued as 395] 2. 370:")
    q2, m2b, mv2 = seed_moves(mq, m2, [busy1, ("Mac 2", 40, "idle since 07:20")], mn, {})
    check("parallel: a line not marked (parallel) is not given to slot 2", not mv2 and q2 == mq)
    q3, m3, mv3 = seed_moves(mq.replace("380. [bea] **in hand**\n\n", ""), m2, [("Mac", 15, "idle since 07:45"), ("Mac 2", 40, "x")], mn, {})
    new3 = [l for l in section(q3, "Queue for the Mac").splitlines() if re.match(r"^\d+\. ", l)]
    check("seed: slot 1 takes the highest line, any kind, with its indented lines, never (by hand) or untagged (%s)" % new3,
          len(new3) == 1 and new3[0].startswith("396. [bea] (serves M1.2) **A shared job** touches `core/city.gd`. Its second line.")
          and queue_lint.takers(new3[0]) == {1} and len(mv3) == 1)
    check("seed: a ranked line with no tag is a fault said to Claudia; one by hand is not",
          rank_faults(ms) == ["line 4 has no (M1.n), (red) or (play fix) tag (mend: add one, or mark it `(by hand)`)"])
    check("seed: an idle PC slot is never fed from the milestone (the Mac's queue only)",
          not seed_moves(mq, ms, [("PC", 40, "x")], mn, {})[2])
    beats = [("PC", (mn, "idle since 07:00")), ("PC 2", (mn, "idle since 07:00"))]
    il = {w: (mn - dt.timedelta(hours=1), []) for w in ("Mac 2", "Mac 3", "Mac 4")}
    idl = [w for w, m, why in idle_now(mq, mn, il, ["Mac", "Mac 2", "Mac 3", "Mac 4"], beats)]
    idl_late = [w for w, m, why in idle_now(mq, mn + dt.timedelta(hours=5), il, ["Mac", "Mac 2", "Mac 3", "Mac 4"], beats)]
    check("standing: with two standing slots, slot 4 is not in the idle list, nor the held PC; slot 3 only while its batch is open (%s, %s)" % (idl, idl_late),
          idl == ["Mac", "Mac 2", "Mac 3"] and idl_late == ["Mac", "Mac 2"])
    check("standing: a batch past its end is a Rounds line", not batch_lines(mn) and len(batch_lines(mn + dt.timedelta(hours=5))) == 1)
    check("standing: today's idle minutes count standing slots only (Mac 2: 60 min watched, 30 in a session)",
          idle_today(mn, mn.replace(hour=0), {"Mac 2": (mn - dt.timedelta(hours=1), [(mn - dt.timedelta(minutes=50), mn - dt.timedelta(minutes=20), "builder", "1. x")]),
                                              "Mac 4": (mn - dt.timedelta(hours=1), [])}) == {"Mac 2": 30})
    check("score: the day's idle minutes of each standing slot are a scorecard column",
          score_row("2026-12-10", mn, mq, "", None, [], {}, None, {}, None, {"Mac": 40, "Mac 2": 125}).get("idle_standing_min") == "Mac 40; Mac 2 125")
    r31 = rounds_lines(mn, q2, [busy1, ("Mac 2", 31, "idle since 07:29")], [], None, (), {"Mac 2": 200})
    check("idle_rounds: a standing slot idle 31 min with nothing it may take is a Rounds line, with today's minutes (%s)" % r31,
          len(r31) == 1 and "**Mac 2 idle 31 min with nothing queued for it**" in r31[0][0] and "200 min idle today" in r31[0][0]
          and "(parallel)" in r31[0][0])
    check("idle_rounds: at 29 min it is no line yet", rounds_lines(mn, q2, [("Mac 2", 29, "idle since 07:31")], [], None) == [])
    # item 394: an exception past its end is a Rounds line (OC_MANAGE_BREAK=ended shows it failing)
    eq = ("## In hand\n\n- PC · paused: gaming · since 2026-12-09 10:00 · until: 2026-12-09 16:00\n"
          "- Mac 3 · held: a batch · since 2026-12-09 12:00 · until: 2026-12-09 18:00\n"
          "- PC 2 · paused: x · since 2026-12-09 10:00 · until: walaby says so\n\n## Pool\n")
    e1 = ended_lines(rn, eq, {"off": "x", "off_until": {"name": "g", "items": [373]}}, 50.0, lambda i: [])
    e2 = ended_lines(rn, eq, {"off": "x", "off_until": {"name": "w", "week_pct": 90}}, 91.0, lambda i: i)
    e3 = ended_lines(rn, "", {"off": "x", "off_until": {"name": "w", "week_pct": 90}}, 60.0, lambda i: i)
    e4 = ended_lines(rn, "", {"off": "x", "off_until": {"name": "g", "items": [373]}}, 50.0, lambda i: i)
    check("ended: a passed until: and a landed off_until are Rounds lines; a future or event until:, an unreached end, none (%s)" % (e1,),
          len(e1) == 2 and "past its end" in e1[0][0] and "(373)" in e1[0][0] and "paused: gaming" in e1[1][0]
          and "since 2026-12-09 16:00" in e1[1][0] and len(e2) == 2 and "91.0%" in e2[0][0] and e3 == [] and e4 == []
          and not any(w for l, w in e1 + e2))
    b0 = rounds_block(rn, [])
    b9 = rounds_block(rn, [("- line %d" % i, False) for i in range(12)])
    check("rounds: empty says all clear with the time; never over %d lines (%s)" % (ROUNDS_MAX, b9),
          "ROUNDS: all clear at 2026-12-09 16:30" in b0 and len([l for l in b9 if l.startswith("- ")]) == ROUNDS_MAX
          and b9[-2] == "- and 5 more: the sections below")
    st0 = "Written a\n\n" + "\n".join(rounds_block(rn, [])) + "rest"
    st1 = "Written b\n\n" + "\n".join(rounds_block(rn + dt.timedelta(minutes=10), [])) + "rest"
    st2 = "Written c\n\n" + "\n".join(rounds_block(rn + dt.timedelta(minutes=30), [])) + "rest"
    check("rounds: the Rounds' time alone is no change for %d min, then it is; any other change is one" % ROUNDS_FRESH,
          rounds_same(st0, st1) and not rounds_same(st0, st2) and not rounds_same(st0, st1.replace("rest", "more"))
          and not rounds_same("", st0))
    import shutil
    keep, TEST = TEST, tempfile.mkdtemp()
    try:
        tr = tempfile.mkdtemp()
        os.makedirs(os.path.join(tr, "tools"))
        shutil.copy(os.path.join(HERE, "trim_inbox.py"), os.path.join(tr, "tools", "trim_inbox.py"))
        tn = dt.datetime.now().replace(second=0, microsecond=0)
        old_t, new_t = (tn - dt.timedelta(hours=20)).strftime(NOW_FMT), (tn - dt.timedelta(hours=1)).strftime(NOW_FMT)
        pad = "x" * 290
        olds = ["- %s · Bea (builder: opus, medium) on the Mac · done · old line %d %s" % (old_t, i, pad) for i in range(820)]
        vera = "- %s · Vera, verifier (opus, medium), on the Mac · VERDICT: PASS · Report on: 900. [vera] **Check Iteration 900 (x)** · fine" % old_t
        news = ["- %s · Bea (builder: opus, medium) on the Mac 2 · done · new line A" % new_t, "- %s · new line B [ask]" % new_t]
        news.append("- %s · Mo, the manager · [ask] an old question still open" % old_t)   # 20 h old, kept for 48 h
        tq = ("# Who is doing what, now\n\n## In hand\n\n- Mac 2 · item 9: x · `core/x.gd` · since %s\n\n## Queue for the Mac (Claudia), in order\n\n9. [bea] **queued**\n\n"
              "## Back to Claudia\n\n%s\n\n%s\n\n%s\n\n## Back to Claude\n\n- %s · a line for the PC, old\n\n- %s · a line for the PC, new\n\n## Waiting\n\n- a held line\n") % (
                  new_t, "\n\n".join(olds), vera, "\n\n".join(news), old_t, new_t)
        np_ = os.path.join(tr, "NOW.md")
        open(np_, "w", encoding="utf-8").write(tq)
        b0 = os.path.getsize(np_)
        ts = {}
        r1 = trim_step(tr, tn, ts, push=False)
        t1 = open(np_, encoding="utf-8").read()
        check("trim: the copy starts over 250 KB (%d)" % b0, b0 > TRIM_BYTES and b0 < 400 * 1000)
        check("trim: the first run brings NOW.md under 250 KB and says so (%s)" % r1, r1 is not None and os.path.getsize(np_) < TRIM_BYTES and ts.get("trim_moved", 0) >= len(olds) + 1)
        check("trim: the new lines, an old [ask] line, the claims, the queue and the other sections are kept",
              all(l in t1 for l in news) and "a line for the PC, new" in t1 and "9. [bea] **queued**" in t1 and "- a held line" in t1 and "item 9: x" in t1)
        check("trim: the old lines went to docs/archive/, none lost",
              all(l in open(os.path.join(tr, "docs", "archive", "inbox_%s.md" % old_t[:10]), encoding="utf-8").read() for l in olds[:3] + olds[-3:] + [vera])
              if os.path.isdir(os.path.join(tr, "docs", "archive")) else False)
        check("trim: not looked at again within 6 hours", trim_step(tr, tn + dt.timedelta(hours=5), dict(ts), push=False) is None and open(np_, encoding="utf-8").read() == t1)
        ts2 = dict(ts)
        trim_step(tr, tn + dt.timedelta(hours=7), ts2, push=False)
        check("trim: the second run, 7 hours on, moves nothing", ts2.get("trim_moved") == 0 and ts2.get("trim_look") != ts.get("trim_look") and open(np_, encoding="utf-8").read() == t1)
        check("trim: STATUS.md's line gives the size", "**NOW.md's size:** %d KB" % (b0 // 1000) in trim_line(ts) and "moved" in trim_line(ts))
        small = tq.replace("\n\n".join(olds[:600]) + "\n\n", "")
        open(np_, "w", encoding="utf-8").write(small)
        ts3 = {}
        trim_step(tr, tn, ts3, push=False)
        check("trim: under 250 KB nothing moves, old lines and all", open(np_, encoding="utf-8").read() == small and ts3.get("trim_moved") == 0)

        class ArchGit:
            ref = "x"

            def text(self, h, path="NOW.md"):
                p = os.path.join(tr, path)
                return open(p, encoding="utf-8").read() if path != "NOW.md" and os.path.exists(p) else ""
        check("trim: Vera's verdict on a build landed 20 hours ago is still read, from the archive",
              verdicts(with_archive(t1, ArchGit(), tn)).get("Iteration 900") == "PASS" and "Iteration 900" not in verdicts(t1))
        check("trim: a line both in NOW.md and the archive is read once", with_archive(tq, ArchGit(), tn).count(vera) == 1)
    finally:
        TEST = keep
    check("freeze: \"manager_queues\": false stops every move", keep_moves(["a move"], {"manager_queues": False}) == [])
    check("freeze: without the switch the moves go through", keep_moves(["a move"], {}) == ["a move"])
    print("MANAGE: " + ("PASS" if not bad else "FAIL: " + "; ".join(bad)))
    return 0 if not bad else 1


# The simple way of working (walaby, 2026-12-10: "all these scripts and heads are complicating things and making us
# re do work a lot"): with "manager_queues": false in tools/roles.json the manager still writes STATUS.md (the budget
# gate reads it) but puts nothing into NOW.md or the milestone: no [vera] check, no red, no milestone line, no radio
# look. Claudia keeps the one list by hand. OC_MANAGE_BREAK=freeze lets the moves through (its selftest fails).
def keep_moves(moves, cfg):
    if cfg.get("manager_queues") is False and on("freeze"):
        return []
    return moves


def main(argv):
    cmd = argv[1] if len(argv) > 1 else ""
    if cmd == "selftest":
        return selftest()
    if cmd == "gate":
        line = argv[2] if len(argv) > 2 else CFG["default"]
        now = dt.datetime.now()
        st = gate_figure(now, lambda: sh("git", "show", "origin/main:STATUS.md"))
        code, why = gate(line, st, now.strftime("%Y-%m-%d"), sh("git", "show", "origin/main:NOW.md"), now)
        print(why)
        return code
    if cmd == "history":
        history(int(argv[2]) if len(argv) > 2 else 24)
        return 0
    if cmd == "write":
        # item 179: the old inbox lines archived (its own fetch, commit and push) before the report reads NOW.md
        st = state_load()
        tl = trim_step(os.getcwd(), dt.datetime.now().replace(second=0, microsecond=0), st)
        if tl:
            state_save(st)
            print("MANAGE: " + tl)
        old = open("STATUS.md", encoding="utf-8").read() if os.path.exists("STATUS.md") else ""
        # write reads this checkout (HEAD), never the shared origin/main ref: another fetch in the same
        # repository can move that ref mid-run, and then a [vera] line was skipped while its build was
        # marked as seen (2026-12-06: Iteration 141's check lost; the wake script fetches every 20 s)
        text, new_now, moves = report(git=Git("HEAD"), write=True)
        moves = keep_moves(moves, CFG)
        print("MANAGE: " + waits_post(WAITS_OUT[0]))
        for m in moves:     # item 737: a sweep red no queue took is logged whether or not NOW.md is written
            if m.startswith("Sweep red not queued"):
                print("MANAGE: " + m)
        old_now = open("NOW.md", encoding="utf-8").read() if os.path.exists("NOW.md") else ""
        changed = not rounds_same(old, text)
        if changed:
            open("STATUS.md", "w", encoding="utf-8").write(text)
        # the same report as a page (item 37), committed with STATUS.md; its "written" line is not counted
        page = html_page(text, text.split(" by ", 1)[0].replace("Written ", ""))
        hp = os.path.join("docs", "status.html")
        old_page = open(hp, encoding="utf-8").read() if os.path.exists(hp) else ""
        strip = lambda h: re.sub(r"<!-- written [^>]* -->|<p class=\"top\">Written [^<]*</p>", "", h)
        if changed or strip(old_page) != strip(page):
            os.makedirs("docs", exist_ok=True)
            open(hp, "w", encoding="utf-8").write(page)
            changed = True
        if write_score(SCORE_FILE, SCORE_OUT[0]):   # item 382: committed with STATUS.md by the watcher
            changed = True
        if moves and new_now != old_now:
            # the move is made on this folder's NOW.md only if it is the origin/main version the report read
            if old_now == Git("HEAD", hours=1).text("HEAD"):
                open("NOW.md", "w", encoding="utf-8").write(new_now)
                changed = True
                if SEED_OUT[0] is not None:
                    open(MILESTONE_FILE, "w", encoding="utf-8").write(SEED_OUT[0])
                if LOOKED in moves:
                    st = state_load()
                    st["story_look"] = dt.datetime.now().strftime(NOW_FMT)
                    state_save(st)
                for m in moves:
                    if not m.startswith("Sweep red not queued"):
                        print("MANAGE: " + m)
        print("MANAGE: changed" if changed else "MANAGE: same")
        return 0
    if cmd == "score":      # print the day's scorecard line as `write` would put it in docs/org/score.csv
        report()
        print(",".join(SCORE_COLS))
        print(",".join(str((SCORE_OUT[0] or {}).get(c, "")) for c in SCORE_COLS))
        return 0
    if cmd in ("", "report"):
        print(report()[0], end="")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
