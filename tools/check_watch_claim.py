#!/usr/bin/env python3
"""Item 194: the watcher claims and releases a queue item itself, so a builder never opens NOW.md.

    python3 tools/check_watch_claim.py                    # the watcher in this folder
    python3 tools/check_watch_claim.py --watch FILE       # another tools/watch.sh (the old one, to see it fail)

Two checks, each in a temporary folder whose origin is a bare repository there (nothing is pushed
anywhere real, and no claude is called: a stand-in script takes its place):
  1. `tools/watch.sh --dry-run --fixture=F` as slot 2 says it would commit "NOW: Mac 2 takes item 7",
     and the prompt it would send tells the session not to open NOW.md and never to claim or take out
     anything there.
  2. `tools/watch.sh --once` as slot 2 against that origin: the watcher's own commit claims the item
     before the session starts; the stand-in session sees the claim already pushed, commits work of
     its own and pushes it, and says a note on its last line; then one watcher commit takes the item
     and the claim out of NOW.md together. A second item whose stand-in fails loses its claim (for
     the retry) and keeps its queue line.
  2c. One builder, one list (2026-12-10; tools/roles.json, "reports_local"): the finished session's
     report, its note on the end, is kept in .test/reports.log of the main folder and is NOT a commit
     ("NOW: a session's report"); the failed session's report still goes into NOW.md, by a commit, and
     is not in the local file. A session whose last line asks ([ask]) is committed too (2d; `--break=ask`).
     `--break=local` (every report committed, as before) and `--break=except`
     (a failure kept local too) undo each half in a copy, to show the check fails.
  3. Item 339: slot 2's checkout holds a tracked .import file its Godot rewrote, which origin then changes:
     the watcher puts it back and the slot goes to origin/main; any other tracked file in the way leaves
     the checkout alone, claims nothing, and the watcher carries on (it used to STOP and exit).
     `--break=import` undoes that in a copy, and `--watch` on the old watcher.sh, to show the check fails.
Ends with WATCHCLAIM: PASS or WATCHCLAIM: FAIL.
"""
import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
POOL = os.path.join(HERE, "pool.py")   # the pool.py copied into each test folder (a spoilt copy under --break=unmarked/sha)
NOW = ("# Who\n\n## In hand\n- Mac · item 5, something else · core/ · since 2026-12-07 10:00\n\n"
       "## Queue for the Mac (Claudia), in order\n\n"
       "6. [bea] **The first slot's job** (walaby: \"one\")\n"
       "7. [bea] (alongside) **A job for the second slot** (walaby: \"two\")\n"
       "8. [bea] (alongside) **A job that fails**\n\n"
       "## Queue for the PC (Claude), in order\n\n## Pool\n\nAny idle slot takes the top line.\n\n"
       "## Back to Claudia\n\n## Back to Claude\n")
# the stand-in claude: writes its prompt down, checks the claim is already on origin, then does
# "work" (a file, a commit, a push) and ends with a note on the last line; FAILJOB makes it fail
FAKE = r"""#!/bin/sh
P="$2"
printf '%s\n' "$P" > "$OC_TEST_OUT/prompt.$$"
[ -n "$OC_TEST_NOTHING" ] && { printf '%s\n' '{"type":"result","is_error":false,"result":"the PC mended it already\nNOTHING TO DO: item 7","num_turns":2,"total_cost_usd":0.01,"usage":{}}'; exit 0; }
[ -n "$OC_TEST_ASK" ] && { printf '%s\n' '{"type":"result","is_error":false,"result":"could not choose\n[ask] Claudia: which way","num_turns":2,"total_cost_usd":0.01,"usage":{}}'; exit 0; }
case "$P" in *"A job that fails"*) echo '{"type":"result","is_error":true,"result":"broke"}'; exit 1 ;; esac
git fetch -q origin && git show origin/main:NOW.md | grep -q '^- Mac 2 · item 7:' && echo yes > "$OC_TEST_OUT/claimed_before"
git checkout -q --detach origin/main
echo work > work.txt && git add work.txt && git commit -qm "Iteration 1 (test): the work (item 7)" && git push -q origin HEAD:main
printf '%s\n' '{"type":"result","is_error":false,"result":"did the job\nnote for Claudia: all good","num_turns":3,"total_cost_usd":0.01,"usage":{}}'
"""


