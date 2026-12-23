#!/usr/bin/env python3
"""The push guard's queue and version checks, run end to end (step 2d's mend, Windows 615; Codex's verification of
2026-12-21 08:38: the hook checked only each pushed tip, and skipped a commit's missing file without a word).

In a temporary clone of this repository, pushing to a temporary bare copy of it (nothing leaves the machine), with
tools/hooks/pre-push as this folder has it (or the copy --hook names) and this folder's prepush_checks.py, queue_lint.py,
pool.py and version_check.py:
  A. two commits, the first giving item 714 to a second job in NOW.md, the second taking it out again: refused;
  B. a commit with no NOW.md: refused;
  P. a commit with no staging/PLAYTEST.md, which its NOW.md names: refused;
  U. a clean commit pushed to a branch that holds a commit this clone has not fetched: refused, with one plain line that
     says to fetch and no Python traceback;
  C. one clean commit: pushed;           D. five clean commits: pushed;
  E. one clean commit to a branch new to the remote (its old sha all zeros): pushed, one commit checked, not the
     history before step 2d (Gemini, 2026-12-21 08:41).
C's and D's push times are printed. Ends PREPUSH_RANGE: PASS or FAIL.

  python tools/prepush_test.py                    the hook as it is here
  python tools/prepush_test.py --hook OLD_HOOK    another copy (7e2551c40's lets A and B through, so this FAILs)

Needs git and a POSIX sh (Git for Windows' on the PC). Takes about a minute, most of it the clone."""
import os, shutil, subprocess, sys, tempfile, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def git(d, *a, check=True):
    r = subprocess.run(["git", "-C", d, *a], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if check and r.returncode:
        raise RuntimeError("git %s: %s" % (" ".join(a), r.stderr.strip()))
    return r


def commit_file(w, name, text, msg):
    with open(os.path.join(w, name), "w", encoding="utf-8", newline="") as f:
        f.write(text)
    git(w, "add", "--", name)
    git(w, "commit", "-q", "-m", msg, "--", name)


def push(w, ref):
    t = time.time()
    r = git(w, "push", "origin", "HEAD:refs/heads/" + ref, check=False)
    return r.returncode == 0, time.time() - t, r.stderr


def main(argv):
    hook = os.path.join(ROOT, "tools", "hooks", "pre-push")
    if "--hook" in argv:
        hook = os.path.abspath(argv[argv.index("--hook") + 1])
    d = tempfile.mkdtemp(prefix="prepush_")
    bad = []
    try:
        remote, w = os.path.join(d, "remote.git"), os.path.join(d, "work")
        git(d, "clone", "-q", "--bare", "--shared", ROOT, remote)
        # its main is the commit this folder is on: a clone's own "main" branch can be weeks behind (a worktree's never moves)
        git(remote, "update-ref", "refs/heads/main", git(ROOT, "rev-parse", "HEAD").stdout.strip())
        git(d, "clone", "-q", "--shared", "--no-checkout", remote, w)
        git(w, "sparse-checkout", "set", "tools", "launcher", "staging")
        git(w, "checkout", "-q", "-B", "work", "origin/main")
        base = git(w, "rev-parse", "HEAD").stdout.strip()
        for ref in ("test-a", "test-b", "test-p"):   # each refused case pushes onto a ref of its own at the base, so one let through never becomes the next one's base
            git(remote, "update-ref", "refs/heads/" + ref, base)
        email = git(ROOT, "config", "--local", "user.email", check=False).stdout.strip()
        git(w, "config", "user.name", "namelesswalaby")
        if email:
            git(w, "config", "user.email", email)
        git(w, "config", "core.hooksPath", "tools/hooks")
        # the hook and the tools under test, as this folder has them (left uncommitted in the clone)
        shutil.copyfile(hook, os.path.join(w, "tools", "hooks", "pre-push"))
        for f in ("prepush_checks.py", "queue_lint.py", "pool.py", "version_check.py"):
            shutil.copyfile(os.path.join(ROOT, "tools", f), os.path.join(w, "tools", f))
        now = git(w, "show", "origin/main:NOW.md").stdout
        head = "## Queue for the PC (Claude), in order\n"
        if head not in now:
            raise RuntimeError("NOW.md has no PC queue heading")

        # A: a duplicate 714 in the first commit, fixed only at the tip
        commit_file(w, "NOW.md", now.replace(head, head + "\n714. [sonnet low] **A job made up for this test**\n714. [sonnet low] **A second job under the same number**\n", 1), "test A1: 714 twice")
        commit_file(w, "NOW.md", now, "test A2: 714 once again")
        ok, _, err = push(w, "test-a")
        if ok:
            bad.append("A: a range whose first commit gives 714 to two jobs was pushed")
        elif "appears twice" not in err:
            bad.append("A: refused, but not for the duplicate 714: %s" % err.strip()[-300:])

        # B: a commit with no NOW.md
        git(w, "checkout", "-q", "-B", "work", base)
        git(w, "rm", "-q", "NOW.md")
        git(w, "commit", "-q", "-m", "test B: NOW.md gone")
        ok, _, err = push(w, "test-b")
        if ok:
            bad.append("B: a commit with no NOW.md was pushed")
        elif "has no NOW.md" not in err:
            bad.append("B: refused, but not naming the missing NOW.md: %s" % err.strip()[-300:])
        git(w, "checkout", "-q", "-B", "work", base)   # NOW.md back; the uncommitted hook and tools stay

        # P: a commit with no staging/PLAYTEST.md, though its NOW.md names it
        git(w, "rm", "-q", "staging/PLAYTEST.md")
        git(w, "commit", "-q", "-m", "test P: the play list gone")
        ok, _, err = push(w, "test-p")
        if ok:
            bad.append("P: a commit with no staging/PLAYTEST.md, which its NOW.md names, was pushed")
        elif "has no staging/PLAYTEST.md" not in err:
            bad.append("P: refused, but not naming the missing staging/PLAYTEST.md: %s" % err.strip()[-300:])
        git(w, "checkout", "-q", "-B", "work", base)

        # U: the branch pushed to holds a commit this clone has never had (a bare copy of its own, whose objects the work clone cannot see)
        other = os.path.join(d, "other.git")
        git(d, "clone", "-q", "--bare", "--shared", ROOT, other)
        who = ["-c", "user.name=namelesswalaby", "-c", "user.email=" + (email or "test@example.invalid")]
        far = git(other, *who, "commit-tree", base + "^{tree}", "-p", base, "-m", "test U: someone else's commit").stdout.strip()
        git(other, "update-ref", "refs/heads/test-u", far)
        commit_file(w, "prepush_note.txt", "U\n", "test U: a clean commit")
        r = git(w, "push", other, "HEAD:refs/heads/test-u", check=False)
        if r.returncode == 0 or git(other, "rev-parse", "refs/heads/test-u").stdout.strip() != far:
            bad.append("U: a push over a commit this clone has not fetched went through")
        if "Traceback" in r.stderr:
            bad.append("U: refused, but with a Python traceback: %s" % r.stderr.strip()[-200:])
        if len([x for x in r.stderr.splitlines() if "refused" in x and "git fetch" in x]) != 1:
            bad.append("U: refused, but with no plain line that says to fetch: %s" % r.stderr.strip()[-200:])
        # (git turns that push back by itself, and another guard may speak first, so the tool's own answer is asked for too)
        line = "HEAD %s refs/heads/test-u %s\n" % (git(w, "rev-parse", "HEAD").stdout.strip(), far)
        r = subprocess.run([sys.executable, os.path.join(w, "tools", "prepush_checks.py"), "hook"], input=line, capture_output=True, text=True)
        if r.returncode != 1 or "Traceback" in r.stderr or not (r.stderr.startswith("PREPUSH_CHECKS: FAIL") and "git fetch" in r.stderr):
            bad.append("U: tools/prepush_checks.py does not refuse in a plain line what it could not compare: %s" % r.stderr.strip()[-200:])
        git(w, "checkout", "-q", "-B", "work", base)

        # C and D: clean pushes, one commit then five
        times = {}
        for name, n in (("C", 1), ("D", 5)):
            for i in range(n):
                commit_file(w, "prepush_note.txt", "%s %d\n" % (name, i), "test %s%d: a clean commit" % (name, i + 1))
            ok, secs, err = push(w, "main")
            times[name] = secs
            if not ok:
                bad.append("%s: a clean push of %d commit(s) was refused: %s" % (name, n, err.strip()[-300:]))
            git(w, "fetch", "-q", "origin")
        # E: a branch new to the remote: one commit checked, not the history under it
        commit_file(w, "prepush_note.txt", "E\n", "test E: a clean commit on a new branch")
        ok, _, err = push(w, "prepush-new-branch")
        if not ok:
            bad.append("E: a clean commit to a new branch was refused: %s" % err.strip()[-300:])
        elif "PREPUSH_CHECKS: PASS (1 commit(s))" not in err and "prepush_checks.py" in open(os.path.join(w, "tools", "hooks", "pre-push"), encoding="utf-8").read():
            bad.append("E: a new branch's push checked other than its one new commit: %s" % err.strip()[-200:])
        print("PREPUSH_RANGE: times: 1 commit %.1f s, 5 commits %.1f s (the whole hook, privacy and launcher checks included)"
              % (times.get("C", 0), times.get("D", 0)))
    finally:
        shutil.rmtree(d, ignore_errors=True)
    for b in bad:
        print("FAIL:", b)
    print("PREPUSH_RANGE: " + ("FAIL (%d)" % len(bad) if bad else "PASS"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
