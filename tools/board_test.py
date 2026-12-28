#!/usr/bin/env python3
"""Check of tools/board.py: tickets, the fence, and who may say what. No Godot, no network, under a minute.

    python3 tools/board_test.py [--board-break=selfverify|fence|stale]

It makes two throwaway bare repositories under .test/ (one stands for the game's, one for the board's), works
in clones of them and takes them away again. The real board is never opened. Ends BOARD: PASS or BOARD: FAIL (n).
--board-break=selfverify lets a builder verify their own work, and must FAIL.
--board-break=fence lets a codex or gemini ticket own core/, and must FAIL.
--board-break=stale approves a ticket that changed while it was being shown, and must FAIL.
"""
import contextlib
import io
import json
import os
import shutil
import stat
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(os.path.dirname(HERE), ".test", "board_test_%d" % os.getpid())
LONG = ["line %d" % n for n in range(1, 31)]
GAME, BOARD, OTHER = (os.path.join(WORK, n) for n in ("game", "board", "board2"))
failed = 0
total = 0


def check(ok, what, more=""):
    global failed, total
    total += 1
    failed += 0 if ok else 1
    print("CHECK %s: board, %s%s" % ("ok" if ok else "FAIL", what, "" if ok or not more else " [%s]" % more.strip()[:300]))


def git(where, *a):
    r = subprocess.run(["git", "-C", where, "-c", "user.name=t", "-c", "user.email=t@example.invalid"] + list(a),
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True)
    if r.returncode:
        raise RuntimeError("git %s: %s" % (" ".join(a), r.stdout))
    return r.stdout.strip()