def work_sha(root, subject):
    """The full SHA of the one commit on origin/main with this subject ('' when none or more than one)."""
    got = [l.split(" ", 1)[0] for l in git(root, "log", "--format=%H %s", "origin/main").stdout.splitlines()
           if l.split(" ", 1)[1:] == [subject]]
    return got[0] if len(got) == 1 else ""


def marked(final, line, sha):
    """Item 832: the queue holds exactly `line` marked merged with the work's own SHA, in place after its tags, and
    nothing of it unmarked. A merged commit in the log alone is not enough (an unchanged queue passed, run 2 of 832)."""
    if not sha or "**" not in line:
        return False
    want = line.replace("**", "**Merged, awaiting verification: %s; primary reader Codex, acceptance Gemini.** **" % sha[:9], 1)
    q = final.split("## Back to Claudia")[0].splitlines()
    return q.count(want) == 1 and line not in q


def reports(root):
    """What the watcher kept for Claudia in the main folder's .test/reports.log (reports_local)."""
    p = os.path.join(root, ".test", "reports.log")
    return open(p, encoding="utf-8").read() if os.path.exists(p) else ""


def git(d, *a):
    return subprocess.run(["git"] + list(a), cwd=d, capture_output=True, text=True)


def repo(tmp, watch):
    origin, root = os.path.join(tmp, "origin.git"), os.path.join(tmp, "root")
    git(tmp, "init", "-q", "--bare", "-b", "main", origin)
    git(tmp, "clone", "-q", origin, root)
    git(root, "config", "user.email", "watch@test"), git(root, "config", "user.name", "watch")
    os.makedirs(os.path.join(root, "tools"))
    for f in ("pool.py", "watch_role.py", "manage.py", "roles.json", "queue_lint.py", "privacy.py"):
        src = POOL if f == "pool.py" else os.path.join(HERE, f)
        if os.path.exists(src):
            shutil.copy(src, os.path.join(root, "tools", f))
    shutil.copy(watch, os.path.join(root, "tools", "watch.sh"))
    open(os.path.join(root, "NOW.md"), "w", encoding="utf-8").write(NOW)
    rj = os.path.join(root, "tools", "roles.json")   # reports kept local, whatever roles.json says today
    cfg = json.load(open(rj, encoding="utf-8"))
    cfg["reports_local"] = True
    json.dump(cfg, open(rj, "w", encoding="utf-8"))
    open(os.path.join(root, ".gitignore"), "w").write(".test/\n")
    git(root, "add", "-A"), git(root, "commit", "-qm", "seed"), git(root, "push", "-q", "origin", "HEAD:main")
    return root


def run(root, args, env, timeout=150):
    try:
        r = subprocess.run(["bash", os.path.join(root, "tools", "watch.sh")] + args, cwd=root, env=env,
                           capture_output=True, text=True, timeout=timeout)
        return r.stdout + r.stderr
    except subprocess.TimeoutExpired:
        return "(timed out)"


def seed_claim(tmp, name, watch, item, work=None):
    """A private origin whose NOW.md already holds a watcher-made claim of item `item` for Mac 2 (as a
    restarted watcher finds it), and, with `work`, a commit naming the item pushed after the claim from
    another clone (so the watcher's fetch has something to bring)."""
    os.makedirs(os.path.join(tmp, name))
    root = repo(os.path.join(tmp, name), watch)
    p = os.path.join(root, "NOW.md")
    t = open(p, encoding="utf-8").read().replace(
        "## In hand\n", "## In hand\n- Mac 2 · item %d: a job · the files its item names · since 2026-12-08 20:00\n" % item)
    open(p, "w", encoding="utf-8").write(t)
    git(root, "commit", "-qam", "NOW: Mac 2 takes item %d" % item), git(root, "push", "-q", "origin", "HEAD:main")
    if work:
        other = os.path.join(tmp, name, "other")
        git(tmp, "clone", "-q", os.path.join(tmp, name, "origin.git"), other)
        git(other, "config", "user.email", "o@test"), git(other, "config", "user.name", "o")
        open(os.path.join(other, "work.txt"), "w").write("w\n")
        git(other, "add", "work.txt"), git(other, "commit", "-qm", work), git(other, "push", "-q", "origin", "HEAD:main")
    return root


