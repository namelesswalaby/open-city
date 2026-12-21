#!/usr/bin/env python3
"""Item 735 (repair 2 of 5), end to end: no numbered item leaves NOW on a session's word.

The real tools/watch.sh --once, run by Git's bash, as the PC's first slot, in a clone whose origin is a bare
repository in a temporary folder, with a stand-in `claude` that ends as a real session does (stream-json, its
`result` line: `success` for RS 0, `error_max_turns` for RS 3). Each case starts from a fresh origin:

  1   RS 0, an own commit naming "item 735"            the item marked merged at that commit, the claim out
  2   RS 0, no commit                                  the item open, the claim out, a note, not started again
  3   RS 0, "NOTHING TO DO: item 735"                  the same
  4a  RS 0, only another machine's commit merged in, naming item 7350 / #7350 / item 999      the same
  4b  RS 0, only another machine's commit on the line (as after a rebase), naming 7350 and 999 the same
  5a  RS 3 (the turn cap), no commit                   the same
  5b  RS 3, "NOTHING TO DO: item 735"                  the same
  6   RS 3, an own commit naming "#735"                marked merged at that commit
  7a  a claim in hand, no session on it, an own commit on origin (stale_claim)   marked merged
  7b  a claim in hand whose process is lost, no own commit (stale_claim)         released, the item open
  7c  Codex's reproduction (19:09): "735. [bea] (red) **Verify the bus**" claimed, then "735. [vera] **Check the
      tram**" put above it, then an own commit (stale_claim)   the builder marked merged, the [vera] line untouched,
      and the look takes the check, never the built bus job again
  7d  the claimed builder gone from NOW while a [vera] 735 stays, an own commit on origin (stale_claim), two looks
      nothing settled: the [vera] line untouched, the claim left in hand, one note under Back to Claudia, and
      the second look commits nothing

  1b  RS 0, the item's line doubled in the PC's queue, then an own commit   nothing marked, the claim left in
      hand, one note for review, and the next look commits nothing (item 735's second mend)
  7e  the same, met by stale_claim (a claim in hand, no session on it)

  8a  item 773: a HOLD ("- PC (all slots) · HOLD until: ...") lands on origin between the watcher's claim and the start
      (origin's post-receive hook adds it on top of the claim commit)   no session starts, the claim is given back in
      one more commit, the item's line untouched, one "WATCH: hold:" line; a second look starts and commits nothing
  8b  item 773: the refresh just before the start fails (origin's upload-pack refuses the first fetch after the claim)
      no session starts, the claim is given back, the item's line untouched, one "WATCH: hold:" line naming the refresh
  8c  item 773's mend (Codex 07:46): PC slot 3, a "(slot 3)" queue item, and the first fetch after the claim refused (it is
      the slot checkout's): no session, the claim given back on origin, the item's line intact, and the work left in the
      slot's checkout (an untracked file, a changed tracked one) untouched
  8d  the same for a pool line taken by PC slot 3: the claim out, the line back on top of the pool unmarked
  8e  PC slot 3's checkout holds a change to NOW.md, so it cannot be checked out at the claim: the claim given back,
      the change left as it is
  8f, 8g, 8h  (Codex 07:50) the failed fetch after the claim on other slots and the Mac: a shared "(any)" pool line on
      Mac slot 3, an "(alongside)" queue item on Mac slot 2, a "(slot 6)" queue item on PC slot 6; each as 8c and 8d
Every case also has an identical copy of the item's line under "For walaby to try", before the PC's queue
(Codex 19:41): it is never marked.

In cases 1 to 7c the numbered item stays in NOW, with the line carried under it. The look then claims 736 after
a merged 735, and 735 again (once its state allows) after an open one.

  python tools/watch_finish_test.py [--case 1,4a]        ends WATCH_FINISH: PASS or WATCH_FINISH: FAIL
  OC_WATCH_BREAK=finish python tools/watch_finish_test.py   the old rule (the item taken out): its cases FAIL
  OC_WATCH_BREAK=holdcheck python tools/watch_finish_test.py --case 8a,8b,8c,8d,8e,8f,8g,8h   the old path after a claim: all FAIL

On Windows it runs Git's own bash (OC_BASH names another); where bash's python3 is the Microsoft Store's
stand-in, or shasum is missing, a shim in the temporary folder stands in (nothing is installed), and python is
run with PYTHONUTF8=1, as the Mac's writes UTF-8 to a pipe anyway.
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
MACHINE, CLAIM = "pc", "PC"
ITEM = "735. [bea] (red) **The watcher's test item**"
CARRIED = "   - a line carried under it"
NEXT = "736. [bea] **The next item**"
# Item 735's second mend (Codex 19:41): an identical copy of the item's line sits earlier in NOW, under "For walaby to
# try", before the PC's queue, in every case; it must never be marked
NOW = ("# Who\n\n## In hand\n\n## For walaby to try\n\n%s\n\n## Queue for the Mac (Claudia), in order\n\n"
       "## Queue for the PC (Claude), in order\n\n%s\n%s\n%s\n\n"
       "## Pool\n\nAny idle slot takes the top line.\n\n## Back to Claudia\n\n## Back to Claude\n") % (ITEM, ITEM, CARRIED, NEXT)
MERGED = "735. [bea] (red) **Merged, awaiting verification: %s; primary reader Codex, acceptance Gemini.** **The watcher's test item**"
CASES = ["1", "1b", "2", "3", "4a", "4b", "5a", "5b", "6", "7a", "7b", "7c", "7d", "7e", "8a", "8b", "8c", "8d", "8e", "8f", "8g", "8h"]
BUS, TRAM = "735. [bea] (red) **Verify the bus**", "735. [vera] **Check the tram**"   # Codex's lines, 19:09
NOWBUS = NOW.replace(ITEM, BUS)
BUSCLAIM = "- PC · item 735: Verify the bus · the files its item names · since 2026-12-20 18:40\n"


def run(cmd, cwd, env=None, timeout=60):
    return subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)


def git(d, *a):
    return run(["git"] + list(a), d)


def fwd(p):
    return p.replace("\\", "/")


def find_bash():
    if os.environ.get("OC_BASH"):
        return os.environ["OC_BASH"]
    if os.name == "nt":   # Git's bash: C:\Windows\System32\bash.exe is WSL's, not it
        ex = git(HERE, "--exec-path").stdout.strip()
        root = os.path.normpath(os.path.join(ex, "..", "..", ".."))
        for c in (os.path.join(root, "bin", "bash.exe"), os.path.join(root, "usr", "bin", "bash.exe")):
            if os.path.exists(c):
                return c
        return None
    return shutil.which("bash")


def shims(bash, tmp):
    """A folder for the front of bash's PATH: python3 and shasum where bash has none that works."""
    d = os.path.join(tmp, "shim")
    os.makedirs(d)
    # PYTHONUTF8: Windows' python writes "·" to a pipe in its own code page, which the watcher's sed (UTF-8) does not
    # match ("- PC · item 735:"); the Mac's python writes UTF-8 anyway
    env = dict(os.environ, PATH=d + os.pathsep + os.environ.get("PATH", ""), PYTHONUTF8="1")
    made = []
    if run([bash, "-c", "python3 -c 'print(42)'"], tmp, env).stdout.strip() != "42":
        open(os.path.join(d, "python3"), "w", newline="\n").write('#!/bin/sh\nexec "%s" "$@"\n' % fwd(sys.executable))
        made.append("python3")
    if run([bash, "-c", "command -v shasum"], tmp, env).returncode != 0:
        open(os.path.join(d, "shasum"), "w", newline="\n").write('#!/bin/sh\nexec sha1sum "$@"\n')
        made.append("shasum")
    for f in made:
        os.chmod(os.path.join(d, f), 0o755)
    return env, made


