#!/usr/bin/env python3
"""A time written down is read from the clock, never made up (CLAUDE.md, "The DEVLOG").

  heading_time.py check <rev-range>   each DEVLOG heading a commit adds, `## Iteration N (YYYY-MM-DD HH:MM)`
                                      or `## Windows N (...)`, must not be later than the commit was made
                                      (one minute of grace). Prints a HEADING line a finding, exits 1 if any.
                                      Item 412 (2026-12-10): so must every time stamped with the commit's own
                                      date (`YYYY-MM-DD HH:MM`, `YYYY-MM-DD, HH:MM`, `YYYY-MM-DD at HH:MM`) in
                                      the lines it adds to NOW.md, DEVLOG.md or docs/, unless the same stamp
                                      was in those files before the commit (a copied queue line is not a time
                                      newly written). Prints a STAMP line a finding.
  heading_time.py hook                what tools/hooks/pre-push runs (git's pre-push lines on stdin). What git
                                      cannot read is refused, never passed
  heading_time.py selftest            ends HEADING_TIME: PASS or FAIL

Why (2026-12-06): Iterations 136, 138 and 146 were headed 6 to 8 minutes after their commits were made,
times nobody had read from a clock. Why the stamps too (2026-12-10): the 1500 commits before item 412
newly wrote 69 stamps in NOW.md, DEVLOG.md and docs/ later than their commits, many rounded to :00 or :05.
"""
import datetime as dt, os, re, subprocess, sys

HEAD = re.compile(r"^\+## ((?:Iteration|Windows) \d+) \((\d{4}-\d\d-\d\d \d\d:\d\d)\)")
STAMP = re.compile(r"(\d{4}-\d\d-\d\d)(?:,? (?:at )?)(\d\d:\d\d)")
PATHS = ["NOW.md", "DEVLOG.md", "docs/"]
GRACE = dt.timedelta(minutes=1)


class Unread(Exception):
    """git could not read what a push adds, so it was not checked: the push is refused, never passed."""


def git(*args, fine=(0,)):
    """git's answer. Any end but those in `fine` is Unread: an empty answer would read as "nothing to find"."""
    try:
        r = subprocess.run(["git"] + list(args), capture_output=True, text=True, encoding="utf-8", errors="replace")
    except OSError:
        raise Unread("git would not start")
    if r.returncode not in fine:
        raise Unread("git %s ended with %d" % (args[0], r.returncode))
    return r.stdout


def findings_in(diff, made):
    out = []
    for line in diff.splitlines():
        m = HEAD.match(line)
        if m:
            t = dt.datetime.strptime(m.group(2), "%Y-%m-%d %H:%M")
            if t > made + GRACE:
                out.append((m.group(1), m.group(2), made.strftime("%Y-%m-%d %H:%M")))
    return out


def stamps_in(diff, made, known):
    """Stamps on the commit's own day and later than it, in added lines, as (stamp, made). `known(stamp)` is
    True for a stamp the files held before the commit."""
    out = []
    for line in diff.splitlines():
        if not line.startswith("+") or line.startswith("+++"):
            continue
        for m in STAMP.finditer(line):
            try:
                t = dt.datetime.strptime(m.group(1) + " " + m.group(2), "%Y-%m-%d %H:%M")
            except ValueError:
                continue
            f = (m.group(0), made.strftime("%Y-%m-%d %H:%M"))
            if t.date() == made.date() and t > made + GRACE and f not in out and not known(m.group(0)):
                out.append(f)
    return out


def check(rng):
    """Findings as (kind, short hash, what, said, made)."""
    found = []
    for h in git("rev-list", *rng.split()).split():
        made = dt.datetime.fromtimestamp(int(git("show", "-s", "--format=%ct", h).strip()))
        diff = git("show", "--format=", "-U0", "--no-color", h, "--", "DEVLOG.md")
        heads = findings_in(diff, made)
        found += [("HEADING", h[:7]) + f for f in heads]
        said = set(f[1] for f in heads)   # a late heading is told once, as a heading
        diff = git("show", "--format=", "-U0", "--no-color", h, "--", *PATHS)
        parent = git("rev-parse", "-q", "--verify", h + "^", fine=(0, 1)).strip()      # (1: the first commit, which has none before it)

        def known(st, parent=parent):
            return bool(parent) and bool(git("grep", "-F", "-l", "-e", st, parent, "--", *PATHS, fine=(0, 1)).strip())      # (1: found nowhere)
        found += [("STAMP", h[:7], "a time", st, m) for st, m in stamps_in(diff, made, known) if st not in said]
    return found


