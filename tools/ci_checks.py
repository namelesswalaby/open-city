#!/usr/bin/env python3
"""A change's own checks, side by side on GitHub's machines (NAM-123). The load check's workflow runs it on a pull request.

A change asks for checks by name, from tools/sweep.json, in a line of its newest commit's message:
  Checks: bulletmarks, heavy, pistolaim_guest, heavy!
`name!` runs that check with its made fault, and is good only when the check then says FAIL. A commit with no such line asks for none.
The first run (2027-01-01): eight checks, 11.5 minutes one after another, were through inside the load check's own 9.5 minutes.

  python3 tools/ci_checks.py plan <message file>             the machines, as JSON: each a list of checks. A name that is not in the list,
                                                             is off, wants Windows (lane PC) or has no fault to make ends with exit 1
  python3 tools/ci_checks.py run <name> [<name!> ...] [--out=DIR]   runs them one at a time, with the sweep's own command, time limit and judge;
                                                             ends CI_CHECKS: PASS or FAIL. GODOT names the engine
  python3 tools/ci_checks.py selftest                        ends CI_CHECKS: PASS or FAIL; OC_CI_BREAK=red (a red check is let through),
                                                             =fault (a made fault that passes is let through), =name (an unknown name is) show it can fail"""
import json, os, re, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import sweep      # noqa: E402

MACHINES = 5      # of the 20 GitHub runs at once: two changes and their load checks fit side by side
LINE = re.compile(r"^Checks:[ \t]*(.*)$", re.M)
BREAK = os.environ.get("OC_CI_BREAK", "")


def asked(message):
    """The names a commit message asks for, each once, in its order."""
    out = []
    for m in LINE.finditer(message):
        for n in re.split(r"[,\s]+", m.group(1)):
            if n and n not in out:
                out.append(n)
    return out


def refused(name, checks):
    """Why this name cannot run here, or ""."""
    c = checks.get(name.rstrip("!"))
    if c is None:
        return "" if BREAK == "name" else "%s is not in tools/sweep.json" % name
    if c.get("off"):
        return "%s is off: %s" % (name, c["off"])
    if c.get("lane", "Mac") == "PC":
        return "%s wants the Windows PC" % name
    if name.endswith("!") and not (c.get("break") or c.get("guest_break") or c.get("break_env")):
        return "%s has no made fault in tools/sweep.json" % name
    return ""


def plan(names, checks, machines=MACHINES):
    """The names spread over the machines, longest time limit first, each to the machine with the least."""
    lots = [[0, []] for _ in range(min(machines, len(names)))]
    for n in sorted(names, key=lambda n: -checks[n.rstrip("!")]["secs"]):
        lot = min(lots, key=lambda l: l[0])
        lot[0] += checks[n.rstrip("!")]["secs"]
        lot[1].append(n)
    return [" ".join(l[1]) for l in lots]


def good(c, fault, res, lines):
    """(is it good, why): a check must pass; one with its fault made must run to its own words and then be judged a FAIL."""
    if not fault:
        return (res["verdict"] == "PASS" or BREAK == "red"), res["why"]
    if BREAK == "fault":
        return True, res["why"]
    if res["verdict"] != "FAIL":
        return False, "its made fault gave %s, not FAIL" % res["verdict"]
    word = sweep.tool_name(c)
    if word and not any(re.match(r"^%s\b" % word, l) for l in lines):
        return False, "with its made fault it stopped before any line of its own: that shows nothing"
    return True, res["why"]


def run(names, checks, wt, out):
    bad = 0
    for n in names:
        fault = n.endswith("!")
        c = checks[n.rstrip("!")]
        logs = os.path.join(out, n.replace("!", "_fault"))
        res = sweep.run_all([c], wt, logs, broken=(c["name"],) if fault else (), window=lambda: False, load=lambda: 0.0)[c["name"]]
        with open(os.path.join(logs, c["name"] + ".log"), encoding="utf-8", errors="replace") as f:
            lines = f.read().splitlines()
        ok, why = good(c, fault, res, lines)
        bad += not ok
        print("%s %-24s %s in %d s%s" % ("good" if ok else "RED ", n, res["verdict"], res["seconds"], ": " + why if why else ""), flush=True)
        if not ok:
            print("\n".join("    " + l[:300] for l in res["tail"]), flush=True)
    return bad