RESULT_OK = '{"type":"result","subtype":"success","is_error":false,"num_turns":3,"total_cost_usd":0,"result":"%s"}'
RESULT_CAP = '{"type":"result","subtype":"error_max_turns","is_error":true,"num_turns":80,"total_cost_usd":0%s}'


def fake_claude(case):
    """The stand-in session for a case: what it commits and pushes, and how it ends (its last stdout line)."""
    sh = ["#!/bin/sh", "echo \"$PWD\" >> \"$OC_FAKE_RAN\"", "echo '{\"type\":\"system\",\"subtype\":\"init\"}'"]
    own = 'echo w >> work.txt && git add work.txt && git commit -q -m "%s" && git push -q origin HEAD:main'
    if case == "1":
        sh.append(own % "Windows 602 (2026-12-20 19:00): the test's own work (item 735, repair 2 of 5)")
    elif case == "6":
        sh.append(own % "Iteration 9 (2026-12-20 19:00): mended under the cap (#735)")
    elif case == "1b":   # someone doubles the item's line in the PC's queue, then the session's own commit lands
        sh.append('python3 "$OC_FAKE_DUP" NOW.md && git commit -qam "NOW: a second copy of 735 by hand" && git push -q origin HEAD:main')
        sh.append(own % "Windows 602 (2026-12-20 19:00): the test's own work (item 735, repair 2 of 5)")
    elif case == "4a":   # another machine's commit, merged in: on the second parent, and naming other numbers
        sh += ["git checkout -q -b foreign",
               'echo f > foreign.txt && git add foreign.txt && git commit -q -m "Iteration 999 (2026-12-20 19:00): another machine (item 7350, #7350, item 999)"',
               "git checkout -q main",
               "git merge -q --no-ff -m \"Merge another machine's work\" foreign && git push -q origin HEAD:main"]
    elif case == "4b":   # another machine's commit on the first-parent line (as after a rebase), naming other numbers
        sh.append('echo f > foreign.txt && git add foreign.txt && git commit -q -m "Iteration 999 (2026-12-20 19:00): another machine" '
                  '-m "Names item 7350, #7350 and item 999, never the test item." && git push -q origin HEAD:main')
    if case in ("1", "1b", "2", "4a", "4b"):
        sh += ["echo '%s'" % (RESULT_OK % "Done what there was."), "exit 0"]
    elif case == "3":
        sh += ["echo '%s'" % (RESULT_OK % "Already mended elsewhere.\\nNOTHING TO DO: item 735"), "exit 0"]
    elif case in ("5a", "6"):
        sh += ["echo '%s'" % (RESULT_CAP % ""), "exit 1"]
    elif case == "5b":
        sh += ["echo '%s'" % (RESULT_CAP % ',"result":"Looked and found it mended.\\nNOTHING TO DO: item 735"'), "exit 1"]
    else:                # 7a, 7b, 8a to 8h: the watcher must not start a session at all
        sh += ["echo '{\"type\":\"result\",\"is_error\":true}'", "exit 1"]
    return "\n".join(sh) + "\n"