def hook(stdin):
    found, unread = [], []
    for line in stdin.splitlines():
        p = line.split()
        if not p:
            continue
        if len(p) != 4:
            unread.append("a line of git's was not understood")
            continue
        if set(p[1]) == {"0"}:
            continue                     # a deletion pushes no content
        try:
            found += check((p[1] + " --not --remotes=origin") if set(p[3]) == {"0"} else (p[3] + ".." + p[1]))
        except Unread as e:
            unread.append(str(e))
    for why in unread:
        print("HEADING: refused: git could not read the commits this push adds (%s), so their times were not checked. Run git fetch, then push again." % why, file=sys.stderr)
    for kind, h, what, said, made in found:
        if kind == "STAMP":
            print("STAMP: refused: commit %s writes %s in NOW.md, DEVLOG.md or docs/, but was made at %s: read the clock (date '+%%Y-%%m-%%d %%H:%%M') and write that time, or say 'afternoon'" % (h, said, made), file=sys.stderr)
        else:
            print("HEADING: refused: commit %s heads %s at %s, but was made at %s: read the clock (date '+%%Y-%%m-%%d %%H:%%M') and put that time in the heading" % (h, what, said, made), file=sys.stderr)
    return 1 if found or unread else 0


def unread_selftest():
    """What git cannot read is refused, never passed (2026-12-23): real pushes from a made repository to a bare copy beside
    it, forced where git would turn the push back by itself and leave nothing to the guard."""
    import tempfile
    bad = []
    def ok(name, cond):
        if not cond:
            bad.append(name)
    d, old, path = tempfile.mkdtemp(), os.getcwd(), os.environ.get("PATH", "")
    try:
        os.chdir(d)
        env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_COMMITTER_NAME="t", GIT_AUTHOR_EMAIL="t@example.invalid", GIT_COMMITTER_EMAIL="t@example.invalid",
                   GIT_AUTHOR_DATE="2026-12-06 11:23:00", GIT_COMMITTER_DATE="2026-12-06 11:23:00")
        run = lambda *a: subprocess.run(["git"] + list(a), env=env, capture_output=True, text=True)
        def commit(text, msg):
            with open("DEVLOG.md", "a", encoding="utf-8") as f:
                f.write(text)
            run("add", "DEVLOG.md"); run("commit", "-q", "-m", msg)
            return run("rev-parse", "HEAD").stdout.strip()
        run("init", "-q", "-b", "main")
        base = commit("start\n", "one")
        two = commit("## Iteration 1 (2026-12-06 11:23): x\n", "two")
        late = commit("## Iteration 2 (2026-12-06 11:50): y\n", "three")
        bare = os.path.join(d, "bare.git")
        run("clone", "-q", "--bare", ".", bare)
        run("--git-dir", bare, "update-ref", "refs/heads/main", base)
        far = run("--git-dir", bare, "commit-tree", base + "^{tree}", "-p", base, "-m", "someone else's commit").stdout.strip()
        run("--git-dir", bare, "update-ref", "refs/heads/moved", far)
        os.makedirs(os.path.join(".git", "hooks"), exist_ok=True)
        with open(os.path.join(".git", "hooks", "pre-push"), "w", newline="\n") as f:
            f.write('#!/bin/sh\nexec "%s" "%s" hook\n' % (sys.executable.replace("\\", "/"), os.path.abspath(__file__).replace("\\", "/")))
        os.chmod(os.path.join(".git", "hooks", "pre-push"), 0o755)
        at = lambda ref: run("--git-dir", bare, "rev-parse", "-q", "--verify", "refs/heads/" + ref).stdout.strip()
        r = run("push", "--force", bare, late + ":refs/heads/moved")
        ok("a push onto a commit this clone has not fetched is refused", r.returncode != 0 and at("moved") == far)
        ok("in one plain line that says to fetch", len([x for x in r.stderr.splitlines() if x.startswith("HEADING: refused: git could not read") and "git fetch" in x]) == 1 and "Traceback" not in r.stderr)
        r = run("push", bare, late + ":refs/heads/new-late")
        ok("a new branch with a late heading is refused for it", r.returncode != 0 and at("new-late") == "" and "Iteration 2" in r.stderr)
        ok("a clean new branch goes through", run("push", bare, two + ":refs/heads/new-clean").returncode == 0 and at("new-clean") == two)
        ok("a branch's deletion goes through", run("push", bare, ":refs/heads/new-clean").returncode == 0 and at("new-clean") == "")
        ok("a clean push onto a known commit goes through", run("push", bare, two + ":refs/heads/main").returncode == 0 and at("main") == two)
        z = "0" * 40
        ok("a repository's first commit, which has none before it, passes", hook("refs/heads/main %s refs/heads/main %s\n" % (base, z)) == 0)
        ok("a wrong hash is refused", hook("refs/heads/main %s refs/heads/main %s\n" % ("1" * 40, base)) == 1)
        ok("a line that is not git's is refused", hook("HEAD@{1 day ago} %s refs/heads/main %s\n" % (base, z)) == 1)
        blob = run("rev-parse", two + ":DEVLOG.md").stdout.strip()
        away = os.path.join(".git", "objects", blob[:2], blob[2:])
        os.rename(away, away + ".gone")
        ok("a clean commit whose lines git cannot show is refused", hook("refs/heads/main %s refs/heads/main %s\n" % (two, base)) == 1)
        os.rename(away + ".gone", away)
        os.environ["PATH"] = d
        try:
            ok("a git that will not start is refused", hook("refs/heads/main %s refs/heads/main %s\n" % (base, z)) == 1)
        except OSError:
            ok("a git that will not start is refused in a plain line", False)
    finally:
        os.environ["PATH"] = path
        os.chdir(old)
    return bad


