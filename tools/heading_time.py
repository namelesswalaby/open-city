#!/usr/bin/env python3
"""A DEVLOG heading's time is read from the clock, never made up (CLAUDE.md, "The DEVLOG").

  heading_time.py check <rev-range>   each DEVLOG heading a commit adds, `## Iteration N (YYYY-MM-DD HH:MM)`
                                      or `## Windows N (...)`, must not be later than the commit was made
                                      (one minute of grace). Prints a HEADING line a finding, exits 1 if any.
  heading_time.py hook                what tools/hooks/pre-push runs (git's pre-push lines on stdin)
  heading_time.py selftest            ends HEADING_TIME: PASS or FAIL

Why (2026-12-06): Iterations 136, 138 and 146 were headed 6 to 8 minutes after their commits were made,
times nobody had read from a clock.
"""
import datetime as dt, os, re, subprocess, sys

HEAD = re.compile(r"^\+## ((?:Iteration|Windows) \d+) \((\d{4}-\d\d-\d\d \d\d:\d\d)\)")
GRACE = dt.timedelta(minutes=1)


def git(*args):
    return subprocess.run(["git"] + list(args), capture_output=True, text=True, encoding="utf-8", errors="replace").stdout


def findings_in(diff, made):
    out = []
    for line in diff.splitlines():
        m = HEAD.match(line)
        if m:
            t = dt.datetime.strptime(m.group(2), "%Y-%m-%d %H:%M")
            if t > made + GRACE:
                out.append((m.group(1), m.group(2), made.strftime("%Y-%m-%d %H:%M")))
    return out


def check(rng):
    found = []
    for h in git("rev-list", *rng.split()).split():
        made = dt.datetime.fromtimestamp(int(git("show", "-s", "--format=%ct", h).strip()))
        diff = git("show", "--format=", "-U0", "--no-color", h, "--", "DEVLOG.md")
        found += [(h[:7],) + f for f in findings_in(diff, made)]
    return found


def hook(stdin):
    found = []
    for line in stdin.splitlines():
        p = line.split()
        if len(p) != 4 or set(p[1]) == {"0"}:
            continue
        found += check((p[1] + " --not --remotes=origin") if set(p[3]) == {"0"} else (p[3] + ".." + p[1]))
    for h, what, said, made in found:
        print("HEADING: refused: commit %s heads %s at %s, but was made at %s: read the clock (date '+%%Y-%%m-%%d %%H:%%M') and put that time in the heading" % (h, what, said, made), file=sys.stderr)
    return 1 if found else 0


def selftest():
    bad = []
    made = dt.datetime(2026, 12, 6, 11, 23)
    if findings_in("+## Iteration 146 (2026-12-06 11:26): x\n", made) == []:
        bad.append("a heading 3 minutes ahead is found")
    if findings_in("+## Iteration 146 (2026-12-06 11:23): x\n+## Windows 4 (2026-12-06 11:24): y\n", made) != []:
        bad.append("a heading at the time or one minute on passes")
    if findings_in(" ## Iteration 1 (2026-12-06 23:59): old\n-## Iteration 2 (2026-12-07 00:00): gone\n", made) != []:
        bad.append("lines not added are not looked at")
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
        f = check(" ".join(sys.argv[2:]))
        for x in f:
            print("HEADING: commit %s heads %s at %s, made at %s" % x)
        print("HEADING: %s" % ("clean" if not f else "%d findings" % len(f)))
        sys.exit(1 if f else 0)
    print(__doc__)
    sys.exit(2)