# Doubles the item's line inside the PC's queue (a copy put just above 736), as a hand edit might
DUP = """import sys
p = sys.argv[1]
L = open(p, encoding="utf-8").read().split("\\n")
sec, item = "", None
for i, l in enumerate(L):
    if l.startswith("## "):
        sec = l
    elif sec.startswith("## Queue for the PC") and l.startswith("735. [bea]") and item is None:
        item = l
    elif sec.startswith("## Queue for the PC") and l.startswith("736. ") and item:
        L.insert(i, item)
        break
open(p, "w", encoding="utf-8", newline="\\n").write("\\n".join(L))
"""


def doubled(text):
    """NOW.md with the PC queue's 735 line doubled, as DUP does it."""
    d = tempfile.mkdtemp()
    try:
        f = os.path.join(d, "NOW.md")
        open(f, "w", encoding="utf-8", newline="\n").write(text)
        open(os.path.join(d, "dup.py"), "w", encoding="utf-8").write(DUP)
        subprocess.run([sys.executable, os.path.join(d, "dup.py"), f], check=True)
        return open(f, encoding="utf-8").read()
    finally:
        shutil.rmtree(d, ignore_errors=True)


def tried_ok(final, line):
    """The copy under "For walaby to try" is still exactly the item's line as seeded."""
    return [l for l in section(final, "## For walaby to try") if l.strip()] == [line]


def section(text, head):
    out, on = [], False
    for l in text.split("\n"):
        if l.startswith("## "):
            on = l.startswith(head)
            continue
        if on:
            out.append(l)
    return out


def make_root(case, tmp, now):
    d = os.path.join(tmp, "c" + case)
    os.makedirs(d)
    origin, root = os.path.join(d, "origin.git"), os.path.join(d, "root")
    git(d, "init", "-q", "--bare", "-b", "main", origin)
    git(d, "clone", "-q", origin, root)
    for k, v in (("user.email", "watch@test"), ("user.name", "watch"), ("core.autocrlf", "false")):
        git(root, "config", k, v)
    os.makedirs(os.path.join(root, "tools"))
    for f in ("pool.py", "watch_role.py", "manage.py", "roles.json", "queue_lint.py", "privacy.py", "watch.sh"):
        shutil.copy(os.path.join(HERE, f), os.path.join(root, "tools", f))
    open(os.path.join(root, "NOW.md"), "w", encoding="utf-8", newline="\n").write(now)
    open(os.path.join(root, ".gitignore"), "w", newline="\n").write(".test/\n")
    git(root, "add", "-A"), git(root, "commit", "-qm", "seed"), git(root, "push", "-q", "origin", "HEAD:main")
    return d, root


def write_now(root, text, msg):
    open(os.path.join(root, "NOW.md"), "w", encoding="utf-8", newline="\n").write(text)
    git(root, "commit", "-qam", msg)


