#!/usr/bin/env python3
"""The push guard's queue and version checks (tools/hooks/pre-push; step 2d, Windows 614, and its mend, Windows 615).

On every commit a push adds, oldest first, not only its tip and never the working folder (Codex's verification of
2026-12-21 08:38: the tip alone let a fault fixed later in the range through, and a commit's missing file was skipped):
  - tools/queue_lint.py's rules on its NOW.md (with its staging/PLAYTEST.md where NOW names it), and
  - tools/version_check.py's rule on its project.godot against its DEVLOG.md.
A commit without NOW.md, DEVLOG.md or project.godot is refused by name, and so is one whose NOW.md names
staging/PLAYTEST.md when the commit has no such file. A push onto a commit this clone has not fetched is refused in one
line that says to fetch: what it adds cannot be compared.

The range, for each line git gives the hook (`<local ref> <local sha> <remote ref> <remote sha>`; Gemini, 2026-12-21
08:41): old..new when the remote's old sha is not all zeros; `git rev-list new --not --remotes` when it is (a branch new
to the remote), so such a push never walks the history before step 2d. A deletion adds none.
One git process reads every file (`git cat-file --batch`), and a commit whose four files are the same blobs as one
already checked is not checked again, so a long range costs little more than one commit.

  python tools/prepush_checks.py hook < pre-push lines     what the hook runs; exit 1 refuses the push
  python tools/prepush_checks.py SHA ...                   the same checks on the commits named (default HEAD)
Ends PREPUSH_CHECKS: PASS (n commits) or FAIL, on stderr. tools/prepush_test.py runs the hook end to end."""
import os, re, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import queue_lint      # noqa: E402
import version_check   # noqa: E402

NEEDED = ("NOW.md", "DEVLOG.md", "project.godot")
PLAYTEST = queue_lint.PLAYTEST


def git(*a):
    return subprocess.check_output(["git", "-C", ROOT, *a], stderr=subprocess.DEVNULL).decode("utf-8")


class Unfetched(Exception):
    """The branch pushed to holds a commit this clone does not have, so what the push adds cannot be worked out."""


def have(sha):
    return subprocess.run(["git", "-C", ROOT, "cat-file", "-e", sha + "^{commit}"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0


def commits_of(stdin):
    out = []
    for line in stdin.splitlines():
        p = line.split()
        if len(p) != 4 or set(p[1]) == {"0"}:
            continue                     # a deletion pushes no content
        if set(p[3]) != {"0"} and not have(p[3]):
            raise Unfetched("%s is at %s, which this clone has not fetched" % (p[2], p[3][:9]))
        rng = [p[1], "--not", "--remotes"] if set(p[3]) == {"0"} else [p[3] + ".." + p[1]]
        for c in git("rev-list", "--reverse", *rng).split():
            if c not in out:
                out.append(c)
    return out


class Blobs:
    """`git cat-file --batch`, one process: (object id, text) of rev:path, or (None, None) when the commit has no such file."""
    def __init__(self):
        self.p = subprocess.Popen(["git", "-C", ROOT, "cat-file", "--batch"], stdin=subprocess.PIPE, stdout=subprocess.PIPE)

    def get(self, name):
        self.p.stdin.write((name + "\n").encode("utf-8"))
        self.p.stdin.flush()
        head = self.p.stdout.readline().decode("utf-8").split()
        if len(head) < 3 or head[1] != "blob":
            return None, None            # "<name> missing"
        data = self.p.stdout.read(int(head[2]))
        self.p.stdout.read(1)            # the newline after each object
        return head[0], data.decode("utf-8")

    def close(self):
        self.p.stdin.close()
        self.p.wait()


def check(commits):
    """[(short sha, fault)] for the commits, in order."""
    bad, seen, blobs = [], set(), Blobs()
    tmp = tempfile.mkdtemp(prefix="prepush_")
    try:
        os.makedirs(os.path.join(tmp, "staging"))
        pt = os.path.join(tmp, PLAYTEST)
        for c in commits:
            short = c[:9]
            got = {f: blobs.get("%s:%s" % (c, f)) for f in NEEDED + (PLAYTEST,)}
            gone = [f for f in NEEDED if got[f][0] is None]
            for f in gone:
                bad.append((short, "has no %s" % f))
            if gone:
                continue
            key = tuple(got[f][0] for f in NEEDED + (PLAYTEST,))
            if key in seen:
                continue                 # the same four files as a commit already checked: the same answer
            seen.add(key)
            now = got["NOW.md"][1]
            if got[PLAYTEST][0] is None:
                if os.path.exists(pt):
                    os.remove(pt)
                if queue_lint.playtest_named(now):
                    bad.append((short, "has no %s, which its NOW.md names" % PLAYTEST))
            else:
                with open(pt, "w", encoding="utf-8", newline="") as f:
                    f.write(got[PLAYTEST][1])
            for b in queue_lint.lint(queue_lint.with_playtest(now, tmp))[0]:
                bad.append((short, "tools/queue_lint.py: " + b))
            m = re.search(r'^config/version="([^"]*)"', got["project.godot"][1], re.M)
            p = version_check.problem(m.group(1) if m else "", got["DEVLOG.md"][1])
            if p:
                bad.append((short, "tools/version_check.py: VERSION_634: FAIL " + p))
    finally:
        blobs.close()
        shutil.rmtree(tmp, ignore_errors=True)
    return bad


def main(argv):
    if argv[:1] == ["hook"]:
        try:
            commits = commits_of(sys.stdin.read())
        except Unfetched as e:           # nothing can be compared, so nothing is pushed
            print("PREPUSH_CHECKS: FAIL, the push is refused: %s. Run git fetch, rebase your work on it and push again." % e, file=sys.stderr)
            return 1
    else:
        commits = [git("rev-parse", a).strip() for a in (argv or ["HEAD"])]
    bad = check(commits)
    for short, what in bad:
        print("PREPUSH_CHECKS: commit %s: %s" % (short, what), file=sys.stderr)
    if bad:
        print("PREPUSH_CHECKS: FAIL, the push is refused. Mend it in an unpushed commit (or a rebase of your own unpushed "
              "work) and push again; never --no-verify.", file=sys.stderr)
        return 1
    print("PREPUSH_CHECKS: PASS (%d commit(s))" % len(commits), file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