def stale_cases(tmp, watch, env, out, check):
    """Item 333: the watcher never idles under a claim that is really finished."""
    import threading
    said = ""
    env = dict(env, OC_FETCH_RETRY_WAIT="1")
    q7 = '7. [bea] (alongside) **A job for the second slot** (walaby: "two")'

    # (a) the work is on origin but the claim was left (322's way); the first fetch meets a held ref lock
    root = seed_claim(tmp, "a", watch, 7, "Iteration 9 (test): the work (item 7)")
    lock = os.path.join(root, ".git", "refs", "remotes", "origin", "main.lock")
    open(lock, "w").close()
    threading.Timer(2.5, lambda: os.path.exists(lock) and os.remove(lock)).start()
    n0 = len(os.listdir(out))
    s = run(root, ["--once"], env)
    said += s
    git(root, "fetch", "-q", "origin")
    log = git(root, "log", "--format=%s", "origin/main").stdout
    final = git(root, "show", "origin/main:NOW.md").stdout
    sha = work_sha(root, "Iteration 9 (test): the work (item 7)")
    check("(d) a fetch that meets a held ref lock is tried again, not left for the next cycle",
          "fetch failed, will try again" not in s and "NOW: Mac 2 merged item 7 at" in log)
    # item 735: the watcher marks the item merged, awaiting verification, in place: the claim comes out, the item stays
    check("(a) a claim whose work is on origin is marked merged: the claim out, the item left on the queue marked",
          ("NOW: Mac 2 merged item 7 at %s, awaiting verification (the watcher: claim out and item marked)" % sha[:9]) in log
          and "- Mac 2 · item 7" not in final and "A job for the second slot" in final.split("## Back to Claudia")[0])
    check("(a) ... the queue's own item 7 line carries the merged status with the work's SHA (%s)" % sha[:9], marked(final, q7, sha))
    check("(a) ... with a line for Claudia in .test/reports.log, and no session started",
          "claim was still in hand and its own commit is on origin" in reports(root) and len(os.listdir(out)) == n0)

    # (b) the session finds nothing to do and says the fixed phrase on its last line; it commits nothing
    os.makedirs(os.path.join(tmp, "b"))
    root = repo(os.path.join(tmp, "b"), watch)
    s = run(root, ["--once"], dict(env, OC_TEST_NOTHING="1"))
    said += s
    prompt = "".join(open(os.path.join(out, f)).read() for f in os.listdir(out) if f.startswith("prompt."))
    git(root, "fetch", "-q", "origin")
    log = git(root, "log", "--format=%s", "origin/main").stdout
    final = git(root, "show", "origin/main:NOW.md").stdout
    check("(b) the prompt gives the fixed phrase 'NOTHING TO DO: item 7'", "'NOTHING TO DO: item 7'" in prompt)
    check("(b) a session that says 'NOTHING TO DO: item 7' has its claim taken out, the item left open for review",
          "- Mac 2 · item 7" not in final and q7 in final.split("## Back to Claudia")[0]
          and "NO COMMIT OF ITS OWN" in final and "the session said NOTHING TO DO" in final)

    # (c) a watcher-made claim with no session of this watcher on it (292's way, after a restart): released
    root = seed_claim(tmp, "c", watch, 8)
    os.makedirs(os.path.join(root, ".test"), exist_ok=True)
    open(os.path.join(root, ".test", "watch_mac2.mine"), "w").write("1 8\n")   # an earlier watcher's claim
    s = run(root, ["--once"], dict(env, OC_TEST_NOSTART="1"))
    said += s
    git(root, "fetch", "-q", "origin")
    log = git(root, "log", "--format=%s", "origin/main").stdout
    final = git(root, "show", "origin/main:NOW.md").stdout
    check("(c) a claim no session of this watcher is on is released, its line left on the queue",
          "item 8 failed; its claim out" in log and "- Mac 2 · item 8" not in final
          and "8. [bea] (alongside) **A job that fails**" in final)
    check("(c) ... with a line for Claudia in .test/reports.log", "item 8 was claimed in hand with no session of this watcher on it" in final)

    # (c2) the same on the first slot with mail waiting (2026-12-10: the builder's session died, two [ask] lines were
    # "waiting for the end of the job in hand", and that return came before the look at the claim, so the dead claim
    # on item 420 sat and the list with it): the claim is released first, mail or no mail.
    os.makedirs(os.path.join(tmp, "c2"))
    root = repo(os.path.join(tmp, "c2"), watch)
    p = os.path.join(root, "NOW.md")
    t = open(p, encoding="utf-8").read().replace(
        "## In hand\n", "## In hand\n- Mac · item 6: a job · the files its item names · since 2026-12-10 12:32\n").replace(
        "## Back to Claudia\n", "## Back to Claudia\n- 2026-12-10 13:00 · the PC · [ask] Claudia: which way\n")
    open(p, "w", encoding="utf-8").write(t)
    git(root, "commit", "-qam", "NOW: Mac takes item 6"), git(root, "push", "-q", "origin", "HEAD:main")
    os.makedirs(os.path.join(root, ".test"), exist_ok=True)
    open(os.path.join(root, ".test", "watch_mac.mine"), "w").write("1 6\n")   # an earlier watcher's claim
    s = run(root, ["--once"], dict(env, OC_SLOT="1", OC_TEST_NOSTART="1"))
    said += s
    git(root, "fetch", "-q", "origin")
    log = git(root, "log", "--format=%s", "origin/main").stdout
    final = git(root, "show", "origin/main:NOW.md").stdout
    check("(c2) a dead claim on the first slot is released though mail is waiting",
          "item 6 failed; its claim out" in log and "- Mac · item 6:" not in final
          and "6. [bea] **The first slot's job**" in final)

    # a claim written by hand (no 'NOW: Mac 2 takes item N' commit) is left alone
    os.makedirs(os.path.join(tmp, "h"))
    root = repo(os.path.join(tmp, "h"), watch)
    p = os.path.join(root, "NOW.md")
    t = open(p, encoding="utf-8").read()
    open(p, "w", encoding="utf-8").write(t.replace("## In hand\n", "## In hand\n- Mac 2 · item 8: by hand · since 2026-12-08 20:00\n"))
    git(root, "commit", "-qam", "NOW: Claudia takes 8 by hand"), git(root, "push", "-q", "origin", "HEAD:main")
    s = run(root, ["--once"], env)
    said += s
    git(root, "fetch", "-q", "origin")
    check("a claim written by hand is left in hand", "- Mac 2 · item 8: by hand" in git(root, "show", "origin/main:NOW.md").stdout)
    return said