def own_work(root, msg):
    open(os.path.join(root, "work.txt"), "a", newline="\n").write("w\n")
    git(root, "add", "work.txt")
    git(root, "commit", "-qm", msg)


def watcher(case, root, d, bash, env0, slot="1", machine=MACHINE):
    """The stand-in claude for the case, and a function that runs watch.sh --once and returns what it said."""
    fake = os.path.join(d, "claude")
    open(fake, "w", newline="\n").write(fake_claude(case))
    os.chmod(fake, 0o755)
    ran = os.path.join(d, "ran.txt")
    open(os.path.join(d, "dup.py"), "w", encoding="utf-8").write(DUP)
    env = dict(env0, OC_MACHINE=machine, OC_SLOT=slot, OC_CLAUDE=fwd(fake), OC_FAKE_RAN=fwd(ran), OC_FAKE_DUP=fwd(os.path.join(d, "dup.py")),
               OC_WATCH_RETRY_WAIT="0",
               OC_POOL_WAIT="0", OC_FETCH_RETRY_WAIT="0", OC_WATCH_MINUTES="3")
    env.pop("OC_POOL_BREAK", None)

    def watch():
        try:
            r = run([bash, fwd(os.path.join(root, "tools", "watch.sh")), "--once"], root, env, timeout=240)
            return r.stdout + r.stderr
        except subprocess.TimeoutExpired:
            return "(timed out)"
    return watch, ran


def look_at(text):
    return subprocess.run([sys.executable, os.path.join(HERE, "pool.py"), "look", "--machine", MACHINE, "--slot", "1", "-"],
                          input=text, capture_output=True, text=True, encoding="utf-8").stdout.strip()


def runs(ran):
    return len(open(ran).read().splitlines()) if os.path.exists(ran) else 0


def vera_case(case, bash, env0, tmp):
    """7c and 7d (item 735's mend): a [vera] check numbered like the claimed builder, met by stale_claim."""
    d, root = make_root(case, tmp, NOWBUS)
    write_now(root, NOWBUS.replace("## In hand\n", "## In hand\n" + BUSCLAIM), "NOW: PC takes item 735")
    t = open(os.path.join(root, "NOW.md"), encoding="utf-8").read()
    if case == "7c":    # the check put above the claimed builder before the recovery
        write_now(root, t.replace(BUS + "\n" + CARRIED + "\n", TRAM + "\n" + BUS + "\n" + CARRIED + "\n"), "NOW: a check of 735's tram queued")
    else:               # the claimed builder (and its carried line) taken out by hand, the check of its number left
        write_now(root, t.replace(BUS + "\n" + CARRIED + "\n", TRAM + "\n"), "NOW: 735's builder line out by hand; its check queued")
    own_work(root, "Windows 602 (2026-12-20 18:50): the bus (item 735, repair 2 of 5)")
    git(root, "push", "-q", "origin", "HEAD:main")
    sha = git(root, "rev-parse", "--short=9", "HEAD").stdout.strip()
    watch, ran = watcher(case, root, d, bash, env0)
    said = watch()
    git(root, "fetch", "-q", "origin")
    final = git(root, "show", "origin/main:NOW.md").stdout
    q = section(final, "## Queue for the PC")
    hand = section(final, "## In hand")
    back = [l for l in section(final, "## Back to Claudia") if "claimed builder could not be identified" in l]
    trams = [l for l in q if l.startswith("735. [vera]")]
    checks = [("the [vera] line is untouched", trams == [TRAM]),
              ("the identical copy under For walaby to try is untouched", tried_ok(final, BUS))]
    if case == "7c":
        bus = [l for l in q if l.startswith("735. [bea]")]
        merged = "735. [bea] (red) **Merged, awaiting verification: %s; primary reader Codex, acceptance Gemini.** **Verify the bus**" % sha
        checks += [("the claimed builder is marked merged at the own commit %s" % sha, bus == [merged]),
                   ("... with the line carried under it", bool(bus) and q[q.index(bus[0]) + 1] == CARRIED),
                   ("... the [vera] line still above it", bool(bus) and TRAM in q and q.index(TRAM) == q.index(bus[0]) - 1),
                   ("the claim is out of In hand", not any(l.startswith("- PC · item 735:") for l in hand)),
                   ("the look takes the check, never the built bus job again", look_at(final) == "work|" + TRAM)]
    else:
        head1 = git(root, "rev-parse", "origin/main").stdout.strip()
        said += watch()
        git(root, "fetch", "-q", "origin")
        head2 = git(root, "rev-parse", "origin/main").stdout.strip()
        final2 = git(root, "show", "origin/main:NOW.md").stdout
        back2 = [l for l in section(final2, "## Back to Claudia") if "claimed builder could not be identified" in l]
        checks += [("no [bea] 735 line was made or marked", not any(l.startswith("735. [bea]") for l in q)),
                   ("the claim is left in hand for review", any(l.startswith("- PC · item 735:") for l in hand)),
                   ("one note under Back to Claudia says the claimed builder could not be identified", len(back) == 1),
                   ("a second look posts no second note and commits nothing", len(back2) == 1 and head1 == head2)]
    checks.append(("no session was started", runs(ran) == 0))
    subprocess.run(["git", "worktree", "prune"], cwd=root, capture_output=True)
    return checks, said


