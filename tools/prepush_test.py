#!/usr/bin/env python3
"""The push guard's queue and version checks, run end to end (step 2d's mend, Windows 615; Codex's verification of
2026-12-21 08:38: the hook checked only each pushed tip, and skipped a commit's missing file without a word).

In a temporary clone of this repository, pushing to a temporary bare copy of it (nothing leaves the machine), with
tools/hooks/pre-push as this folder has it (or the copy --hook names) and this folder's prepush_checks.py, queue_lint.py,
pool.py, version_check.py and wall_guard.py:
  W. a clean commit pushed to main from a folder of nobody's and from uhura's: refused; from scott's: pushed;
  G. scott's folder pushing main with a change to .claude/settings.json, docs/org/who.md, CLAUDE.md and AGENTS.md: refused, each named;
  A. two commits, the first giving item 714 to a second job in NOW.md, the second taking it out again: refused;
  B. a commit with no NOW.md: refused;
  P. a commit with no staging/PLAYTEST.md, which its NOW.md names: refused;
  U. a clean commit pushed to a branch that holds a commit this clone has not fetched: refused, with one plain line that
     says to fetch and no Python traceback;
  C. one clean commit: pushed;           D. five clean commits: pushed;
  E. one clean commit to a branch new to the remote (its old sha all zeros): pushed, one commit checked, not the
     history before step 2d (Gemini, 2026-12-21 08:41);
  N. the same commit to a new branch with no issue in its name: refused, with the form to use (walaby, 2026-12-28, NAM-41).
The checks the push runs only when it changes what they guard (Windows 770, Emmett's ruling):
  TA. a commit adding a tool under tools/ that no document names: refused by tools/check_contributing.py, in one line;
  TS. a commit adding a sound under mods/base/sounds/ with no credit: refused by tools/sound_files.py, in one line;
  TD. a commit changing only DEVLOG.md: pushed, both checks said to be skipped, in under half the time of TM's push,
      which runs them (DEVLOG_ONLY_SHARE);
  TM. a merge in the range: both checks said to run, and pass; pushed.
C's, D's, TD's and TM's push times are printed. Ends PREPUSH_RANGE: PASS or FAIL.

  python tools/prepush_test.py                    the hook as it is here
  python tools/prepush_test.py --hook OLD_HOOK    another copy (7e2551c40's lets A and B through, so this FAILs)
  python tools/prepush_test.py --checks OLD_PY    another tools/prepush_checks.py (fd0714dd6's lets TA and TS through
                                                  and says nothing of TD's and TM's checks, so this FAILs)

Needs git and a POSIX sh (Git for Windows' on the PC). Takes about a minute, most of it the clone."""
import os, re, shutil, subprocess, sys, tempfile, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# TD's whole push must take under this share of TM's, which runs both checks, timed in the same run, so a machine
# busy with other work slows both alike (a fixed 6 s failed once at 7.9 s while a teammate's game ran on the PC)
DEVLOG_ONLY_SHARE = 0.5


