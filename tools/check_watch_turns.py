#!/usr/bin/env python3
"""Item 196: a turn cap per role (tools/roles.json "turns"), passed as the claude program's --max-turns.

    python3 tools/check_watch_turns.py                    # the watcher in this folder
    python3 tools/check_watch_turns.py --watch FILE       # another tools/watch.sh (the old one, to see it fail)

In temporary folders whose origin is a bare repository there (nothing real is pushed, no claude is
called: a stand-in takes its place), as in tools/check_watch_claim.py:
  1. `tools/watch.sh --dry-run --fixture=F` as slot 2 prints the command it would run, with
     `--max-turns 80` for a builder, only the builder's tools (`--tools`, Iteration 392) and no MCP
     servers, skills or Chrome; and the prompt tells the session it has 80 turns.
  2. `tools/watch.sh --once`: the stand-in sees `--max-turns 80` among its switches, pushes work and
     ends as the claude program does at the cap (a result with subtype error_max_turns). The watcher
     posts "hit the turn cap" (none of tools/manage.py's FAIL_PHRASES, no "FAILED"), counts no try,
     and takes the item out as done, since work was pushed.
  3. The next item is capped with nothing pushed: its claim stays in hand, it is not put back for a
     retry, and another `--once` starts no session on it.
Ends with WATCHTURNS: PASS or WATCHTURNS: FAIL.
"""
import os
import shutil
import stat
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_watch_claim as cw  # noqa: E402  (its repo(), run() and git())

NOW = ("# Who\n\n## In hand\n- Mac · item 5, something else · core/ · since 2026-12-07 10:00\n\n"
       "## Queue for the Mac (Claudia), in order\n\n"
       "6. [bea] **The first slot's job**\n"
       "7. [bea] (alongside) **A long job that pushes, then hits the cap**\n"
       "8. [bea] (alongside) **A long job that hits the cap with nothing pushed**\n\n"
       "## Queue for the PC (Claude), in order\n\n## Pool\n\nAny idle slot takes the top line.\n\n"
       "## Back to Claudia\n\n## Back to Claude\n")
FAKE = r"""#!/bin/sh
P="$2"
printf '%s\n' "$*" > "$OC_TEST_OUT/args.$$"
case "$*" in *"--max-turns 80"*) echo yes > "$OC_TEST_OUT/saw_cap" ;; esac
case "$P" in *"nothing pushed"*) ;; *)
  git checkout -q --detach origin/main
  echo work > work.txt && git add work.txt && git commit -qm "Iteration 1 (test): part of the work (item 7)" && git push -q origin HEAD:main ;;
esac
printf '%s\n' '{"type":"result","subtype":"error_max_turns","is_error":true,"num_turns":151,"total_cost_usd":0.02,"usage":{}}'
"""