def dup_case(case, bash, env0, tmp):
    """1b and 7e (item 735's second mend): two lines in the PC's queue could be the claimed one. Nothing is marked;
    the claim stays in hand; one note for review; the next look commits nothing."""
    d, root = make_root(case, tmp, NOW)
    if case == "7e":
        claimed = NOW.replace("## In hand\n", "## In hand\n- PC · item 735: The watcher's test item · the files its item names · since 2026-12-20 18:40\n")
        write_now(root, claimed, "NOW: PC takes item 735")
        write_now(root, doubled(claimed), "NOW: a second copy of 735 by hand")
        own_work(root, "Windows 602 (2026-12-20 18:50): the test's own work (item 735, repair 2 of 5)")
        git(root, "push", "-q", "origin", "HEAD:main")
    watch, ran = watcher(case, root, d, bash, env0)
    said = watch()
    git(root, "fetch", "-q", "origin")
    head1 = git(root, "rev-parse", "origin/main").stdout.strip()
    final = git(root, "show", "origin/main:NOW.md").stdout
    said += watch()
    git(root, "fetch", "-q", "origin")
    head2 = git(root, "rev-parse", "origin/main").stdout.strip()
    final2 = git(root, "show", "origin/main:NOW.md").stdout
    q = section(final, "## Queue for the PC")
    notes = [l for l in section(final, "## Back to Claudia") if "item 735's merge could not be marked" in l]
    notes2 = [l for l in section(final2, "## Back to Claudia") if "item 735's merge could not be marked" in l]
    checks = [("both lines in the PC's queue stay as they were, neither marked", [l for l in q if l.startswith("735. ")] == [ITEM, ITEM]),
              ("the identical copy under For walaby to try is untouched", tried_ok(final, ITEM)),
              ("the claim is left in hand for review", any(l.startswith("- PC · item 735:") for l in section(final, "## In hand"))),
              ("one note under Back to Claudia says the merge could not be marked", len(notes) == 1),
              ("a second look posts no second note and commits nothing", len(notes2) == 1 and head1 == head2),
              ("the session ran %s" % ("once" if case == "1b" else "never"), runs(ran) == (1 if case == "1b" else 0))]
    subprocess.run(["git", "worktree", "prune"], cwd=root, capture_output=True)
    return checks, said


# Item 773: origin's post-receive hook. On the watcher's claim of item 735 it lands a HOLD (8a: a commit of its own on
# top of the claim, made with git's plumbing inside the bare repository) or arms one refused fetch (8b: a flag file
# that tools/watch_finish_test's upload-pack stand-in reads). Once only.
HOLD_LINE = "- PC (all slots) · HOLD until: the test lifts it · landed between the claim and the start · since 2026-12-21 07:00"
HOOK = """#!/bin/sh
while read old new ref; do
  [ "$ref" = refs/heads/main ] || continue
  [ -f "%(done)s" ] && continue
  [ "$(git log -1 --format=%%s "$new")" = "%(subj)s" ] || continue
  : > "%(done)s"
  if [ "%(mode)s" = fail ]; then : > "%(fail)s"; continue; fi
  [ "%(mode)s" = hold ] || continue
  idx="%(idx)s"; rm -f "$idx"
  GIT_INDEX_FILE="$idx" git read-tree "$new"
  blob=$(git show "$new:NOW.md" | awk -v h="%(line)s" '{print} $0=="## In hand"{print h}' | git hash-object -w --stdin)
  GIT_INDEX_FILE="$idx" git update-index --cacheinfo 100644,"$blob",NOW.md
  tree=$(GIT_INDEX_FILE="$idx" git write-tree)
  c=$(git commit-tree "$tree" -p "$new" -m "NOW: every PC slot on HOLD (the test, between the claim and the start)")
  git update-ref refs/heads/main "$c" "$new"
  rm -f "$idx"
done
"""
UPLOAD = """#!/bin/sh
if [ -f "%(fail)s" ]; then rm -f "%(fail)s"; echo "fatal: the test's origin refuses this one fetch" >&2; exit 128; fi
exec git upload-pack "$@"
"""


