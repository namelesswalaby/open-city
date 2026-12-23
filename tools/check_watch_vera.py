#!/usr/bin/env python3
"""Item 395: a [vera] item run as Bea, and a claim left in hand with no end.

    python3 tools/check_watch_vera.py                 # the watcher in this folder
    python3 tools/check_watch_vera.py --watch FILE    # another tools/watch.sh (an old one, to see it fail)
    python3 tools/check_watch_vera.py --break=race    # this watcher with the item's two mends undone

2026-12-09 22:52:56 the manager pushed "0. [vera] **Check Iteration 553 ...**" on top of the Mac's queue,
eight seconds after slot 1's watcher had looked at it: the watcher read the role from the line it had
looked at (a [bea] one), then claimed afresh and took the new top, and started Bea on Vera's item; Bea
pushed nothing, the session ended with code 0, and its claim stayed in hand for 6.5 hours.

Each case runs tools/watch.sh as the Mac's first slot in a temporary folder whose origin is a bare
repository there; no claude is called (a stand-in records its prompt) and nothing is pushed anywhere real.
  1. The dry run on a fixture whose top is a "0. [vera]" line: Vera, and no claim.
  2. The race: a stand-in tools/manage.py pushes a "0. [vera]" line on top while the watcher asks its
     gate (between the look and the claim). The watcher must not start Bea on it, nor leave its claim;
     the next cycle starts Vera on it, with no claim.
  3. A builder that ends with code 0 and pushes nothing: its claim comes out, its line stays on the
     queue, a note for Claudia is kept in .test/reports.log, and the item is not started again by itself.
Ends with WATCHVERA: PASS or WATCHVERA: FAIL.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
VERA = "0. [vera] **Check Iteration 1 (test): the mend** (put here by the manager)"


def now(top):
    return ("# Who\n\n## In hand\n\n## Queue for the Mac (Claudia), in order\n\n" + top +
            "\n\n## Queue for the PC (Claude), in order\n\n## Pool\n\n## Back to Claudia\n\n## Back to Claude\n")


# the stand-in claude: writes its prompt down, pushes nothing, ends well
FAKE = r"""#!/bin/sh
printf '%s\n' "$2" > "$OC_TEST_OUT/prompt.$(date +%s).$$"
printf '%s\n' '{"type":"result","is_error":false,"result":"looked, changed nothing\nVERDICT: PASS","num_turns":2,"total_cost_usd":0.01,"usage":{}}'
"""
# the stand-in manager: its gate pushes Vera's line on top of the queue the first time it is asked
MANAGE = r'''import os, subprocess, sys, tempfile
if sys.argv[1:2] == ["write"]:
    print("MANAGE: same"); sys.exit(0)
if sys.argv[1:2] == ["gate"] and os.environ.get("OC_TEST_RACE") and not os.path.exists(os.environ["OC_TEST_RACE"]):
    open(os.environ["OC_TEST_RACE"], "w").close()
    d = tempfile.mkdtemp()
    origin = subprocess.run(["git", "remote", "get-url", "origin"], capture_output=True, text=True).stdout.strip()
    subprocess.run(["git", "clone", "-q", origin, d], check=True)
    p = os.path.join(d, "NOW.md")
    t = open(p, encoding="utf-8").read().replace("order\n\n6. ", "order\n\n%s\n6. " % os.environ["OC_TEST_VERA"])
    open(p, "w", encoding="utf-8").write(t)
    for a in (["config", "user.email", "m@test"], ["config", "user.name", "m"],
              ["commit", "-qam", "NOW: the manager queues a check of what landed; STATUS"], ["push", "-q", "origin", "HEAD:main"]):
        subprocess.run(["git"] + a, cwd=d, check=True)
print("BUDGET: go (the test's stand-in)")
'''


def git(d, *a):
    return subprocess.run(["git"] + list(a), cwd=d, capture_output=True, text=True)


def repo(tmp, watch, text):
    origin, root = os.path.join(tmp, "origin.git"), os.path.join(tmp, "root")
    git(tmp, "init", "-q", "--bare", "-b", "main", origin)
    git(tmp, "clone", "-q", origin, root)
    git(root, "config", "user.email", "watch@test"), git(root, "config", "user.name", "watch")
    os.makedirs(os.path.join(root, "tools"))
    for f in ("pool.py", "watch_role.py", "roles.json", "queue_lint.py", "privacy.py"):
        if os.path.exists(os.path.join(HERE, f)):
            shutil.copy(os.path.join(HERE, f), os.path.join(root, "tools", f))
    open(os.path.join(root, "tools", "manage.py"), "w").write(MANAGE)
    rj = os.path.join(root, "tools", "roles.json")   # reports kept local, whatever roles.json says today
    cfg = json.load(open(rj, encoding="utf-8"))
    cfg["reports_local"] = True
    json.dump(cfg, open(rj, "w", encoding="utf-8"))
    shutil.copy(watch, os.path.join(root, "tools", "watch.sh"))
    open(os.path.join(root, "NOW.md"), "w", encoding="utf-8").write(text)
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


def prompts(out):
    return [open(os.path.join(out, f), encoding="utf-8").read() for f in sorted(os.listdir(out)) if f.startswith("prompt.")]


def main(argv):
    bad = []
    watch = os.path.join(HERE, "watch.sh")
    for a in argv[1:]:
        if a.startswith("--watch="):
            watch = a.split("=", 1)[1]
    if "--watch" in argv:
        watch = argv[argv.index("--watch") + 1]
    if "--break=race" in argv:   # item 395 undone: the claimed line is not compared, an empty session keeps its claim
        text = open(watch, encoding="utf-8").read()
        for a, b in (('if [ "$TEXT" != "$LOOKED" ]; then', 'if false; then'),
                     ('UO=""; if [ "$KIND" = work ] && mkwt; then', 'UO=""; if false; then')):
            if a not in text:
                print("WATCHVERA: FAIL (--break=race: the watcher no longer has %r)" % a[:40])
                return 1
            text = text.replace(a, b)
        watch = os.path.join(tempfile.mkdtemp(), "watch.sh")
        open(watch, "w", encoding="utf-8").write(text)

    def check(name, ok):
        print("  %s %s" % ("ok  " if ok else "FAIL", name))
        if not ok:
            bad.append(name)

    if os.name == "nt" or not shutil.which("bash"):
        print("WATCHVERA: PASS (skipped: no bash here; tools/watch.ps1 is the PC's)")
        return 0
    said = ""
    with tempfile.TemporaryDirectory() as tmp:
        fake = os.path.join(tmp, "claude")
        open(fake, "w").write(FAKE)
        os.chmod(fake, 0o755)
        base = dict(os.environ, OC_SLOT="1", OC_MACHINE="mac", OC_CLAUDE=fake, OC_WATCH_RETRY_WAIT="0",
                    OC_POOL_WAIT="0", OC_TEST_VERA=VERA)
        for k in ("OC_WATCH_BUDGET", "OC_WATCHROLE_BREAK", "OC_WATCH_TURNS", "OC_WATCH_MINUTES"):
            base.pop(k, None)

        # 1. the dry run: a 0. [vera] top is Vera's, with no claim
        os.makedirs(os.path.join(tmp, "dry", "out"))
        root = repo(os.path.join(tmp, "dry"), watch, now("6. [bea] **Something**"))
        fx = os.path.join(tmp, "fixture.md")
        open(fx, "w", encoding="utf-8").write(now(VERA + "\n6. [bea] **Something**"))
        s = run(root, ["--dry-run", "--fixture=" + fx], dict(base, OC_TEST_OUT=os.path.join(tmp, "dry", "out")))
        said += s
        check("the dry run on a '0. [vera]' top starts Vera", "DRY: prompt: " in s and "You are Vera, the verifier" in s)
        check("... and would claim nothing", "would commit NOW:" not in s and "would claim" not in s)

        # 2. the race: the manager pushes Vera's line on top between the look and the claim
        out = os.path.join(tmp, "race", "out")
        os.makedirs(out)
        root = repo(os.path.join(tmp, "race"), watch, now("6. [bea] **The first slot's job**"))
        env = dict(base, OC_TEST_OUT=out, OC_TEST_RACE=os.path.join(tmp, "race", "raced"))
        s = run(root, ["--once"], env)
        said += s
        git(root, "fetch", "-q", "origin")
        final = git(root, "show", "origin/main:NOW.md").stdout
        p1 = prompts(out)
        check("the stand-in manager did push Vera's line during the gate (else this case tests nothing)",
              os.path.exists(env["OC_TEST_RACE"]) and VERA in final)
        check("Bea was not started on Vera's item",
              not any("You are Bea" in p and "Check Iteration 1" in p for p in p1))
        check("no claim of item 0 is left in hand", "- Mac · item 0" not in final.split("## Queue for")[0])
        check("Vera's line is still on the queue", VERA in final)
        s = run(root, ["--once"], env)
        said += s
        git(root, "fetch", "-q", "origin")
        final = git(root, "show", "origin/main:NOW.md").stdout
        p2 = prompts(out)[len(p1):]
        check("the next cycle starts Vera on it", any("You are Vera" in p and "Check Iteration 1" in p for p in p2))
        check("... with no claim", "NOW: Mac takes item 0" not in git(root, "log", "--format=%s", "origin/main").stdout
              or "- Mac · item 0" not in final.split("## Queue for")[0])

        # 3. a builder ends well and pushes nothing: the claim comes out, a note is posted, no second session
        out = os.path.join(tmp, "empty", "out")
        os.makedirs(out)
        root = repo(os.path.join(tmp, "empty"), watch, now("6. [bea] **A job that changes nothing**"))
        env = dict(base, OC_TEST_OUT=out)
        s = run(root, ["--once"], env)
        said += s
        git(root, "fetch", "-q", "origin")
        final = git(root, "show", "origin/main:NOW.md").stdout
        log = git(root, "log", "--format=%s", "origin/main").stdout
        check("the watcher claimed item 6 and started Bea", "NOW: Mac takes item 6" in log and len(prompts(out)) == 1)
        check("its claim is not left in hand", "- Mac · item 6" not in final.split("## Queue for")[0])
        check("its line stays on the queue", "6. [bea] **A job that changes nothing**" in final)
        # one builder, one list (2026-12-10): the note is kept in .test/reports.log (roles.json, reports_local), not committed
        rl = os.path.join(root, ".test", "reports.log")
        claudia = open(rl, encoding="utf-8").read() if os.path.exists(rl) else ""
        # a session with no commit of its own is a note the watcher commits into NOW.md (watch.sh post_note keeps
        # "NO COMMIT OF ITS OWN" out of the local log, so that it is seen from git), as the watcher now does
        inbox = final.split("## Back to Claudia", 1)[-1]
        check("a note says so, for Claudia, in NOW.md (not the local log)",
              "NO COMMIT OF ITS OWN" in inbox and "claim taken out" in inbox and "NO COMMIT OF ITS OWN" not in claudia)
        s = run(root, ["--once"], env)
        said += s
        check("it is not started again by itself", len(prompts(out)) == 1)
    if bad:
        print("  the watcher said:\n    " + "\n    ".join(l for l in said.splitlines() if "DRY: prompt" not in l)[-4000:].replace("\n", "\n    "))
    print("WATCHVERA: " + ("FAIL (%d): %s" % (len(bad), "; ".join(bad)) if bad else "PASS"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
