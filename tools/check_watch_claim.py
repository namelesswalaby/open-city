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
     and the claim out of NOW.md together, and the note reaches "Back to Claudia". A second item
     whose stand-in fails loses its claim (for the retry) and keeps its queue line.
Ends with WATCHCLAIM: PASS or WATCHCLAIM: FAIL.
"""
import os
import shutil
import stat
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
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
case "$P" in *"A job that fails"*) echo '{"type":"result","is_error":true,"result":"broke"}'; exit 1 ;; esac
git fetch -q origin && git show origin/main:NOW.md | grep -q '^- Mac 2 · item 7:' && echo yes > "$OC_TEST_OUT/claimed_before"
git checkout -q --detach origin/main
echo work > work.txt && git add work.txt && git commit -qm "Iteration 1 (test): the work" && git push -q origin HEAD:main
printf '%s\n' '{"type":"result","is_error":false,"result":"did the job\nnote for Claudia: all good","num_turns":3,"total_cost_usd":0.01,"usage":{}}'
"""


def git(d, *a):
    return subprocess.run(["git"] + list(a), cwd=d, capture_output=True, text=True)


def repo(tmp, watch):
    origin, root = os.path.join(tmp, "origin.git"), os.path.join(tmp, "root")
    git(tmp, "init", "-q", "--bare", "-b", "main", origin)
    git(tmp, "clone", "-q", origin, root)
    git(root, "config", "user.email", "watch@test"), git(root, "config", "user.name", "watch")
    os.makedirs(os.path.join(root, "tools"))
    for f in ("pool.py", "watch_role.py", "manage.py", "roles.json", "queue_lint.py", "privacy.py"):
        if os.path.exists(os.path.join(HERE, f)):
            shutil.copy(os.path.join(HERE, f), os.path.join(root, "tools", f))
    shutil.copy(watch, os.path.join(root, "tools", "watch.sh"))
    open(os.path.join(root, "NOW.md"), "w", encoding="utf-8").write(NOW)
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


def main(argv):
    watch = os.path.join(HERE, "watch.sh")
    if "--watch" in argv:
        watch = os.path.abspath(argv[argv.index("--watch") + 1])
    bad = []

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
        fin = [s for s in log if s.startswith("NOW: Mac 2 finished item 7")]
        check("after the session's push, one watcher commit takes the item and the claim out (%s)" % (fin[:1] or "none"),
              len(fin) == 1 and "claim and item" in fin[0]
              and log.index(fin[0]) > log.index("Iteration 1 (test): the work") if fin and "Iteration 1 (test): the work" in log else False)
        check("... and neither is left in NOW.md", "A job for the second slot" not in final.split("## Back to Claudia")[0]
              and "- Mac 2 · item 7" not in final)
        check("the other lines are untouched", "6. [bea] **The first slot's job**" in final and "- Mac · item 5, something else" in final
              and "8. [bea] (alongside) **A job that fails**" in final)
        check("the session's last line reaches Back to Claudia", "its note: note for Claudia: all good" in final)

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
        if bad:
            print("  the watcher said:\n    " + "\n    ".join((said + said2).splitlines()[-25:]))
        subprocess.run(["git", "worktree", "prune"], cwd=root, capture_output=True)
    print("WATCHCLAIM: " + ("FAIL (%d): %s" % (len(bad), "; ".join(bad)) if bad else "PASS"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