def selftest():
    bad = []
    made = dt.datetime(2026, 12, 6, 11, 23)
    if findings_in("+## Iteration 146 (2026-12-06 11:26): x\n", made) == []:
        bad.append("a heading 3 minutes ahead is found")
    if findings_in("+## Iteration 146 (2026-12-06 11:23): x\n+## Windows 4 (2026-12-06 11:24): y\n", made) != []:
        bad.append("a heading at the time or one minute on passes")
    if findings_in(" ## Iteration 1 (2026-12-06 23:59): old\n-## Iteration 2 (2026-12-07 00:00): gone\n", made) != []:
        bad.append("lines not added are not looked at")
    none = lambda st: False
    if stamps_in("+- [ask] 2026-12-06 11:30 · Claude (PC) · item 9 done\n", made, none) == []:
        bad.append("a NOW.md stamp seven minutes ahead is found")
    if stamps_in("+(walaby, 2026-12-06, 11:40, playing)\n+walked it on 2026-12-06 at 11:50\n", made, none) != \
            [("2026-12-06, 11:40", "2026-12-06 11:23"), ("2026-12-06 at 11:50", "2026-12-06 11:23")]:
        bad.append("the comma and 'at' forms are read")
    if stamps_in("+since 2026-12-06 11:24, (walaby, 2026-12-06 09:00), default 2026-12-07 10:00\n", made, none) != []:
        bad.append("a stamp within a minute, earlier, or on another day passes")
    if stamps_in(" 2026-12-06 11:50 context\n-2026-12-06 11:50 gone\n+++ b/NOW.md 2026-12-06 11:50\n", made, none) != []:
        bad.append("lines not added are not looked at for stamps")
    if stamps_in("+copied (Claudia, 2026-12-06 11:50)\n", made, lambda st: st == "2026-12-06 11:50") != []:
        bad.append("a stamp the files already held passes")
    bad += unread_selftest()
    if os.environ.get("OC_HEADING_BREAK"):
        bad.append("broken on purpose")
    print("HEADING_TIME: " + ("PASS" if not bad else "FAIL: " + "; ".join(bad)))
    return 0 if not bad else 1


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "selftest":
        sys.exit(selftest())
    if cmd == "hook":
        sys.exit(hook(sys.stdin.read()))
    if cmd == "check" and len(sys.argv) > 2:
        try:
            f = check(" ".join(sys.argv[2:]))
        except Unread as e:
            print("HEADING: not checked: git could not read the commits asked for (%s)" % e)
            sys.exit(1)
        for x in f:
            if x[0] == "STAMP":
                print("STAMP: commit %s writes %s, made at %s" % (x[1], x[3], x[4]))
            else:
                print("HEADING: commit %s heads %s at %s, made at %s" % x[1:])
        print("HEADING: %s" % ("clean" if not f else "%d findings" % len(f)))
        sys.exit(1 if f else 0)
    print(__doc__)
    sys.exit(2)