def import_cases(tmp, watch, env, out, check):
    """Item 339: the slot's checkout holds a tracked file Godot rewrote locally, and origin then changes it.
    A .import file is put back and the slot goes on to origin/main; any other file stops only this cycle."""
    said = ""
    for name, f in (("imp", "sounds/s.wav.import"), ("stuck", "notes.txt")):
        os.makedirs(os.path.join(tmp, name))
        root = repo(os.path.join(tmp, name), watch)
        os.makedirs(os.path.join(root, os.path.dirname(f)), exist_ok=True)
        open(os.path.join(root, f), "w").write("[remap]\nimporter=\"wav\"\n")
        git(root, "add", f), git(root, "commit", "-qm", "the file"), git(root, "push", "-q", "origin", "HEAD:main")
        wt = os.path.join(root, ".test", "wt_mac2")
        git(root, "worktree", "add", "-q", "--detach", wt, "origin/main")
        open(os.path.join(wt, f), "a").write("uid=\"uid://here\"\n")   # this checkout's Godot wrote it
        other = os.path.join(tmp, name, "other")
        git(tmp, "clone", "-q", os.path.join(tmp, name, "origin.git"), other)
        git(other, "config", "user.email", "o@test"), git(other, "config", "user.name", "o")
        open(os.path.join(other, f), "a").write("uid=\"uid://there\"\n")   # the PC's Godot, committed
        git(other, "commit", "-qam", "Windows 1 (test): the file"), git(other, "push", "-q", "origin", "HEAD:main")
        s = run(root, ["--once"], env)
        said += s
        git(root, "fetch", "-q", "origin")
        log = git(root, "log", "--format=%s", "origin/main").stdout
        if name == "imp":
            check("(339) a locally rewritten .import that origin changes: the slot goes to origin/main and works the item",
                  "cannot go to origin/main" not in s and "NOW: Mac 2 takes item 7" in log
                  and "Iteration 1 (test): the work" in log and "WATCH: PASS" in s)
            check("(339) ... and the .import is the one origin has",
                  open(os.path.join(wt, f)).read() == git(root, "show", "origin/main:" + f).stdout)
        else:
            check("(339) any other file in the way: the watcher says so, claims nothing and carries on (no STOP)",
                  "nothing claimed, will try again next cycle" in s and "STOP" not in s and "WATCH: PASS" in s
                  and "NOW: Mac 2 takes item" not in log)
            check("(339) ... and the work left in the checkout is untouched",
                  "uid://here" in open(os.path.join(wt, f)).read())
    return said