def selftest():
    py = lambda s: ["python3", "-c", s]
    say = "import sys; w = 'FAIL' if '--broken' in sys.argv else 'PASS'; print('%s: ' + w); sys.exit(w == 'FAIL')"
    made = [{"name": "fine", "cmd": py(say % "FINE"), "pass": "^FINE: PASS", "break": ["--broken"]},
            {"name": "red", "cmd": py("import sys; print('RED: FAIL'); sys.exit(1)"), "pass": "^RED: PASS", "break": ["x"]},
            {"name": "blind", "cmd": py("print('BLIND: PASS')"), "pass": "^BLIND: PASS", "break": ["--broken"]},
            {"name": "crash", "cmd": py("import sys; sys.exit('x' if '--broken' in sys.argv else print('CRASH: PASS'))"), "pass": "^CRASH: PASS", "break": ["--broken"]},
            {"name": "slow", "cmd": py("import time; time.sleep(9)"), "pass": "^SLOW: PASS", "secs": 1, "break": ["x"]},
            {"name": "pc", "lane": "PC", "cmd": py("0"), "pass": "x"}, {"name": "gone", "off": "why", "cmd": py("0"), "pass": "x"}]
    checks = {c["name"]: dict({"secs": 20, "weight": 1}, **c) for c in made}
    wrong = []
    with tempfile.TemporaryDirectory() as tmp:
        for name, want in (("fine", 0), ("fine!", 0), ("red", 1), ("blind", 0), ("blind!", 1), ("crash!", 1), ("slow", 1), ("slow!", 1)):
            if run([name], checks, ROOT, tmp) != want:
                wrong.append("%s should be %s" % (name, "red" if want else "good"))
        if run(["red", "fine"], checks, ROOT, tmp) != 1:
            wrong.append("a good check after a red one hides it")
    for name in ("nobody", "pc", "gone", "pc!"):
        if not refused(name, checks):
            wrong.append("%s is not refused" % name)
    if asked("A title\n\nWords about Checks: no\nChecks: a, b!  a\nChecks: c\n") != ["a", "b!", "c"] or asked("none"):
        wrong.append("the line in the message is misread")
    names = ["fine", "red", "blind", "fine!", "crash!", "slow", "slow!"]
    lots = plan(names, checks, 3)
    if len(lots) != 3 or sorted(" ".join(lots).split()) != sorted(names) or plan([], checks):
        wrong.append("the machines do not hold each check once: %s" % lots)
    print("\n".join(wrong))
    print("CI_CHECKS: %s" % ("FAIL" if wrong else "PASS"))
    return 1 if wrong else 0


def main(argv):
    if argv[1:] == ["selftest"]:
        return selftest()
    checks = {c["name"]: c for c in sweep.load_checks(os.path.join(HERE, "sweep.json"))}
    names = [a for a in argv[2:] if not a.startswith("--")]
    if argv[1:2] == ["plan"] and len(names) == 1:
        names = asked(open(names[0], encoding="utf-8").read())
    elif argv[1:2] != ["run"] or not names:
        sys.exit(__doc__)
    why = [w for w in (refused(n, checks) for n in names) if w]
    if why:
        print("\n".join(why) + "\nCI_CHECKS: FAIL", file=sys.stderr)
        return 1
    if argv[1] == "plan":
        print(json.dumps(plan(names, checks)))
        return 0
    out = next((a[6:] for a in argv if a.startswith("--out=")), os.path.join(ROOT, ".test", "ci_checks"))
    bad = run(names, checks, ROOT, os.path.abspath(out))
    print("CI_CHECKS: %s (%d asked, %d red)" % ("FAIL" if bad else "PASS", len(names), bad))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
