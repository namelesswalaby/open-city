#!/usr/bin/env python3
"""The game's build label, 0.stage.build (item 634; CONTRIBUTING.md, CLAUDE.md 'The DEVLOG').

A game-changing DEVLOG entry carries one line `**Version.** 0.S.B`; the entry for a report or a
test-only change carries none (or says 'not advanced' after the number). The newest recorded
version is the one project.godot's config/version must show, or the very next build while the
entry is being written. tools/ui.gd runs the same rule on the screen; tools/discord_changelog.py
uses `recorded()` for each entry's label.

  python3 tools/version_check.py            checks project.godot against DEVLOG.md
  python3 tools/version_check.py --committed REV [--stage-approved]
                                            a pushed commit: its game change, its entry's label and project.godot must agree (item 700)
  python3 tools/version_check.py --selftest fixtures (both machines, test-only, 0.1.999 -> 0.1.1000, stage 0.2.0,
                                            stale and malformed labels); ends with VERSION_634: PASS or FAIL
"""
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FORMAT = re.compile(r"^0\.(\d+)\.(\d+)$")
HEAD = re.compile(r"^## (Iteration|Windows) (\d+) \(")
LINE = re.compile(r"^\*\*Version\.\*\* (\S+?)\.?(?:\s.*)?$")


def parse(v):
    """(stage, build) of a well-formed label, else None."""
    m = FORMAT.match(v or "")
    if not m or any(len(g) > 1 and g[0] == "0" for g in m.groups()):
        return None
    return int(m.group(1)), int(m.group(2))


def entries(text):
    """{ 'Iteration 7': '0.1.727' or '' } in file order, up to the walaby's direction section."""
    out, key = {}, None
    for line in text.splitlines():
        if line.startswith("## walaby's direction"):
            break
        m = HEAD.match(line)
        if m:
            key = "%s %s" % (m.group(1), m.group(2))
            out[key] = ""
        elif key and not out[key]:
            v = LINE.match(line)
            if v:
                out[key] = v.group(1)
    return out


def newest(text):
    """The newest recorded label in the DEVLOG, or ''. File order: the last one written."""
    got = [v for v in entries(text).values() if v]
    return got[-1] if got else ""


def problem(version, text):
    """'' when the label is right, else what is wrong."""
    cur = parse(version)
    if cur is None:
        return "malformed label '%s' (want 0.stage.build, no leading zeros)" % version
    rec = newest(text)
    if not rec:
        return ""   # an exported copy, or a DEVLOG with none recorded yet: nothing to compare
    last = parse(rec)
    if last is None:
        return "the DEVLOG records a malformed label '%s'" % rec
    if cur == last or cur == (last[0], last[1] + 1) or (cur[0] == last[0] + 1 and cur[1] == 0):
        return ""
    return "stale or skipped label %s; the DEVLOG's newest recorded version is %s" % (version, rec)


def committed(previous, displayed, entry, game, stage_approved=False):
    """A committed change, parent label to displayed label (item 700). `entry` is the NEW DEVLOG entry
    text alone. A game change needs one `**Version.**` line equal to the displayed label, exactly the next
    build (or 0.S+1.0 when the stage change is approved from a trusted source). A test-only change keeps
    the label. Returns '' when right, else what is wrong."""
    old, cur = parse(previous), parse(displayed)
    if old is None or cur is None:
        return "malformed label"
    lines = [l for l in entry.splitlines() if l.startswith("**Version.**")]
    if len(lines) > 1:
        return "duplicate version lines"
    if (game or lines) and (not lines or newest(entry) != displayed):
        return "missing or mismatched entry"
    if not game:
        return "" if old == cur else "changed without game change"
    if cur == (old[0], old[1] + 1):
        return ""
    if stage_approved and cur == (old[0] + 1, 0):
        return ""
    return "wrong build or unapproved stage change"


def classify(paths):
    """'game', 'test' or 'review' for the paths a commit changed. Mixed test and game is game."""
    kind = "test"
    for p in paths:
        if p.endswith(".md") or p.startswith(("tools/", "staging/", "docs/", ".test/", "launcher/")) or p in ("DEVLOG.md", "NOW.md", "STATUS.md"):
            continue
        if p == "project.godot":
            continue   # only its version line is checked; other edits are the reviewer's
        if p.startswith(("core/", "mods/")):
            return "game"
        kind = "review"
    return kind


def _git(*args):
    return subprocess.check_output(["git", "-C", ROOT, *args], stderr=subprocess.DEVNULL).decode("utf-8")


def _label(rev):
    m = re.search(r'^config/version="([^"]*)"', _git("show", rev + ":project.godot"), re.M)
    return m.group(1) if m else ""


def new_entries(old, new):
    """The DEVLOG text of the headings `new` has and `old` has not."""
    seen = set(l for l in old.splitlines() if HEAD.match(l))
    out, take = [], False
    for line in new.split("## walaby's direction")[0].splitlines():
        if HEAD.match(line):
            take = line not in seen
        if take:
            out.append(line)
    return "\n".join(out)


def check_commit(rev, stage_approved=False):
    paths = _git("diff", "--name-only", rev + "^", rev).split()
    kind = classify(paths)
    if kind == "review":
        return "ambiguous paths, review by hand"
    entry = new_entries(_git("show", rev + "^:DEVLOG.md"), _git("show", rev + ":DEVLOG.md"))
    return committed(_label(rev + "^"), _label(rev), entry, kind == "game", stage_approved)