def main(argv):
    global POOL
    watch = os.path.join(HERE, "watch.sh")
    if "--watch" in argv:
        watch = os.path.abspath(argv[argv.index("--watch") + 1])
    bad = []
    if "--break=stale" in argv:   # item 333 undone in a copy: no stale_claim, no fetch retry, no NOTHING TO DO
        text = open(watch, encoding="utf-8").read()
        for a, b in (("stale_claim && return 0; ", ""), ("&& return 0\n    printf '%s\\n' \"$err\"", "&& return 0; return 1\n    printf '%s\\n' \"$err\""),
                     ('NOTHING=1 ;; esac', 'NOTHING=0 ;; esac')):
            if a not in text:
                print("WATCHCLAIM: FAIL (--break=stale: the watcher no longer has %r)" % a[:40])
                return 1
            text = text.replace(a, b)
        watch = os.path.join(tempfile.mkdtemp(), "watch.sh")
        open(watch, "w", encoding="utf-8").write(text)

    if "--break=import" in argv:   # item 339 undone: tracked .import files not put back, a stuck checkout ends the watcher
        text = open(watch, encoding="utf-8").read()
        for a, b in (("git diff --quiet HEAD -- \"$f\" 2>/dev/null || git checkout", "true || git checkout"),
                     ("nothing claimed, will try again next cycle\"; return 0", "nothing claimed, will try again next cycle\"; return 1")):
            if a not in text:
                print("WATCHCLAIM: FAIL (--break=import: the watcher no longer has %r)" % a[:40])
                return 1
            text = text.replace(a, b)
        watch = os.path.join(tempfile.mkdtemp(), "watch.sh")
        open(watch, "w", encoding="utf-8").write(text)

    # item 832: a pool.py that leaves the queue unchanged, or marks it with a SHA not the work's, must fail the check
    for flag, a, b in (("--break=unmarked", "l[:k] + merged_status(sha) + l[k:]", "l"),
                       ("--break=sha", "l[:k] + merged_status(sha) + l[k:]", 'l[:k] + merged_status("0badc0ffee") + l[k:]')):
        if flag in argv:
            text = open(POOL, encoding="utf-8").read()
            if a not in text:
                print("WATCHCLAIM: FAIL (%s: pool.py no longer has %r)" % (flag, a))
                return 1
            POOL = os.path.join(tempfile.mkdtemp(), "pool.py")
            open(POOL, "w", encoding="utf-8").write(text.replace(a, b))

    for flag, a, b in (("--break=local", 'watch_role.py" report "$2"', 'watch_role.py" no-report "$2"'),   # every report is a commit again
                       ("--break=except", '*"[ask"*|*FAILED*|', '*"[ask"*|'),                              # a failure is kept local too
                       ("--break=ask", '*"(ask]"*|*"(ask!]"*|*"(ask "[123]"]"*|', '')):                    # a session's own ask is kept local too
        if flag in argv:
            text = open(watch, encoding="utf-8").read()
            if a not in text:
                print("WATCHCLAIM: FAIL (%s: the watcher no longer has %r)" % (flag, a))
                return 1
            watch = os.path.join(tempfile.mkdtemp(), "watch.sh")
            open(watch, "w", encoding="utf-8").write(text.replace(a, b))

    def check(name, ok):
        print("  %s %s" % ("ok  " if ok else "FAIL", name))
        if not ok:
            bad.append(name)

    if os.name == "nt" or not shutil.which("bash"):
        print("WATCHCLAIM: PASS (skipped: no bash here; tools/watch.ps1 is the PC's)")
        return 0
    with tempfile.TemporaryDirectory() as tmp:
        out = os.path.join(tmp, "out")
        os.makedirs(out)
        fake = os.path.join(tmp, "claude")
        open(fake, "w").write(FAKE)
        os.chmod(fake, os.stat(fake).st_mode | stat.S_IEXEC)
        env = dict(os.environ, OC_SLOT="2", OC_MACHINE="mac", OC_CLAUDE=fake, OC_WATCH_RETRY_WAIT="0",
                   OC_POOL_WAIT="0", OC_TEST_OUT=out)
        env.pop("OC_WATCH_BUDGET", None)

        # 1. the dry run, on a fixture
        os.makedirs(os.path.join(tmp, "dry"))
        root = repo(os.path.join(tmp, "dry"), watch)
        fx = os.path.join(tmp, "fixture.md")
        open(fx, "w", encoding="utf-8").write(NOW)
        said = run(root, ["--dry-run", "--fixture=" + fx], env)
        prompt = "".join(l.split("WATCH: DRY: prompt: ", 1)[1] for l in said.splitlines() if "WATCH: DRY: prompt: " in l)
        check("the dry run says the watcher would commit the claim itself ('NOW: Mac 2 takes item 7')",
              "would commit NOW: Mac 2 takes item 7" in said)
        check("the dry run shows the claim line it would add to In hand",
              "would claim - Mac 2 · item 7: A job for the second slot" in said)
        check("the dry run shows the prompt it would send", bool(prompt))
        check("the prompt gives the item's whole text", '7. [bea] (alongside) **A job for the second slot** (walaby: "two")' in prompt)
        check("the prompt tells the session not to open NOW.md", "Do not open, read or edit NOW.md" in prompt)
        lower = prompt.lower()
        check("the prompt has no instruction to claim or take a line out of NOW.md",
              prompt and not any(p in lower for p in ("claim the top item", "commit now alone", "take its line out",
                                                     "take your in hand line out", "your claim line in 'in hand'")))
        check("the dry run commits nothing", git(root, "log", "--format=%s", "origin/main").stdout.strip() == "seed")

        # 2. end to end on the private origin
        os.makedirs(os.path.join(tmp, "e2e"))
        root = repo(os.path.join(tmp, "e2e"), watch)
        said = run(root, ["--once"], env)
        git(root, "fetch", "-q", "origin")
        log = git(root, "log", "--reverse", "--format=%s", "origin/main").stdout.splitlines()
        final = git(root, "show", "origin/main:NOW.md").stdout
        check("the watcher's own commit claims the item: 'NOW: Mac 2 takes item 7'", "NOW: Mac 2 takes item 7" in log)
        check("the claim is on origin before the session starts", os.path.exists(os.path.join(out, "claimed_before")))
        fin = [s for s in log if s.startswith("NOW: Mac 2 merged item 7")]
        check("after the session's push, one watcher commit marks the item merged and takes the claim out (%s)" % (fin[:1] or "none"),
              len(fin) == 1 and "awaiting verification" in fin[0]
              and log.index(fin[0]) > log.index("Iteration 1 (test): the work (item 7)") if fin and "Iteration 1 (test): the work (item 7)" in log else False)
        sha = work_sha(root, "Iteration 1 (test): the work (item 7)")
        check("... naming the work's own SHA (%s)" % sha[:9], bool(fin) and fin[0].startswith("NOW: Mac 2 merged item 7 at %s," % sha[:9]) if sha else False)
        check("... the claim is out of NOW.md and the item stays on the queue, marked merged with that SHA",
              marked(final, '7. [bea] (alongside) **A job for the second slot** (walaby: "two")', sha) and "- Mac 2 · item 7" not in final)
        check("the other lines are untouched", "6. [bea] **The first slot's job**" in final and "- Mac · item 5, something else" in final
              and "8. [bea] (alongside) **A job that fails**" in final)
        # 2c. reports_local: the report is a line in the main folder's .test/reports.log, not a commit
        kept = reports(root)
        check("the session's report, its last line on the end, is kept in .test/reports.log",
              kept.count("\n") == 1 and "on the Mac 2 · done · " in kept and "its note: note for Claudia: all good" in kept)
        check("... and is not committed: no 'NOW: a session's report', nothing of it in NOW.md",
              "NOW: a session's report" not in log and "note for Claudia: all good" not in final)

        # 2b. the next item fails: its claim goes, for the retry; its line stays on the queue
        open(os.path.join(root, ".test", "watch_mac2.state"), "w").close()
        said2 = run(root, ["--once"], env)
        git(root, "fetch", "-q", "origin")
        log2 = git(root, "log", "--format=%s", "origin/main").stdout
        final2 = git(root, "show", "origin/main:NOW.md").stdout
        check("a failed session: the watcher claimed item 8 ...", "NOW: Mac 2 takes item 8" in log2)
        check("... and took the claim out for the retry, leaving its line on the queue",
              "item 8 failed; its claim out for the retry" in log2 and "- Mac 2 · item 8" not in final2
              and "8. [bea] (alongside) **A job that fails**" in final2)
        inbox2 = final2.split("## Back to Claudia", 1)[-1]
        check("the failed session's report still goes into NOW.md, by a commit, so that it is seen from git",
              "**FAILED** (try 1)" in inbox2 and "A job that fails" in inbox2 and log2.count("NOW: a session's report") == 1)
        check("... and not into .test/reports.log", "FAILED" not in reports(root) and reports(root) == kept)
        # 2d. a session whose last line asks ([ask], which its report carries as "(ask" so that it wakes nobody)
        os.makedirs(os.path.join(tmp, "ask"))
        roota = repo(os.path.join(tmp, "ask"), watch)
        said2 += run(roota, ["--once"], dict(env, OC_TEST_ASK="1"))
        git(roota, "fetch", "-q", "origin")
        inboxa = git(roota, "show", "origin/main:NOW.md").stdout.split("## Back to Claudia", 1)[-1]
        check("a session's report that asks goes into NOW.md, by a commit, so that the question is seen from git",
              "its note: (ask] Claudia: which way" in inboxa
              and git(roota, "log", "--format=%s", "origin/main").stdout.count("NOW: a session's report") == 1)
        check("... and not into .test/reports.log, and it wakes nobody (no [ask in it)", "which way" not in reports(roota) and "[ask" not in inboxa)
        subprocess.run(["git", "worktree", "prune"], cwd=root, capture_output=True)
        said3 = stale_cases(tmp, watch, env, out, check)
        said3 += import_cases(tmp, watch, env, out, check)
        if bad:
            print("  the watcher said:\n    " + "\n    ".join((said + said2 + said3).splitlines()[-40:]))
    print("WATCHCLAIM: " + ("FAIL (%d): %s" % (len(bad), "; ".join(bad)) if bad else "PASS"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