def hold_case(case, bash, env0, tmp):
    """8a and 8b (item 773): between the claim and the start, a HOLD lands on origin (8a) or the refresh fails (8b)."""
    d, root = make_root(case, tmp, NOW)
    origin = os.path.join(d, "origin.git")
    for k, v in (("user.email", "origin@test"), ("user.name", "origin")):
        git(origin, "config", k, v)
    keys = {"done": fwd(os.path.join(d, "hook_done")), "fail": fwd(os.path.join(d, "fail_next_fetch")),
            "idx": fwd(os.path.join(d, "hook_index")), "line": HOLD_LINE, "subj": "NOW: PC takes item 735",
            "mode": "hold" if case == "8a" else "fail"}
    hook = os.path.join(origin, "hooks", "post-receive")
    open(hook, "w", encoding="utf-8", newline="\n").write(HOOK % keys)
    os.chmod(hook, 0o755)
    up = os.path.join(d, "upload-pack.sh")
    open(up, "w", encoding="utf-8", newline="\n").write(UPLOAD % keys)
    os.chmod(up, 0o755)
    git(root, "config", "remote.origin.uploadpack", fwd(up))
    head0 = git(root, "rev-parse", "origin/main").stdout.strip()
    watch, ran = watcher(case, root, d, bash, env0)
    said = watch()
    git(root, "fetch", "-q", "origin")
    log = git(root, "log", "--format=%s", "%s..origin/main" % head0).stdout.splitlines()
    final = git(root, "show", "origin/main:NOW.md").stdout
    q = section(final, "## Queue for the PC")
    hand = section(final, "## In hand")
    holds = [l for l in said.splitlines() if "WATCH: hold:" in l]
    checks = [("the watcher claimed item 735 (its claim commit is on origin)", "NOW: PC takes item 735" in log),
              ("no session was started", runs(ran) == 0),
              ("the claim was given back in a commit of its own", any(l.startswith("NOW: PC gives back item 735 before starting") for l in log)),
              ("the claim is out of In hand", not any(l.startswith("- PC · item 735:") for l in hand)),
              ("the item's line is untouched in the PC's queue", [l for l in q if l.startswith("735. ")] == [ITEM]),
              ("the identical copy under For walaby to try is untouched", tried_ok(final, ITEM)),
              ("one line says why: %s" % ("a HOLD now covers PC" if case == "8a" else "the refresh failed"),
               len(holds) == 1 and ("a HOLD now covers PC" if case == "8a" else "the refresh of origin/main failed") in holds[0])]
    if case == "8a":
        checks.insert(1, ("the HOLD landed on origin after the claim", HOLD_LINE in hand and log.index("NOW: PC takes item 735") > 0))
        head1 = git(root, "rev-parse", "origin/main").stdout.strip()
        said += watch()
        git(root, "fetch", "-q", "origin")
        checks.append(("a second look, under the HOLD, starts nothing and commits nothing",
                       runs(ran) == 0 and git(root, "rev-parse", "origin/main").stdout.strip() == head1))
    subprocess.run(["git", "worktree", "prune"], cwd=root, capture_output=True)
    return checks, said


# Item 773's mend (Codex 07:46, 07:50): which machine, slot and kind of claim each case takes, and what goes wrong after it
SLOTCASES = {"8c": ("pc", 3, "queue", "fail"), "8d": ("pc", 3, "pool", "fail"), "8e": ("pc", 3, "queue", "conflict"),
             "8f": ("mac", 3, "pool", "fail"), "8g": ("mac", 2, "queue", "fail"), "8h": ("pc", 6, "queue", "fail")}