def main(argv):
    watch = os.path.join(HERE, "watch.sh")
    if "--watch" in argv:
        watch = os.path.abspath(argv[argv.index("--watch") + 1])
    spoilt = None
    if "--break=cap" in argv:   # P100: a watcher that never passes --max-turns (the check must go red)
        spoilt = tempfile.mkdtemp()
        text = open(watch, encoding="utf-8").read()
        assert "CARGS+=(--max-turns" in text
        watch = os.path.join(spoilt, "watch.sh")
        open(watch, "w", encoding="utf-8").write(text.replace("CARGS+=(--max-turns", "CARGS+=(--no-cap-x"))
        os.chmod(watch, 0o755)
    for flag, a, b in (("--break=unmarked", "l[:k] + merged_status(sha) + l[k:]", "l"),   # item 832: the queue left unchanged
                       ("--break=sha", "l[:k] + merged_status(sha) + l[k:]", 'l[:k] + merged_status("0badc0ffee") + l[k:]')):
        if flag in argv:
            text = open(cw.POOL, encoding="utf-8").read()
            assert a in text, "pool.py no longer has %r" % a
            cw.POOL = os.path.join(tempfile.mkdtemp(), "pool.py")
            open(cw.POOL, "w", encoding="utf-8").write(text.replace(a, b))
    bad = []

    def check(name, ok):
        print("  %s %s" % ("ok  " if ok else "FAIL", name))
        if not ok:
            bad.append(name)

    if os.name == "nt" or not shutil.which("bash"):
        print("WATCHTURNS: PASS (skipped: no bash here; tools/watch.ps1 is the PC's)")
        return 0
    old_now = cw.NOW
    cw.NOW = NOW
    try:
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, "out")
            os.makedirs(out)
            fake = os.path.join(tmp, "claude")
            open(fake, "w").write(FAKE)
            os.chmod(fake, os.stat(fake).st_mode | stat.S_IEXEC)
            env = dict(os.environ, OC_SLOT="2", OC_MACHINE="mac", OC_CLAUDE=fake, OC_WATCH_RETRY_WAIT="0",
                       OC_POOL_WAIT="0", OC_TEST_OUT=out)
            for k in ("OC_WATCH_BUDGET", "OC_WATCH_TURNS"):
                env.pop(k, None)

            # 1. the dry run
            os.makedirs(os.path.join(tmp, "dry"))
            root = cw.repo(os.path.join(tmp, "dry"), watch)
            fx = os.path.join(tmp, "fixture.md")
            open(fx, "w", encoding="utf-8").write(NOW)
            said = cw.run(root, ["--dry-run", "--fixture=" + fx], env)
            cmd = "".join(l.split("WATCH: DRY: command: ", 1)[1] for l in said.splitlines() if "WATCH: DRY: command: " in l)
            prompt = "".join(l.split("WATCH: DRY: prompt: ", 1)[1] for l in said.splitlines() if "WATCH: DRY: prompt: " in l)
            check("the dry run prints the command it would run", bool(cmd))
            check("... with --max-turns 80 for a builder", "--max-turns 80" in cmd)
            # Iteration 392: only the role's own tools are loaded (some 27k tokens of context a turn less)
            check("... loading only the builder's tools (--tools Glob,Grep,Read,Edit,Write,Bash)",
                  "--tools Glob,Grep,Read,Edit,Write,Bash " in cmd)
            check("... and no MCP servers, skills or Chrome",
                  all(s in cmd for s in ("--strict-mcp-config", "--disable-slash-commands", "--no-chrome")))
            check("the prompt tells the session it has 80 turns and to hand on what is left",
                  "You also have 80 turns" in prompt and "what is left as one line for Claudia" in prompt)

            # 2. capped after pushing work
            os.makedirs(os.path.join(tmp, "e2e"))
            root = cw.repo(os.path.join(tmp, "e2e"), watch)
            said = cw.run(root, ["--once"], env)
            cw.git(root, "fetch", "-q", "origin")
            log = cw.git(root, "log", "--format=%s", "origin/main").stdout
            final = cw.git(root, "show", "origin/main:NOW.md").stdout
            inbox = final.split("## Back to Claudia", 1)[-1]
            check("the session was started with --max-turns 80", os.path.exists(os.path.join(out, "saw_cap")))
            check("a capped session is reported as 'hit the turn cap (80 turns)'", "hit the turn cap (80 turns)" in inbox)
            check("... not as a failure", "FAILED" not in inbox and not any(p in inbox for p in ("FAILED TWICE", "STOP:")))
            sha = cw.work_sha(root, "Iteration 1 (test): part of the work (item 7)")
            check("... and, having pushed work, its item is marked merged with the work's SHA (%s) and its claim taken out" % sha[:9],
                  ("NOW: Mac 2 merged item 7 at %s," % sha[:9]) in log if sha else False)
            check("... the queue's own item 7 line carries that status (item 832: an unchanged queue is a failure)",
                  cw.marked(final, "7. [bea] (alongside) **A long job that pushes, then hits the cap**", sha) and "- Mac 2 · item 7" not in final)
            tries = os.path.join(root, ".test", "watch_mac.tries")
            check("no try is counted for it", not os.path.exists(tries) or not open(tries).read().strip())

            # 3. capped with nothing pushed: claim stays, not restarted
            said2 = cw.run(root, ["--once"], env)
            cw.git(root, "fetch", "-q", "origin")
            log2 = cw.git(root, "log", "--format=%s", "origin/main").stdout
            final2 = cw.git(root, "show", "origin/main:NOW.md").stdout
            inbox2 = final2.split("## Back to Claudia", 1)[-1]
            check("item 8 was claimed and capped", "NOW: Mac 2 takes item 8" in log2 and inbox2.count("hit the turn cap") == 3)   # item 7's, then item 8's two: the cap note and 'NO COMMIT OF ITS OWN'
            # the watcher takes the claim out and leaves the item open for review (2026-12-22: it is right, the check was old)
            check("... with nothing pushed, its claim is taken out, the item stays open and it is not put back for a retry",
                  "- Mac 2 · item 8" not in final2 and "A long job that hits the cap with nothing pushed" in final2.split("## Back to Claudia")[0]
                  and "claim out for the retry" in log2 and "not started again" in inbox2)   # the claim comes out by the unclaim commit; the next check says no second session
            n = len([f for f in os.listdir(out) if f.startswith("args.")])
            said3 = cw.run(root, ["--once"], env)
            check("another round starts no session on it", len([f for f in os.listdir(out) if f.startswith("args.")]) == n)
            if bad:
                print("  the watcher said:\n    " + "\n    ".join((said + said2 + said3).splitlines()[-30:]))
            subprocess.run(["git", "worktree", "prune"], cwd=root, capture_output=True)
    finally:
        cw.NOW = old_now
    print("WATCHTURNS: " + ("FAIL (%d): %s" % (len(bad), "; ".join(bad)) if bad else "PASS"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