def selftest():
    bad = []
    problem = (lambda v, t: "") if "--break" in sys.argv else globals()["problem"]   # --break: a checker that passes everything
    def ok(name, cond):
        if not cond:
            bad.append(name)
    def d(*pairs):
        return "".join("## %s (2026-01-01 10:00): t\n\n*x*\n\n%s\n" % (h, ("**Version.** " + v) if v else "**What changed.** nothing") for h, v in pairs)
    mac_pc = d(("Iteration 727", "0.1.727"), ("Windows 577", "0.1.728"))
    ok("mac and pc both advance the one number", newest(mac_pc) == "0.1.728" and problem("0.1.728", mac_pc) == "")
    ok("an entry written before the bump passes (next build)", problem("0.1.729", mac_pc) == "")
    ok("stale label fails", problem("0.1.727", mac_pc) != "")
    ok("skipped label fails", problem("0.1.731", mac_pc) != "")
    testonly = mac_pc + d(("Iteration 728", ""))
    ok("a test-only entry leaves the version alone", problem("0.1.728", testonly) == "")
    ok("old iteration style fails", problem("0.726", mac_pc) != "")
    for m in ["0.1", "0.1.x", "1.1.1", "0.01.5", "0.1.05", "v0.1.5", "", "0.1.5.1", "0.1.-5"]:
        ok("malformed '%s' fails" % m, problem(m, mac_pc) != "")
    r = d(("Iteration 900", "0.1.999"))
    ok("0.1.999 passes", problem("0.1.999", r) == "")
    r += d(("Windows 600", "0.1.1000"))
    ok("0.1.999 to 0.1.1000 has no rollover", problem("0.1.1000", r) == "" and problem("0.1.999", r) != "")
    s = r + d(("Iteration 901", "0.2.0"))
    ok("stage change to 0.2.0", problem("0.2.0", s) == "" and problem("0.1.1001", s) != "")
    ok("a stage change nobody recorded fails", problem("0.2.0", r) == "")  # the entry in progress may start the stage
    ok("but not 0.2.5", problem("0.2.5", r) != "")
    ok("no DEVLOG: only the format is held", problem("0.1.5", "") == "" and problem("0.5", "") != "")
    ok("'not advanced' note is read", newest("## Iteration 1 (x): t\n\n**Version.** 0.1.726 (carried over, not advanced)\n") == "0.1.726")
    # item 700: the committed comparison, on both lanes
    cases = [  # name, game, displayed, recorded line, approved, valid
        ("test only", False, "0.1.726", "", False, True),
        ("stale", True, "0.1.726", "0.1.726", False, False),
        ("missing", True, "0.1.726", "", False, False),
        ("ahead, no entry", True, "0.1.727", "", False, False),
        ("mismatch", True, "0.1.727", "0.1.728", False, False),
        ("skip", True, "0.1.729", "0.1.729", False, False),
        ("stage, no entry", True, "0.2.0", "", True, False),
        ("stage unapproved", True, "0.2.0", "0.2.0", False, False),
        ("stage approved", True, "0.2.0", "0.2.0", True, True),
        ("advance", True, "0.1.727", "0.1.727", False, True),
        ("test bump", False, "0.1.727", "0.1.727", False, False),
        ("malformed", True, "0.1.0727", "0.1.0727", False, False),
        ("double", True, "0.1.727", "0.1.727\n**Version.** 0.1.727", False, False),
    ]
    committed_fn = (lambda *a: "") if "--break" in sys.argv else committed
    for lane in ("Iteration", "Windows"):
        for name, game, shown, rec, appr, valid in cases:
            entry = "## %s 999 (2026-01-01 10:00): t\n" % lane + ("**Version.** " + rec if rec else "")
            ok("%s: %s" % (lane, name), (committed_fn("0.1.726", shown, entry, game, appr) == "") == valid)
    ok("1000 has no rollover", committed("0.1.999", "0.1.1000", "## Iteration 1 (x): t\n**Version.** 0.1.1000", True) == "")
    ok("classify: core is game", classify(["core/a.gd", "tools/x.py"]) == "game")
    ok("classify: tools and docs are test", classify(["tools/x.py", "DEVLOG.md", "mods/base/README.md"]) == "test")
    ok("classify: art is ambiguous", classify(["art/x.py"]) == "review")
    old = "## Iteration 1 (x): a\n**Version.** 0.1.1\n## walaby's direction\n"
    ok("new_entries takes only the new heading", new_entries(old, "## Iteration 2 (x): b\n**Version.** 0.1.2\n" + old) .count("**Version.**") == 1)
    print("VERSION_634: " + ("FAIL " + ", ".join(bad) if bad else "PASS"))
    return 1 if bad else 0


def main(argv):
    if "--selftest" in argv:
        return selftest()
    if "--committed" in argv:
        rev = argv[argv.index("--committed") + 1]
        p = check_commit(rev, "--stage-approved" in argv)
        print("VERSION_700: " + ("FAIL " + p if p else "PASS " + rev))
        return 1 if p else 0
    proj = open(os.path.join(ROOT, "project.godot"), encoding="utf-8").read()
    m = re.search(r'^config/version="([^"]*)"', proj, re.M)
    v = m.group(1) if m else ""
    p = problem(v, open(os.path.join(ROOT, "DEVLOG.md"), encoding="utf-8").read())
    print("VERSION_634: " + ("FAIL " + p if p else "PASS " + v))
    return 1 if p else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