def slot_case(case, bash, env0, tmp):
    """8c to 8h (item 773's mend): a slot of 2 or more; between its claim and its start its checkout cannot be brought to
    origin/main (the first fetch after the claim refused; 8e: a change to NOW.md left in it). Nothing starts, the claim is
    given back on origin, the item or pool line is intact (a pool line back on top, unmarked), and the work left in the
    slot's checkout is untouched."""
    machine, slot, kind, fault = SLOTCASES[case]
    label = ("PC" if machine == "pc" else "Mac") + " %d" % slot
    qhead = "## Queue for the PC" if machine == "pc" else "## Queue for the Mac"
    if kind == "pool":
        line = "P1. [bea] %s **A pool job for %s**" % ("(pc)" if machine == "pc" else "(any)", label)
        now = NOW.replace("## Pool\n\nAny idle slot takes the top line.\n", "## Pool\n\nAny idle slot takes the top line.\n\n%s\n" % line)
        subj = "NOW: %s takes pool P1 (the watcher)" % label
    else:
        line = "735. [bea] (red) %s **The watcher's test item, for %s**" % ("(alongside)" if slot == 2 else "(slot %d)" % slot, label)
        now = NOW.replace(ITEM, line) if machine == "pc" else NOW.replace(
            "## Queue for the Mac (Claudia), in order\n\n", "## Queue for the Mac (Claudia), in order\n\n%s\n" % line)
        subj = "NOW: %s takes item 735" % label
    d, root = make_root(case, tmp, now)
    origin = os.path.join(d, "origin.git")
    keys = {"done": fwd(os.path.join(d, "hook_done")), "fail": fwd(os.path.join(d, "fail_next_fetch")),
            "idx": fwd(os.path.join(d, "hook_index")), "line": HOLD_LINE, "subj": subj, "mode": fault}
    hook = os.path.join(origin, "hooks", "post-receive")
    open(hook, "w", encoding="utf-8", newline="\n").write(HOOK % keys)
    os.chmod(hook, 0o755)
    up = os.path.join(d, "upload-pack.sh")
    open(up, "w", encoding="utf-8", newline="\n").write(UPLOAD % keys)
    os.chmod(up, 0o755)
    git(root, "config", "remote.origin.uploadpack", fwd(up))
    # the slot's checkout, made before the watcher runs, with work left in it
    wt = os.path.join(root, ".test", "wt_%s%d" % (machine, slot))
    git(root, "worktree", "add", "-q", "--detach", wt, "origin/main")
    open(os.path.join(wt, "left.txt"), "w", newline="\n").write("work left in the slot's checkout\n")
    changed = "NOW.md" if fault == "conflict" else ".gitignore"     # 8e: a change the claim commit's checkout would overwrite
    with open(os.path.join(wt, changed), "a", newline="\n") as f:
        f.write("a local change\n")
    before = open(os.path.join(wt, changed), encoding="utf-8").read()
    head0 = git(root, "rev-parse", "origin/main").stdout.strip()
    watch, ran = watcher(case, root, d, bash, env0, str(slot), machine)
    said = watch()
    git(root, "fetch", "-q", "origin")
    log = git(root, "log", "--format=%s", "%s..origin/main" % head0).stdout.splitlines()
    final = git(root, "show", "origin/main:NOW.md").stdout
    hand = section(final, "## In hand")
    told = [l for l in said.splitlines() if "cannot go to origin/main after the claim" in l]
    checks = [("the watcher claimed it as %s (%s)" % (label, subj), subj in log),
              ("no session was started", runs(ran) == 0),
              ("the claim is out of In hand on origin", not any(l.startswith("- %s ·" % label) for l in hand)),
              ("the claim was given back in a commit of its own",
               any(l.startswith("NOW: %s gives back" % label) and "before starting" in l for l in log)),
              ("one line says nothing started and the claim was given back",
               len(told) == 1 and "nothing started" in told[0] and "the claim given back" in told[0]),
              ("the work left in the slot's checkout is untouched (left.txt, the change to %s)" % changed,
               os.path.exists(os.path.join(wt, "left.txt")) and open(os.path.join(wt, changed), encoding="utf-8").read() == before)]
    if fault == "fail":   # the made fault was used: armed at the claim, spent by the first fetch after it
        checks.insert(1, ("the first fetch after the claim was refused", os.path.exists(os.path.join(d, "hook_done"))
                          and not os.path.exists(os.path.join(d, "fail_next_fetch"))))
    if kind == "pool":
        checks.append(("the pool line is back on top of the pool, unmarked",
                       [l for l in section(final, "## Pool") if l.startswith("P")] == [line]))
    else:
        checks.append(("the item's line is intact in its queue", [l for l in section(final, qhead) if l.startswith("735. ")] == [line]))
    subprocess.run(["git", "worktree", "prune"], cwd=root, capture_output=True)
    return checks, said