def commit(files, what, branch="main", start="origin/main"):
    """One commit of `files` on `branch` of the game, pushed; its full name."""
    git(GAME, "checkout", "-q", "-B", branch, start)
    for path, text in files.items():
        full = os.path.join(GAME, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w") as f:
            f.write(text)
    git(GAME, "add", "-A")
    git(GAME, "commit", "-q", "-m", what)
    git(GAME, "push", "-q", "origin", branch)
    return git(GAME, "rev-parse", "HEAD")


def setup():
    os.makedirs(WORK)
    for n in ("game", "board"):
        bare = os.path.join(WORK, n + ".git")
        subprocess.check_call(["git", "init", "-q", "--bare", bare])
        subprocess.check_call(["git", "--git-dir", bare, "symbolic-ref", "HEAD", "refs/heads/main"])
        subprocess.check_call(["git", "clone", "-q", bare, os.path.join(WORK, n)], stderr=subprocess.DEVNULL)
    subprocess.check_call(["git", "clone", "-q", os.path.join(WORK, "board.git"), OTHER], stderr=subprocess.DEVNULL)
    git(GAME, "config", "user.name", "t")
    git(GAME, "config", "user.email", "t@example.invalid")
    git(GAME, "checkout", "-q", "-b", "main")
    with open(os.path.join(GAME, "project.godot"), "w") as f:
        f.write('config/version="0.1.7"\n')
    os.makedirs(os.path.join(GAME, "docs", "one"))
    with open(os.path.join(GAME, "docs", "one", "long.md"), "w") as f:
        f.write("\n".join(LONG))
    git(GAME, "add", "-A")
    git(GAME, "commit", "-q", "-m", "first")
    git(GAME, "push", "-q", "origin", "main")
    git(GAME, "fetch", "-q")


def tests(board):
    board.ROOT, board.BOARD = GAME, BOARD
    real_ask = board.ask
    if "--board-break=selfverify" in sys.argv:
        board.may_verify = lambda ticket, who: True
    if "--board-break=fence" in sys.argv:
        board.runner_fence = lambda ticket: None
    if "--board-break=stale" in sys.argv:
        board.still_same = lambda ticket, shown_digest: ticket is not None

    def run(*argv):
        """(did it go through, what it said)"""
        out = io.StringIO()
        sys.stdin = io.StringIO("three\n")         # (an answer waiting, and nobody at a terminal)
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            try:
                code = board.main(list(argv))
            except SystemExit as e:                # (a switch it does not know)
                code = e.code
        return code == 0, out.getvalue()

    def yes(*argv):
        ok, said = run(*argv)
        check(ok, "goes through: " + " ".join(argv[:2]), said)
        return said

    def no(why, words, *argv):
        ok, said = run(*argv)
        check(not ok and words in said, "refused: " + why, said or "it went through")

    def ticket(tid):
        with open(os.path.join(BOARD, "tickets", tid + ".json")) as f:
            return json.load(f)

    def add(tid, post, paths, *more):
        return ("add", tid, "--title", tid, "--spec", "do it", "--done", "it is done", "--post", post, "--runner", "script",
                "--tools", "git --version", "--branch", "feat/" + tid, "--check-cmd", "true", "--owned-paths", paths) + more

    def approve(tid):
        board.ask = lambda question: tid
        yes("approve", tid)
        board.ask = real_ask

    def rewrite(tid, **fields):
        t = dict(ticket(tid), **fields)
        with open(os.path.join(BOARD, "tickets", tid + ".json"), "w") as f:
            json.dump(t, f)
        git(BOARD, "commit", "-q", "-a", "-m", "by hand")
        git(BOARD, "push", "-q", "origin", "HEAD:main")

    # --- which paths meet
    for a, b, meet in [("core/a.gd", "core/a.gd", True), ("core/*.gd", "core/a.gd", True), ("core/*.gd", "core/x/a.gd", False),
                       ("core/**", "core/x/a.gd", True), ("core/", "core/x/a.gd", True), ("core", "core/x/a.gd", True), ("core/a*", "core/*b.gd", True),
                       ("core/a*.gd", "core/b*.gd", False), ("tools/a.py", "tools/a.pyc", False), ("Core/A.gd", "core/a.gd", True),
                       ("mods/**/x.json", "mods/base/maps/*.json", True), ("art/?.py", "art/ab.py", False)]:
        check(board.meet(a, b) == meet and board.meet(b, a) == meet, "%s and %s %s" % (a, b, "meet" if meet else "do not meet"))

    # --- a changed file is not a folder: it answers to a pattern in one direction only
    for f, p, own in [("core/a.gd", "core/a.gd", True), ("core/x/a.gd", "core", True), ("core/x/a.gd", "core/", True), ("core/x/a.gd", "core/**", True),
                      ("core/ab.gd", "core/a*.gd", True), ("Core/A.gd", "core/a.gd", True), ("mods/base/painted.json", "mods/base/*/oxgate.json", False),
                      ("docs/README.md", "docs/*/a.md", False), ("core", "core/a.gd", False), ("core/x/a.gd", "core/*.gd", False), ("core/*", "core/a.gd", False)]:
        check((board.outside([f], [p]) == []) == own, "a change to %s is %s %s" % (f, "inside" if own else "outside", p))

    # --- making a ticket
    real_push = board.push_board
    board.push_board = lambda: False
    no("a write the empty board did not take", "again", *add("zero", "uhura", "core/zero.gd"))
    board.push_board = real_push
    check(not os.path.exists(os.path.join(BOARD, "tickets", "zero.json")), "and it is not in the clone either")
    yes(*add("one", "uhura", "core/one.gd,docs/one/**"))
    check(ticket("one")["status"] == "parked", "a new ticket is parked")
    for shared in ("DEVLOG.md", "project.godot", "NOW.md", "*.md", "**"):
        no("a ticket that owns " + shared, "landing step", *add("bad", "sulu", "core/z.gd," + shared))
    no("a path out of the project", "path", *add("bad", "sulu", "../x"))
    no("no owned paths", "owned_paths", *add("bad", "sulu", ""))
    no("a ticket on main itself", "branch", *add("bad", "sulu", "core/z.gd", "--branch", "main"))
    no("a second ticket of one name", "already", *add("one", "sulu", "core/z.gd"))

    # --- approve is a person's
    no("claiming what nobody approved", "approved", "claim", "one", "--as", "uhura")
    r = subprocess.run([sys.executable, "-c", "import sys; sys.path.insert(0, sys.argv[1]); import board; board.ROOT, board.BOARD = "
                        "sys.argv[2:4]; sys.exit(board.main(['approve', 'one']))", HERE, GAME, BOARD], input=b"one\n",
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    check(r.returncode != 0 and b"keyboard" in r.stdout, "refused: approve with no person at a terminal, the answer piped in", str(r.stdout))
    check(ticket("one")["status"] == "parked", "and the ticket is still parked")
    board.ask = lambda question: "no"
    no("approve, answered with something else", "not approved", "approve", "one")
    approve("one")
    check(ticket("one")["status"] == "approved", "approved by the answer")

    # --- or walaby's word, written down by Mr. Scott and by nobody else
    for tid in ("wa", "wb"):
        yes(*add(tid, "sulu", "core/%s.gd" % tid))
    no("A WORD WRITTEN DOWN BY ANOTHER POST", "--as scott", "approve", "wa", "--as", "spock", "--word", "yes")
    no("a word with no post", "--as scott", "approve", "wa", "--word", "yes")
    no("an empty word", "--as scott", "approve", "wa", "--as", "scott", "--word", " ")
    no("a word for --all, which names nothing", "name the ids", "approve", "--all", "--as", "scott", "--word", "yes")
    no("--as scott with no word, and no person at a terminal", "keyboard", "approve", "wa", "--as", "scott")
    check(ticket("wa")["status"] == "parked", "and it is still parked")
    yes("approve", "wa", "wb", "--as", "scott", "--word", "Yes, make it so")
    check([ticket(x)["status"] for x in ("wa", "wb")] == ["approved"] * 2, "two approved on one word")
    check("Yes, make it so" in git(BOARD, "log", "-1", "--format=%s"), "and the board's log keeps the words")
    rewrite("wa", spec="another job")
    no("claim, changed after walaby's word", "since it was approved", "claim", "wa", "--as", "sulu")
    yes(*add("wg", "sulu", "tools/verd*.py"))
    no("A WORD FOR A GATE FILE", "does not cover", "approve", "wg", "--as", "scott", "--word", "yes")
    for tid in ("wa", "wb", "wg"):
        rewrite(tid, status="landed")

    # --- the fence between two jobs
    yes(*add("two", "sulu", "core/o*.gd"))
    approve("two")
    yes(*add("three", "sulu", "core/three.gd", "--depends-on", "one"))
    approve("three")
    check("one" in yes("next", "--post", "uhura"), "next names the job")
    no("somebody else's job", "uhura", "claim", "one", "--as", "sulu")
    yes("claim", "one", "--as", "uhura")
    before = git(BOARD, "rev-parse", "HEAD")
    board.ask = lambda question: "two"
    no("OVERLAP, dispatch of core/o*.gd while core/one.gd is active", "overlap", "dispatch", "--post", "sulu", "--ticket", "two")
    no("OVERLAP, the same in a dry run", "overlap", "dispatch", "--post", "sulu", "--ticket", "two", "--dry-run")
    board.ask = real_ask
    no("OVERLAP, claim", "overlap", "claim", "two", "--as", "sulu")
    no("a job whose depends_on has not landed", "one", "claim", "three", "--as", "sulu")
    check(git(BOARD, "rev-parse", "HEAD") == before, "a refusal writes nothing")
    yes(*add("four", "uhura", "core/four.gd"))
    yes(*add("seven", "scott", "core/seven.gd"))
    approve("seven")
    approve("four")
    no("a second active job for one post", "one", "claim", "four", "--as", "uhura")

    # --- report, verify, land
    no("done, with no branch pushed", "feat/one", "report", "one", "--as", "uhura", "--done", "--result", "x")
    commit({"core/one.gd": "1", "core/two.gd": "2"}, "strays", "feat/one")
    yes("report", "one", "--as", "uhura", "--done", "--result", "built")
    no("verify of a branch that changes a file outside its own", "core/two.gd", "verify", "one", "--as", "scott", "--result", "fine")
    commit({"core/one.gd": "1", "DEVLOG.md": "x"}, "writes the log", "feat/one2")
    git(GAME, "push", "-q", "-f", "origin", "feat/one2:feat/one")
    no("verify of a branch that writes DEVLOG.md", "DEVLOG.md", "verify", "one", "--as", "scott", "--result", "fine")
    long = lambda first, last: "\n".join([first] + LONG[1:-1] + [last])
    work = {"core/one.gd": "if a:\n    b()\n    c()\n", "docs/one/a.md": "x", "docs/one/long.md": long("line 1", "the work")}
    tip = commit(work, "clean", "feat/one3")
    git(GAME, "push", "-q", "-f", "origin", "feat/one3:feat/one")
    no("land before verify", "verified", "land", "one", "--sha", "origin/main")
    yes("claim", "four", "--as", "uhura")
    check(ticket("one")["status"] == "ready_for_verify", "a post whose job waits to be verified may take another")
    no("OVERLAP, with a job that waits to be verified", "overlap", "claim", "two", "--as", "sulu")
    no("SELF-VERIFY, the builder verifies their own work", "built it", "verify", "one", "--as", "uhura", "--result", "PASS")
    if "--board-break=selfverify" in sys.argv:
        return
    no("verify with nothing to show for it", "result", "verify", "one", "--as", "scott", "--result", "  ")
    no("verify on a result that says FAIL", "FAIL", "verify", "one", "--as", "scott", "--result", "BOARD: FAIL (1 of 9)")
    for bad in ("10 failed", "Failed", "it fails", "2 failures", "a failing check", "PASS (95 squares, 0 failed), then 10 failed", "failures: 05", "1.0 failed"):
        no("verify on the result: " + bad, "the result says", "verify", "one", "--as", "scott", "--result", bad)
    for fine in ("PASS (95 squares, 0 failed)", "PASS, no failures", "Failed: 0", "0 squares failed", "failsafe on"):
        check(board.failure(fine) == "", "no failure is read in: " + fine)
    yes("verify", "one", "--as", "scott", "--result", "PASS, and the made fault FAILs", "--force")
    check("forced" in ticket("one")["result"], "a forced verify says so in the ticket")
    check(ticket("one")["verified_by"] == "scott" and ticket("one")["verified_sha"] == tip, "who verified it, and which commit")
    no("a second verify of the same commit", "is verified", "verify", "one", "--as", "sulu", "--result", "PASS")
    no("land of a commit that is not on main", "origin/main", "land", "one", "--sha", tip)
    other = commit({"core/else.gd": "1"}, "another's work")
    no("land named by a commit that is not this work", "not this ticket", "land", "one", "--sha", other)
    main_moved = dict(work, **{"docs/one/long.md": long("main moved this", "the work")})
    trials = [("a file outside the fence", "core/five.gd", dict(work, **{"core/five.gd": "5"})),
              ("THE SAME FILE NAMES AND OTHER CONTENT", "docs/one/a.md", dict(work, **{"docs/one/a.md": "y"})),
              ("only its indents changed", "core/one.gd", dict(work, **{"core/one.gd": "if a:\n    b()\nc()\n"})),
              ("a change of its own beside the work", "docs/one/long.md", main_moved),
              ("a file of the work left out", "docs/one/a.md", {k: work[k] for k in work if k != "docs/one/a.md"})]
    for what, words, files in trials:
        sha = commit(dict(files, **{"DEVLOG.md": what}), what)
        no("land of a commit with " + what, words, "land", "one", "--sha", sha)
        git(GAME, "push", "-q", "-f", "origin", other + ":main")
        git(GAME, "fetch", "-q")
    commit({"docs/one/long.md": long("main moved this", "line 30")}, "main moves in the same file")
    good = commit(dict(main_moved, **{"DEVLOG.md": "a", "project.godot": 'config/version="0.1.8"\n'}), "landed")
    commit({"core/one.gd": "more"}, "after the verify", "feat/one", tip)
    no("land when the branch moved after it was verified", "moved", "land", "one", "--sha", good)
    no("the builder verifies it again", "built it", "verify", "one", "--as", "uhura", "--result", "PASS")
    yes("verify", "one", "--as", "scott", "--result", "PASS again")
    check(ticket("one")["verified_sha"] == git(GAME, "rev-parse", "feat/one"), "a branch that moved can be verified again")
    git(GAME, "push", "-q", "-f", "origin", tip + ":feat/one")
    yes("verify", "one", "--as", "scott", "--result", "PASS")
    yes("land", "one", "--sha", good)                    # (main had moved another line of the same file: the change is the same)
    check(ticket("one")["landed_sha"] == good, "the landed commit is kept")

    # --- other honest ways onto main, and one that is not
    def built(tid, *steps):
        """A ticket of scott's, verified, its branch of several commits; the branch's tip."""
        yes(*add(tid, "scott", "docs/%s/**" % tid))
        approve(tid)
        yes("claim", tid, "--as", "scott")
        at = "origin/main"
        for files in steps:
            at = commit({"docs/%s/%s" % (tid, f): text for f, text in files.items()}, "a step", "feat/" + tid, at)
        yes("report", tid, "--as", "scott", "--done", "--result", "built")
        yes("verify", tid, "--as", "sulu", "--result", "PASS")
        return at

    def merged(tid, **also):
        git(GAME, "checkout", "-q", "-B", "main", "origin/main")
        git(GAME, "merge", "-q", "--no-ff", "--no-commit", "feat/" + tid)
        for f, text in dict(also, **{"DEVLOG": tid}).items():
            with open(os.path.join(GAME, "DEVLOG.md" if f == "DEVLOG" else "docs/%s/%s.md" % (tid, f)), "w") as out:
                out.write(text)
        git(GAME, "add", "-A")
        git(GAME, "commit", "-q", "-m", "merge " + tid)
        git(GAME, "push", "-q", "origin", "main")
        return git(GAME, "rev-parse", "HEAD")
    tip = built("ff", {"a.md": "1"}, {"b.md": "2"}, {"a.md": "3"})
    git(GAME, "push", "-q", "origin", tip + ":main")
    git(GAME, "fetch", "-q")
    yes("land", "ff", "--sha", tip)
    check(ticket("ff")["landed_sha"] == tip, "A FAST-FORWARD OF SEVERAL COMMITS lands")
    commit({"docs/mend/long.md": "\n".join(LONG)}, "a file for the merge")
    built("mend", {"new.md": "1"}, {"long.md": long("line 1", "the work")})
    commit({"docs/mend/long.md": long("main moved this", "line 30")}, "main moves in the same file")
    sha = merged("mend")
    yes("land", "mend", "--sha", sha)
    check(ticket("mend")["landed_sha"] == sha, "AN HONEST MERGE lands, main having moved in the same file")
    built("sly", {"a.md": "1", "b.md": "2"})
    no("A MERGE THAT ALSO ALTERS THE WORK", "docs/sly/b.md", "land", "sly", "--sha", merged("sly", b="something else"))
    built("extra", {"a.md": "1"})
    no("A MERGE WITH ANOTHER FILE OF THE JOB'S OWN, never verified", "docs/extra/added.md", "land", "extra", "--sha", merged("extra", added="new"))
    built("replay", {"a.md": "1"}, {"b.md": "2"})
    commit({"core/else.gd": "2"}, "main moves")
    commit({"docs/replay/a.md": "1"}, "the first again")
    no("a branch put on main again as several commits", "squash", "land", "replay", "--sha", commit({"docs/replay/b.md": "2"}, "the second again"))

    # --- next: what can be worked on goes before what waits for somebody else
    check('"id": "seven"' in yes("next", "--post", "scott"), "NEXT names the approved job, not the ones verified or waiting to be")
    rewrite("seven", status="parked")
    check('"status": "verified"' in yes("next", "--post", "scott"), "and with nothing to start, what waits")
    rewrite("seven", status="approved")

    # --- approved again: what was verified was another job
    rewrite("sly", spec="another job")
    approve("sly")
    t = ticket("sly")
    check((t["verified_by"], t["verified_base"], t["verified_sha"], t["status"]) == ("", "", "", "ready_for_verify"),
          "APPROVED AGAIN, a ticket is no longer verified", str(t["status"]) + " by " + t["verified_by"])
    good = git(GAME, "rev-parse", "origin/main")
    said = yes("status")
    check(good[:9] in said and "0.1.8" in said and "landed" in said, "status says main's commit, its version and the tickets", said)

    # --- dispatch: one approval = one start; --retry still asks at the keyboard
    def dispatch(*more):
        board.ask = lambda question: "three"
        got = run("dispatch", "--post", "sulu", "--ticket", "three", *more)
        board.ask = real_ask
        return got
    head = git(BOARD, "rev-parse", "HEAD")
    ok, said = dispatch("--dry-run")
    check(ok and "git --version" in said and git(BOARD, "rev-parse", "HEAD") == head, "a dry run says what it would start and writes nothing", said)
    # First start of an approved ticket needs no second keyboard prompt
    board.ask = real_ask
    yes("dispatch", "--post", "sulu", "--ticket", "three")
    check(ticket("three")["stalls"] == 1 and ticket("three")["status"] == "in_progress", "approved ticket starts without a second prompt, and leaving no branch is one stall")
    no("A SECOND DISPATCH of a job in progress, without --retry", "--retry", "dispatch", "--post", "sulu", "--ticket", "three")
    no("dispatch --retry with no person at a terminal", "keyboard", "dispatch", "--post", "sulu", "--ticket", "three", "--retry")
    dispatch("--retry")
    check(ticket("three")["stalls"] == 2 and ticket("three")["status"] == "blocked", "blocked at two stalls")
    ok, said = dispatch("--retry")
    check(not ok and "blocked" in said, "refused: dispatch of a blocked job", said)
    approve("three")
    commit({"core/three.gd": "3"}, "work", "feat/three")
    yes("dispatch", "--post", "sulu", "--ticket", "three")
    check(ticket("three")["status"] == "ready_for_verify", "a script that ends well with its branch pushed is ready to be verified")

    # --- what was approved is what is started
    yes(*add("eight", "spock", "core/eight.gd"))
    approve("eight")
    for field, value in [("spec", "do something else"), ("owned_paths", ["core/**"]), ("tools", "git push"), ("check_cmd", "none")]:
        kept = ticket("eight")[field]
        rewrite("eight", **{field: value})
        no("claim, its %s changed after approve" % field, "since it was approved", "claim", "eight", "--as", "spock")
        no("dispatch, its %s changed after approve" % field, "since it was approved", "dispatch", "--post", "spock", "--ticket", "eight", "--dry-run")
        rewrite("eight", **{field: kept})
    rewrite("eight", spec="new words")
    approve("eight")
    yes("claim", "eight", "--as", "spock")
    rewrite("eight", owned_paths=["core/eight.gd", "core/nine.gd"])
    yes("report", "eight", "--as", "spock", "--stall", "--result", "x")
    yes("report", "eight", "--as", "spock", "--stall", "--result", "x")

    # --- what a person reads before they answer
    dirty = "a\x1b[2Kb\x07\x7f\u202e\r\x9bz"
    seen = []
    yes("add", "nine", "--title", dirty, "--spec", dirty, "--done", dirty, "--post", "spock", "--runner", "claude", "--branch", "feat/nine",
        "--check-cmd", dirty, "--owned-paths", "core/n9.gd")
    board.ask = lambda question: "nine"
    seen.append(yes("approve", "nine"))
    seen.append(run("dispatch", "--post", "spock", "--ticket", "nine", "--dry-run")[1])
    seen.append(yes("status"))
    seen.append(yes("next", "--post", "spock"))
    board.ask = real_ask
    check("Done means" in seen[1] and all(c == "\n" or c.isprintable() for s in seen for c in s), "no control character of a ticket reaches the terminal", ascii(seen[1]))

    # --- Part B: codex & gemini fence, command lines, isolated --in checkout, missing program, and post-run stray check
    for kind in ("codex", "gemini"):
        for bad_path in ("core/x.gd", "mods/base/maps/city.json", "mods/base/scripts/x.gd", "art/lib/util.py",
                         "CLAUDE.md", "tools/verdicts.py", "tools/hooks/pre-push", "tools/check_makers_clean.py"):
            no("add %s owning forbidden %s" % (kind, bad_path), "cannot own",
               "add", "bad-" + kind, "--title", "t", "--spec", "s", "--done", "d", "--post", "spock",
               "--runner", kind, "--branch", "feat/bad-" + kind, "--check-cmd", "c", "--owned-paths", bad_path)
    no("add gemini owning non-check .gd", "cannot own GDScript",
       "add", "bad-gem-gd", "--title", "t", "--spec", "s", "--done", "d", "--post", "spock",
       "--runner", "gemini", "--branch", "feat/bad-gem-gd", "--check-cmd", "c", "--owned-paths", "tools/other.gd")
    no("add gemini owning bare directory that could hold .gd", "cannot own GDScript",
       "add", "bad-gem-dir", "--title", "t", "--spec", "s", "--done", "d", "--post", "spock",
       "--runner", "gemini", "--branch", "feat/bad-gem-dir", "--check-cmd", "c", "--owned-paths", "docs/sub")
    yes("add", "gem-chk", "--title", "gem check", "--spec", "s", "--done", "d", "--post", "spock",
        "--runner", "gemini", "--branch", "feat/gem-chk", "--check-cmd", "c",
        "--owned-paths", "tools/check_demo.gd,docs/gem_note.md,art/gem_prop.py,mods/base/talk/gem.json")
    approve("gem-chk")
    yes("add", "cdx-ok", "--title", "codex content", "--spec", "s", "--done", "d", "--post", "spock",
        "--runner", "codex", "--model", "o3-test", "--branch", "feat/cdx-ok", "--check-cmd", "c", "--owned-paths", "docs/cdx_demo.md")
    approve("cdx-ok")
    # Hand-edited forbidden ticket is also refused by approve and dispatch
    before_bad = git(BOARD, "rev-parse", "HEAD")
    rewrite("cdx-ok", owned_paths=["core/sneaky.gd"])
    board.ask = lambda question: "cdx-ok"
    no("approve refuses hand-edited codex ticket owning core/", "cannot own", "approve", "cdx-ok")
    no("dispatch refuses hand-edited codex ticket owning core/", "cannot own", "dispatch", "--post", "spock", "--ticket", "cdx-ok", "--dry-run")
    board.ask = real_ask
    git(BOARD, "reset", "-q", "--hard", before_bad)
    git(BOARD, "push", "-q", "-f", "origin", "HEAD:main")
    # Exact command lines, model only when set, and never yolo/danger/bypass flags
    cdx_line, cdx_stdin, cdx_ord = board.runner_line(ticket("cdx-ok"))
    check(cdx_line == ["codex", "exec", "--ignore-user-config", "--no-subagents", "--sandbox", "workspace-write", "-m", "o3-test", "-"]
          and "Ticket cdx-ok" in cdx_stdin and "Ticket cdx-ok" in cdx_ord,
          "codex command line uses workspace-write, model when set, and stdin", str(cdx_line))
    gem_line, gem_stdin, gem_ord = board.runner_line(ticket("gem-chk"))
    check(gem_line == ["gemini", "-p", "", "--approval-mode", "auto_edit"]
          and "Ticket gem-chk" in gem_stdin and "Ticket gem-chk" in gem_ord
          and "agy" not in " ".join(gem_line).lower(),
          "gemini command line stays strictly gemini CLI (never silently agy)", str(gem_line))
    yes("add", "agy-ok", "--title", "agy explicit", "--spec", "s", "--done", "d", "--post", "spock",
        "--runner", "agy", "--branch", "feat/agy-ok", "--check-cmd", "c", "--owned-paths", "docs/agy_demo.md")
    approve("agy-ok")
    agy_line, agy_stdin, agy_ord = board.runner_line(ticket("agy-ok"))
    check(agy_line[:5] == ["agy", "--mode", "accept-edits", "--sandbox", "--disable-slash-commands"]
          and agy_line[5] == "--print" and "Ticket agy-ok" in agy_line[6] and agy_stdin == ""
          and "--model" not in agy_line[:6],
          "agy runner is separate from gemini and uses sandboxed agy --print", str(agy_line[:6]))
    check(all("push nothing" in o and "board.py report" not in o for o in (cdx_ord, gem_ord, agy_ord)), "a lane is not told to push or report, which its sandbox stops")
    for ln in (cdx_line, gem_line, agy_line[:6]):
        joined = " ".join(ln).lower()
        check(not any(w in joined for w in ("yolo", "danger", "bypass", "full-access", "skip-permissions")),
              "no unsafe bypass flags", joined)
    # Missing program refuses and changes nothing
    real_find = board.find_program
    board.find_program = lambda name: None
    head_before = git(BOARD, "rev-parse", "HEAD")
    board.ask = lambda question: "cdx-ok"
    no("dispatch codex when binary missing", "not found", "dispatch", "--post", "spock", "--ticket", "cdx-ok")
    board.find_program = real_find
    board.ask = real_ask
    check(ticket("cdx-ok")["status"] == "approved" and ticket("cdx-ok")["stalls"] == 0 and git(BOARD, "rev-parse", "HEAD") == head_before,
          "missing codex leaves ticket and board untouched")
    # --in pointing to main repo ROOT is refused
    board.ask = lambda question: "cdx-ok"
    no("dispatch --in pointing to project main folder", "main folder",
       "dispatch", "--post", "spock", "--ticket", "cdx-ok", "--in", GAME, "--dry-run")
    board.ask = real_ask
    # Stand-in codex & gemini programs in an isolated --in checkout (never real binaries)
    fake_bin = os.path.join(WORK, "fake_bin")
    os.makedirs(fake_bin, exist_ok=True)
    record_file = os.path.join(WORK, "fake_record.json")
    for prog, touch_rel in (("codex", "docs/cdx_demo.md"), ("gemini", "core/stray_by_gemini.gd")):
        script_path = os.path.join(fake_bin, prog)
        with open(script_path, "w") as f:
            f.write("#!%s\nimport json, os, sys\n" % sys.executable
                    + "inp = sys.stdin.read()\n"
                    + "open(%r, 'w').write(json.dumps({'argv': sys.argv, 'cwd': os.getcwd(), 'stdin': inp}))\n" % record_file
                    + "p = os.path.join(os.getcwd(), %r)\n" % touch_rel
                    + "os.makedirs(os.path.dirname(p), exist_ok=True)\n"
                    + "open(p, 'w').write('touched\\n')\n"
                    + "open(os.path.join(os.getcwd(), 'beside.png.import'), 'w').write('by Godot')\n"
                    + "sys.exit(0)\n")
        os.chmod(script_path, 0o755)
    cdx_lane = os.path.join(WORK, "lane_cdx")
    gem_lane = os.path.join(WORK, "lane_gem")
    board.find_program = lambda name: os.path.join(fake_bin, name) if name in ("codex", "gemini") else real_find(name)
    yes("dispatch", "--post", "spock", "--ticket", "cdx-ok", "--in", cdx_lane)
    rec = json.load(open(record_file))
    check(os.path.realpath(rec["cwd"]) == os.path.realpath(cdx_lane)
          and git(cdx_lane, "rev-parse", "--abbrev-ref", "HEAD") == "feat/cdx-ok"
          and "Ticket cdx-ok" in rec["stdin"] and "--sandbox" in rec["argv"] and "workspace-write" in rec["argv"],
          "stand-in codex ran in isolated --in checkout on ticket branch with order on stdin", str(rec))
    check(not os.path.exists(os.path.join(cdx_lane, ".git", "objects", "info", "alternates")), "THE COPY HOLDS ITS OWN COMMITS, which a sandbox may read")
    check("1 file(s)" in ticket("cdx-ok")["result"], "what Godot writes beside a picture is no stray and is not counted", ticket("cdx-ok")["result"])
    check(ticket("cdx-ok")["stalls"] == 0 and "inside fence" in ticket("cdx-ok")["result"],
          "clean in-fence sandboxed run does not count as a stall", ticket("cdx-ok")["result"])
    # Dirty --in checkout is refused
    board.ask = lambda question: "cdx-ok"
    no("dispatch into dirty --in checkout", "uncommitted changes",
       "dispatch", "--post", "spock", "--ticket", "cdx-ok", "--retry", "--in", cdx_lane)
    board.ask = real_ask
    # (cdx-ok is still under way, and the same post starts gemini beside it)
    yes("dispatch", "--post", "spock", "--ticket", "gem-chk", "--in", gem_lane, "--dry-run")
    # Mark cdx-ok blocked so spock can dispatch gem-chk and test stray-file stall naming
    yes("report", "cdx-ok", "--as", "spock", "--stall", "--result", "done testing 1")
    yes("report", "cdx-ok", "--as", "spock", "--stall", "--result", "done testing 2")
    yes("dispatch", "--post", "spock", "--ticket", "gem-chk", "--in", gem_lane)
    board.find_program = real_find
    t_gem = ticket("gem-chk")
    check(t_gem["stalls"] == 1 and "core/stray_by_gemini.gd" in t_gem["result"],
          "post-run stray file outside owned_paths triggers stall and names file", t_gem["result"])
    yes("report", "gem-chk", "--as", "spock", "--stall", "--result", "done testing")

    # --- a run that will not end takes its children with it; a runner that is not there is no stall
    py = sys.executable.replace("\\", "/")
    beat = os.path.join(WORK, "beat").replace("\\", "/")
    child = os.path.join(WORK, "child.py").replace("\\", "/")
    with open(child, "w") as f:
        f.write("import subprocess, sys, time\nif len(sys.argv) == 2:\n    subprocess.Popen([sys.executable] + sys.argv + ['x'])\n"
                "for i in range(100):\n    time.sleep(0.2)\n    if len(sys.argv) > 2:\n        open(sys.argv[1], 'a').write('.')\n")
    size = lambda: os.path.getsize(beat) if os.path.exists(beat) else 0
    teller = os.path.join(WORK, "teller.py").replace("\\", "/")
    with open(teller, "w") as f:
        f.write("import sys\nsys.path.insert(0, %r)\nimport board\nboard.ROOT, board.BOARD = %r, %r\n" % (HERE, GAME, BOARD)
                + "sys.exit(board.main(['report', 'tells', '--as', 'uhura', '--stall', '--result', 'no luck']))\n")
    yes("report", "four", "--as", "uhura", "--stall", "--result", "x")
    yes("report", "four", "--as", "uhura", "--stall", "--result", "x")
    yes(*add("tells", "uhura", "core/tells.gd", "--tools", '"%s" "%s"' % (py, teller)))
    approve("tells")
    board.ask = lambda question: "tells"
    yes("dispatch", "--post", "uhura", "--ticket", "tells")
    board.ask = real_ask
    check(ticket("tells")["stalls"] == 1 and ticket("tells")["result"] == "no luck", "A RUNNER THAT REPORTS ITS OWN STALL has one, not two", str(ticket("tells")["stalls"]))
    for tid, line in (("long", '"%s" "%s" "%s"' % (py, child, beat)), ("gone", "no-such-program-here")):
        yes(*add(tid, "sulu", "core/%s.gd" % tid, "--tools", line))
        approve(tid)
    board.ask = lambda question: "gone"
    no("dispatch of a runner this machine has not got", "not found", "dispatch", "--post", "sulu", "--ticket", "gone")
    check(ticket("gone")["stalls"] == 0 and ticket("gone")["status"] == "approved", "and that is no stall")
    board.ask = lambda question: "long"
    run("dispatch", "--post", "sulu", "--ticket", "long", "--minutes", "0.04")
    board.ask = real_ask
    at_end = size()
    time.sleep(1.2)
    check(at_end > 0 and size() == at_end, "a run stopped by its time limit leaves no child running", "%d beats, then %d" % (at_end, size()))
    check(ticket("long")["stalls"] == 1, "and is one stall")

    # --- two machines at once, and a folder that is not the board
    board.BOARD = OTHER

    def late():
        board.push_board, board.BOARD = real_push, BOARD
        yes("claim", "seven", "--as", "scott")
        board.BOARD = OTHER
        return real_push()
    board.push_board = late
    no("the slower of two writes at once", "again", *add("five", "spock", "core/five.gd"))
    board.push_board = real_push
    yes(*add("five", "spock", "core/five.gd"))
    # --- two people start one job again at the same moment
    ran = os.path.join(WORK, "ran").replace("\\", "/")
    runs = lambda: os.path.getsize(ran) if os.path.exists(ran) else 0
    with open(child, "w") as f:
        f.write("import sys\nopen(sys.argv[1], 'a').write('.')\nsys.exit(1)\n")
    board.BOARD = BOARD
    yes(*add("twice", "spock", "core/twice.gd", "--tools", '"%s" "%s" "%s"' % (py, child, ran)))
    approve("twice")
    again = ("dispatch", "--post", "spock", "--ticket", "twice")
    board.ask = lambda question: "twice"
    yes(*again)
    check(runs() == 1 and ticket("twice")["dispatch_run"] == 0, "started once")

    def other_first():
        board.push_board, board.BOARD = real_push, BOARD
        yes(*again + ("--retry",))
        board.BOARD = OTHER
        return real_push()
    board.push_board, board.BOARD = other_first, OTHER
    no("THE SLOWER OF TWO RETRIES at once", "run it again", *again + ("--retry",))
    board.push_board, board.ask = real_push, real_ask
    check(runs() == 2, "and it started nothing", "%d runs" % runs())
    check(ticket("twice")["dispatch_run"] == 1, "the retry is counted")
    yes("status")

    git(OTHER, "commit", "-q", "--allow-empty", "-m", "nobody pushed this")
    mine = git(OTHER, "rev-parse", "HEAD")
    no("STATUS OVER A COMMIT NOBODY PUSHED", "not pushed", "status")
    check(git(OTHER, "rev-parse", "HEAD") == mine, "and that commit is still there")
    board.BOARD = os.path.join(GAME, "core")
    no("a board folder inside the game's own repository", "clone", "status")
    board.BOARD = GAME
    no("the game's repository as the board", "clone", "status")

    # --- Part A: approve in one go (batch, short summary, Gate 1 zip, changed-since-approved, mid-read race)
    board.BOARD = BOARD
    yes("add", "batch-a", "--title", "Gate 1 tool fix", "--spec", "GATE 1: lands before the zip.", "--done", "done",
        "--post", "scott", "--runner", "script", "--tools", "git --version", "--branch", "feat/batch-a",
        "--check-cmd", "true", "--owned-paths", "tools/a_demo.py")
    yes("add", "batch-b", "--title", "Gate 2 boat", "--spec", "GATE 2 SIDE WORK: after the zip.", "--done", "done",
        "--post", "sulu", "--runner", "script", "--tools", "git --version", "--branch", "feat/batch-b",
        "--check-cmd", "true", "--owned-paths", "mods/base/vehicles/b_demo.json")
    # Batch approve with no tty is refused
    r = subprocess.run([sys.executable, "-c", "import sys; sys.path.insert(0, sys.argv[1]); import board; board.ROOT, board.BOARD = "
                        "sys.argv[2:4]; sys.exit(board.main(['approve', '--all']))", HERE, GAME, BOARD], input=b"APPROVE 2\n",
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    check(r.returncode != 0 and b"keyboard" in r.stdout, "refused: batch approve with no person at a terminal", str(r.stdout))
    # Wrong confirmation approves none
    board.ask = lambda question: "APPROVE 1"
    no("batch approve with wrong count", "not approved", "approve", "batch-a", "batch-b")
    check(ticket("batch-a")["status"] == "parked" and ticket("batch-b")["status"] == "parked", "wrong batch answer approves none")
    # Multi-id approve shows short fields + Gate 1 zip status and approves all on APPROVE 2
    board.ask = lambda question: "APPROVE 2"
    said = yes("approve", "batch-a", "batch-b")
    board.ask = real_ask
    check("batch-a" in said and "before Gate 1 zip" in said and "tools/a_demo.py" in said
          and "batch-b" in said and "after Gate 1 zip" in said and "feat/batch-b" in said,
          "batch approve shows id, branch, owned_paths and Gate 1 zip status", said)
    check(ticket("batch-a")["status"] == "approved" and ticket("batch-b")["status"] == "approved", "APPROVE 2 approves both")
    # Ticket changed after approval shows which field changed; --all --full prints full text
    rewrite("batch-a", spec="GATE 1: updated spec text.")
    yes("add", "batch-c", "--title", "Batch C", "--spec", "unique-full-spec-marker", "--done", "done",
        "--post", "uhura", "--runner", "script", "--tools", "git --version", "--branch", "feat/batch-c",
        "--check-cmd", "true", "--owned-paths", "docs/batch_c.md")
    board.ask = lambda question: "no"
    ok, said_short = run("approve", "--all")
    check(not ok and "changed since approved: spec" in said_short and "unique-full-spec-marker" not in said_short,
          "approve --all shows changed field and keeps short summary", said_short)
    ok, said_full = run("approve", "--all", "--full")
    check(not ok and "unique-full-spec-marker" in said_full and "changed since approved: spec" in said_full,
          "approve --all --full shows full text", said_full)
    # Mid-read change on single approve <id>: refused by name and newer text left alone
    def tamper_single(_q):
        rewrite("batch-c", spec="newer text written mid-read")
        return "batch-c"
    board.ask = tamper_single
    no("single approve when ticket changed mid-read", "batch-c", "approve", "batch-c")
    board.ask = real_ask
    check(ticket("batch-c")["status"] == "parked" and ticket("batch-c")["spec"] == "newer text written mid-read",
          "single mid-read edit is refused and newer text stays intact")
    # Mid-read change in batch approve --all: changed one refused & untouched, unchanged sibling approved
    approvable_now = [t["id"] for t in board.tickets().values() if board.approvable(t)]
    def tamper_batch_n(_q):
        rewrite("batch-c", spec="even newer text mid-batch")
        return "APPROVE %d" % len(approvable_now)
    board.ask = tamper_batch_n
    no("batch approve when one ticket changed mid-read", "batch-c", "approve", "--all")
    board.ask = real_ask
    check(ticket("batch-c")["status"] == "parked" and ticket("batch-c")["spec"] == "even newer text mid-batch",
          "changed ticket in batch stays parked with its newer text")
    check(ticket("batch-a")["approved_digest"] == board.digest(ticket("batch-a")),
          "unchanged sibling in the same batch goes through")

    # --- Part C: one run per runner at a time, and verify --back "reason"
    yes("report", "tells", "--as", "uhura", "--stall", "--result", "done testing")
    yes("add", "cdx-one", "--title", "codex one", "--spec", "first", "--done", "done", "--post", "spock",
        "--runner", "codex", "--branch", "feat/cdx-one", "--check-cmd", "true", "--owned-paths", "docs/cdx_one.md")
    yes("add", "cdx-two", "--title", "codex two", "--spec", "second", "--done", "done", "--post", "uhura",
        "--runner", "codex", "--branch", "feat/cdx-two", "--check-cmd", "true", "--owned-paths", "docs/cdx_two.md")
    approve("cdx-one")
    approve("cdx-two")
    yes("claim", "cdx-one", "--as", "spock")
    no("second active job for the same runner (codex) across different posts", "codex runner",
       "claim", "cdx-two", "--as", "uhura")
    no("dispatch refuses second active job for same runner", "codex runner",
       "dispatch", "--post", "uhura", "--ticket", "cdx-two", "--dry-run")
    for tid, post in (("cla-one", "scott"), ("cla-two", "sulu")):
        yes("add", tid, "--title", tid, "--spec", "s", "--done", "d", "--post", post, "--runner", "claude", "--branch", "feat/" + tid,
            "--check-cmd", "true", "--owned-paths", "docs/%s.md" % tid)
        rewrite(tid, approved_digest=board.digest(ticket(tid)), status="approved")
    mine = [t["id"] for t in board.tickets().values() if t["post"] in ("scott", "sulu") and t["status"] == "in_progress"]
    for tid in mine:
        rewrite(tid, status="blocked")
    yes("claim", "cla-one", "--as", "scott")
    yes("claim", "cla-two", "--as", "sulu")     # (TWO CLAUDE JOBS at two posts: three machines, three chats)
    for tid in ("cla-one", "cla-two"):
        rewrite(tid, status="landed")
    commit({"docs/cdx_one.md": "v1\n"}, "v1", "feat/cdx-one")
    yes("report", "cdx-one", "--as", "spock", "--done", "--result", "built v1")
    no("verify --back by the builder itself", "built it", "verify", "cdx-one", "--as", "spock", "--back", "fix it")
    no("verify --back with empty reason", "what needs fixing", "verify", "cdx-one", "--as", "scott", "--back", "   ")
    yes("verify", "cdx-one", "--as", "scott", "--back", "fix the missing header")
    t_back = ticket("cdx-one")
    check(t_back["status"] == "approved" and t_back["approved_digest"] == board.digest(t_back)
          and t_back["feedback"] == "fix the missing header",
          "verify --back returns ticket to approved with feedback and intact approval digest", str(t_back))
    said_back = yes("dispatch", "--post", "spock", "--ticket", "cdx-one", "--dry-run")
    check("fix the missing header" in said_back, "next dispatch order includes review feedback", said_back)

    # --- Fleet checkin & unified cross-machine status (Sherry, Paul, Mark, Codex, Gemini)
    no("checkin with empty --doing", "doing", "checkin", "--as", "sulu", "--doing", "   ")
    yes("checkin", "--as", "sulu", "--doing", "D3D12 check on oxgate sightlines", "--branch", "port/oxgate-sightlines-and-drives")
    yes("checkin", "--as", "uhura", "--doing", "Fixing 5 bridge faults", "--branch", "mark/bridge-guest-peds")
    yes("checkin", "--as", "scott", "--doing", "Verifying river boats", "--state", "working")
    yes("checkin", "--as", "codex", "--doing", "Building army utility vehicle", "--ticket", "fob-utility-vehicle-1")
    yes("checkin", "--as", "gemini", "--doing", "Building FOB perimeter kit", "--ticket", "fob-perimeter-kit-1")
    board.push_board = lambda: False
    no("checkin rollback on push conflict", "again", "checkin", "--as", "sulu", "--doing", "should not stick")
    board.push_board = real_push
    said_fleet = yes("status")
    check("CREW" in said_fleet
          and "sulu   (paul  )" in said_fleet and "D3D12 check on oxgate sightlines" in said_fleet
          and "uhura  (mark  )" in said_fleet and "Fixing 5 bridge faults" in said_fleet
          and "scott  (sherry)" in said_fleet and "Verifying river boats" in said_fleet
          and "codex  (sherry)" in said_fleet and "fob-utility-vehicle-1" in said_fleet
          and "gemini (sherry)" in said_fleet and "fob-perimeter-kit-1" in said_fleet
          and "should not stick" not in said_fleet,
          "status shows live fleet across all three machines and lanes, with rollback intact", said_fleet)


def _writable(func, path, _why):
    os.chmod(path, stat.S_IWRITE)
    func(path)


def main():
    try:
        setup()
        sys.path.insert(0, HERE)
        import board
        tests(board)
    except Exception as e:
        check(False, "ran to its end: %s: %s" % (type(e).__name__, e))
    finally:
        shutil.rmtree(WORK, onerror=_writable)
    print("BOARD: %s" % ("PASS (%d checks)" % total if failed == 0 else "FAIL (%d of %d)" % (failed, total)))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