def git(d, *a, check=True):
    r = subprocess.run(["git", *(["--git-dir=" + d] if d.endswith(".git") else ["-C", d]), *a], capture_output=True, text=True, encoding="utf-8", errors="replace")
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
    checks = os.path.join(ROOT, "tools", "prepush_checks.py")
    if "--checks" in argv:
        checks = os.path.abspath(argv[argv.index("--checks") + 1])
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
        for ref in ("test-a", "test-b", "test-p", "test-ta", "test-ts", "test-td", "test-tm"):   # each refused case pushes onto a ref of its own at the base, so one let through never becomes the next one's base
            git(remote, "update-ref", "refs/heads/" + ref, base)
        email = git(ROOT, "config", "--local", "user.email", check=False).stdout.strip()
        git(w, "config", "user.name", "namelesswalaby")
        if email:
            git(w, "config", "user.email", email)
        git(w, "config", "core.hooksPath", "tools/hooks")
        # the hook and the tools under test, as this folder has them (left uncommitted in the clone)
        shutil.copyfile(hook, os.path.join(w, "tools", "hooks", "pre-push"))
        for f in ("prepush_checks.py", "queue_lint.py", "pool.py", "version_check.py", "wall_guard.py"):
            shutil.copyfile(os.path.join(ROOT, "tools", f), os.path.join(w, "tools", f))
        shutil.copyfile(checks, os.path.join(w, "tools", "prepush_checks.py"))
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

        # W: only Mr. Scott's folder pushes main (tools/wall_guard.py). G: the folder .claude/ and the crew page are locked files
        def to_main(who):
            git(w, "config", "opencity.post", who)
            return git(w, "push", "origin", "HEAD:refs/heads/main", check=False)
        commit_file(w, "prepush_note.txt", "W\n", "test W: a clean commit")
        for who in ("", "uhura"):
            r = to_main(who)
            if r.returncode == 0 or "only Mr. Scott's folder pushes main" not in r.stderr:
                bad.append("W: main pushed, or refused for something else, from %s: %s" % (who or "no post", r.stderr.strip()[-300:]))
        r = to_main("scott")
        if r.returncode:
            bad.append("W: scott's folder cannot push main: %s" % r.stderr.strip()[-300:])
        for f in (".claude/settings.json", "docs/org/who.md", "CLAUDE.md", "AGENTS.md"):
            os.makedirs(os.path.dirname(os.path.join(w, f)) or w, exist_ok=True)
            with open(os.path.join(w, f), "w", encoding="utf-8") as fh:
                fh.write("{}\n")
            git(w, "add", "--sparse", "--", f)
        git(w, "commit", "-q", "-m", "test G: locked files")
        r = to_main("scott")
        if r.returncode == 0 or not all("%s is a locked gate file" % f in r.stderr for f in (".claude/settings.json", "docs/org/who.md", "CLAUDE.md", "AGENTS.md")):
            bad.append("G: a change to locked files reached main, or was not named: %s" % r.stderr.strip()[-300:])
        git(remote, "update-ref", "refs/heads/main", base)
        git(w, "fetch", "-q", "origin")
        git(w, "checkout", "-q", "-B", "work", base)

        times = {}

        def refused_by(case, ref, check, word):
            ok, _, err = push(w, ref)
            line = [x for x in err.splitlines() if x.startswith("PREPUSH_CHECKS: FAIL, the push is refused:") and "(%s," % check in x]
            if ok:
                bad.append("%s: pushed, though %s should refuse it" % (case, check))
            elif len(line) != 1 or word not in line[0]:
                bad.append("%s: refused, but not in one line from %s naming %s: %s" % (case, check, word, err.strip()[-400:]))
            else:
                print("PREPUSH_RANGE: %s refused as it should be: %s" % (case, line[0]))
            git(w, "checkout", "-q", "-B", "work", base)

        # TA: a new tool that no document names
        commit_file(w, "tools/prepush_made_up_tool.py", "print('a tool made up for the test')\n", "test TA: a tool the catalog does not name")
        refused_by("TA", "test-ta", "check_contributing", "prepush_made_up_tool.py")

        # TS: a new sound with no credit (outside the clone's sparse checkout, so added with --sparse)
        snd = "mods/base/sounds/prepush_made_up.wav"
        os.makedirs(os.path.join(w, os.path.dirname(snd)), exist_ok=True)
        with open(os.path.join(w, snd), "wb") as f:
            f.write(b"RIFF\x24\x00\x00\x00WAVE")
        git(w, "add", "--sparse", "--", snd)
        git(w, "commit", "-q", "-m", "test TS: a sound nobody credits")
        refused_by("TS", "test-ts", "sound_files", "prepush_made_up.wav")

        # TD: DEVLOG.md alone: neither check runs
        with open(os.path.join(w, "DEVLOG.md"), "a", encoding="utf-8", newline="") as f:
            f.write("\nA line added by tools/prepush_test.py.\n")
        git(w, "add", "--", "DEVLOG.md")
        git(w, "commit", "-q", "-m", "test TD: DEVLOG.md alone", "--", "DEVLOG.md")   # never -a: the tools under test sit uncommitted
        ok, times["TD"], err = push(w, "test-td")
        if not ok:
            bad.append("TD: a push of DEVLOG.md alone was refused: %s" % err.strip()[-300:])
        for n in ("check_contributing", "sound_files"):
            if "PREPUSH_CHECKS: %s skipped" % n not in err:
                bad.append("TD: a push of DEVLOG.md alone does not say %s was skipped: %s" % (n, err.strip()[-300:]))
        for x in err.splitlines():
            if x.startswith(("PREPUSH_CHECKS: check_contributing", "PREPUSH_CHECKS: sound_files")):
                print("PREPUSH_RANGE: TD says: " + x)
        git(w, "checkout", "-q", "-B", "work", base)

        # TM: a merge in the range: both checks run (when in doubt, check), and pass
        git(w, "checkout", "-q", "-B", "side", base)
        commit_file(w, "prepush_side.txt", "side\n", "test TM1: a side commit")
        git(w, "checkout", "-q", "-B", "work", base)
        commit_file(w, "prepush_note.txt", "M\n", "test TM2: a commit on the line")
        git(w, "merge", "-q", "--no-ff", "-m", "test TM3: a merge", "side")
        ok, times["TM"], err = push(w, "test-tm")
        if not ok:
            bad.append("TM: a clean merge was refused: %s" % err.strip()[-300:])
        for x in err.splitlines():
            if x.startswith(("PREPUSH_CHECKS: check_contributing", "PREPUSH_CHECKS: sound_files", "PREPUSH_CHECKS: the tip")):
                print("PREPUSH_RANGE: TM says: " + x)
        for n in ("check_contributing", "sound_files"):
            if "PREPUSH_CHECKS: %s runs: a merge in the range" % n not in err or not re.search(r"PREPUSH_CHECKS: %s on \w+: PASS" % n, err):
                bad.append("TM: a merge in the range did not run %s and pass it: %s" % (n, err.strip()[-300:]))
        if times["TD"] >= DEVLOG_ONLY_SHARE * times["TM"]:
            bad.append("TD: a push of DEVLOG.md alone took %.1f s, not under %.0f%% of the merge's %.1f s with both checks"
                       % (times["TD"], 100 * DEVLOG_ONLY_SHARE, times["TM"]))
        git(w, "checkout", "-q", "-B", "work", base)

        # C and D: clean pushes, one commit then five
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
        if ok or "not named for its Linear issue. Name it nam-<id>/<slug>" not in err:
            bad.append("N: a new branch with no issue in its name was pushed, or refused for something else: %s" % err.strip()[-300:])
        ok, _, err = push(w, "nam-1/prepush-new-branch")
        if not ok:
            bad.append("E: a clean commit to a new branch was refused: %s" % err.strip()[-300:])
        elif "PREPUSH_CHECKS: PASS (1 commit(s))" not in err and "prepush_checks.py" in open(os.path.join(w, "tools", "hooks", "pre-push"), encoding="utf-8").read():
            bad.append("E: a new branch's push checked other than its one new commit: %s" % err.strip()[-200:])
        print("PREPUSH_RANGE: times: 1 commit %.1f s, 5 commits %.1f s, DEVLOG.md alone %.1f s, a merge (both checks) %.1f s "
              "(the whole hook, privacy and launcher checks included)"
              % (times.get("C", 0), times.get("D", 0), times.get("TD", 0), times.get("TM", 0)))
    finally:
        shutil.rmtree(d, ignore_errors=True)
    for b in bad:
        print("FAIL:", b)
    print("PREPUSH_RANGE: " + ("FAIL (%d)" % len(bad) if bad else "PASS"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