def one_case(case, bash, env0, tmp):
    if case in SLOTCASES:
        return slot_case(case, bash, env0, tmp)
    if case in ("8a", "8b"):
        return hold_case(case, bash, env0, tmp)
    if case in ("7c", "7d"):
        return vera_case(case, bash, env0, tmp)
    if case in ("1b", "7e"):
        return dup_case(case, bash, env0, tmp)
    d, root = make_root(case, tmp, NOW)
    if case in ("7a", "7b"):   # a claim the watcher made earlier ("NOW: PC takes item 735"), and no session of this watcher on it
        t = NOW.replace("## In hand\n", "## In hand\n- PC · item 735: The watcher's test item · the files its item names · since 2026-12-20 18:40\n")
        open(os.path.join(root, "NOW.md"), "w", encoding="utf-8", newline="\n").write(t)
        git(root, "commit", "-qam", "NOW: PC takes item 735")
        open(os.path.join(root, "work.txt"), "w", newline="\n").write("w\n")
        git(root, "add", "work.txt")
        git(root, "commit", "-qm", "Windows 602 (2026-12-20 18:50): the test's own work (item 735, repair 2 of 5)" if case == "7a"
            else "Iteration 999 (2026-12-20 18:50): another machine (item 7350, #7350)")
        git(root, "push", "-q", "origin", "HEAD:main")
    watch, ran = watcher(case, root, d, bash, env0)
    said = watch()
    git(root, "fetch", "-q", "origin")
    final = git(root, "show", "origin/main:NOW.md").stdout
    q = section(final, "## Queue for the PC")
    line = next((l for l in q if l.startswith("735. [bea] (red) ")), None)
    merged = case in ("1", "6", "7a")
    sha = ""
    if merged:
        h = git(root, "log", "--format=%H", "--grep=item 735,\\|#735)", "origin/main").stdout.split()
        sha = h[0][:9] if h else "(none)"
    reports = ""
    rp = os.path.join(root, ".test", "reports.log")
    if os.path.exists(rp):
        reports = open(rp, encoding="utf-8").read()
    back = "\n".join(section(final, "## Back to Claudia"))
    look = look_at(final)
    ran_n = runs(ran)
    checks = [("the numbered item stays in NOW", line is not None),
              ("the identical copy under For walaby to try is untouched", tried_ok(final, ITEM)),
              ("... with the line carried under it", line is not None and q[q.index(line) + 1] == CARRIED),
              ("the claim is out of In hand", not any(l.startswith("- PC · item 735:") for l in section(final, "## In hand")))]
    if merged:
        checks += [("it is marked merged at the own commit %s, in place after its tags" % sha, line == MERGED % sha),
                   ("a note names the commit", sha in reports or sha in back),
                   ("the look then takes 736, not the merged 735", look == "work|" + NEXT)]
    else:
        checks += [("it is left open, its line as it was", line == ITEM),
                   ("a note under Back to Claudia says no commit of its own", "NO COMMIT OF ITS OWN" in back),
                   ("the look still finds 735 open", look == "work|" + ITEM)]
    if case in ("7a", "7b"):
        checks.append(("no session was started (the claim was settled first)", ran_n == 0))
    else:
        checks.append(("the session ran once", ran_n == 1))
    if not merged and case not in ("7a", "7b"):   # no spin-retry: the state keeps it from a second start
        said += watch()
        ran2 = runs(ran)
        checks.append(("a second look does not start it again (its state is kept)", ran2 == 1))
    subprocess.run(["git", "worktree", "prune"], cwd=root, capture_output=True)
    return checks, said


def main(argv):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    only = None
    if "--case" in argv:
        only = argv[argv.index("--case") + 1].split(",")
    bash = find_bash()
    if not bash:
        print("WATCH_FINISH: FAIL no bash found (Git's bash on Windows; OC_BASH names one)")
        return 1
    brk = os.environ.get("OC_WATCH_BREAK", "")
    bad, total = [], 0
    with tempfile.TemporaryDirectory() as tmp:
        env, made = shims(bash, tmp)
        if run([bash, "-c", "command -v perl"], tmp, env).returncode != 0:
            print("WATCH_FINISH: FAIL bash has no perl (tools/watch.sh times a session with it)")
            return 1
        print("watch_finish: Git's bash%s; shims: %s; OC_WATCH_BREAK=%s" % ("" if os.name == "nt" else " (or this system's)",
                                                                           ", ".join(made) or "none", brk or "(unset)"))
        for case in CASES:
            if only and case not in only:
                continue
            checks, said = one_case(case, bash, env, tmp)
            fails = [n for n, ok in checks if not ok]
            total += 1
            print("case %-3s %s" % (case, "PASS" if not fails else "FAIL"))
            for n, ok in checks:
                print("    %s %s" % ("ok  " if ok else "FAIL", n))
            if fails:
                bad.append(case)
                for l in said.replace(fwd(tmp), "$TMP").replace(tmp, "$TMP").splitlines():
                    if "WATCH:" in l:
                        print("      | " + l[:220])
    print("WATCH_FINISH: " + ("PASS (%d cases)" % total if not bad else "FAIL (%d of %d cases: %s)" % (len(bad), total, ", ".join(bad))))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
