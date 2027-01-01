#!/usr/bin/env python3
"""A change's own checks, side by side on GitHub's machines (NAM-123). The load check's workflow runs it on a pull request.

A change asks for checks by name, from tools/sweep.json, in a line of the pull request's description:
  Checks: bulletmarks, heavy, pistolaim_guest, heavy!
`name!` runs that check with its made fault, and is good only when the check then prints a FAIL line of its own, on the host or the guest: a crash shows
nothing. No such line asks for none, and the summary says so; a line that only nearly reads so is refused. An edit counts from the next run on.
The first run (2027-01-01): eight checks, 11.5 minutes one after another, were through inside the load check's own 9.5 minutes.

  python3 tools/ci_checks.py plan <description file>         the machines, as JSON: each a list of checks. A name that is not in the list,
                                                             is off, wants Windows (lane PC) or has no fault that can be judged ends with exit 1
  python3 tools/ci_checks.py run <name> [<name!> ...] [--out=DIR]   runs them one at a time, with the sweep's own command, time limit and judge;
                                                             ends CI_CHECKS: PASS or FAIL. GODOT names the engine
  python3 tools/ci_checks.py selftest                        ends CI_CHECKS: PASS or FAIL; OC_CI_BREAK=red (a red check is let through),
                                                             =fault (a made fault that passes is let through), =crash (one that crashes is),
                                                             =name (an unknown name is), =near (a line that nearly asks is) show it can fail"""
import json, os, re, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import sweep      # noqa: E402

MACHINES = 5      # of the 20 GitHub runs at once: two changes and their load checks fit side by side
LINE = re.compile(r"^Checks:(.*)$")
NEAR = re.compile(r"^\W*(?:own )?checks?\b[\W_]*?(:)?[\W_]*(\w*)", re.I)      # "checks: a", "- Checks: a", "**Checks:** a", "Checks a"
BREAK = os.environ.get("OC_CI_BREAK", "")


def asked(text, checks):
    """(the names a description asks for, each once, in its order; the lines that nearly ask, and are refused)"""
    out, near = [], []
    for l in text.splitlines():
        m, n = LINE.match(l), NEAR.match(l)
        names = [x for x in re.split(r"[,\s]+", m.group(1)) if x] if m else []
        out += [x for i, x in enumerate(names) if x not in out and x not in names[:i]]
        if not names and (m or n and (n.group(1) or n.group(2) in checks)) and BREAK != "near":
            near.append("this line names no check, or is not written \"Checks: a, b\" from its first letter on: %s" % l.strip()[:120])
    return out, near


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
    if name.endswith("!") and not (sweep.tool_name(c) and "PASS" in c["pass"]):
        return "%s: this check does not end in PASS or FAIL, so its made fault cannot be judged here" % name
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
    """(is it good, why): a check must pass; one with its fault made must be judged a FAIL and have said so itself, in the host's log or the guest's."""
    if not fault:
        return (res["verdict"] == "PASS" or BREAK == "red"), res["why"]
    if BREAK == "fault":
        return True, res["why"]
    if res["verdict"] != "FAIL":
        return False, "its made fault gave %s, not FAIL" % res["verdict"]
    own = re.compile(r"^%s\b(?:(?!\bPASS\b|\b0 FAIL).)*?\bFAIL(?:ED)?\b" % sweep.tool_name(c))      # not "PASS (it must FAIL)"
    said = [l for l in lines if own.match(l)]
    if not said and BREAK != "crash":
        return False, "with its made fault it printed no FAIL line of its own, which shows nothing (%s)" % res["why"]
    return True, said[0][:160] if said else res["why"]


def run(names, checks, wt, out):
    bad = 0
    for n in names:
        fault = n.endswith("!")
        c = checks[n.rstrip("!")]
        logs = os.path.join(out, n.replace("!", "_fault"))
        res = sweep.run_all([c], wt, logs, broken=(c["name"],) if fault else (), window=lambda: False, load=lambda: 0.0)[c["name"]]
        lines = [l for end in (".log", ".guest.log") for l in sweep.read_guest(os.path.join(logs, c["name"] + end)) or []]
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
            {"name": "late", "cmd": py("import sys; print('LATE: PASS'); sys.exit('--broken' in sys.argv)"), "pass": "^LATE: PASS", "break": ["--broken"]},
            {"name": "start", "cmd": py("import sys; print('START begins'); '--broken' in sys.argv and open('/none'); print('START: PASS')"), "pass": "^START: PASS", "break": ["--broken"]},
            {"name": "odd", "cmd": py("print('ODD done')"), "pass": "^ODD done", "break": ["--broken"]},
            {"name": "slow", "cmd": py("import time; time.sleep(9)"), "pass": "^SLOW: PASS", "secs": 1, "break": ["x"]},
            {"name": "pc", "lane": "PC", "cmd": py("0"), "pass": "x"}, {"name": "gone", "off": "why", "cmd": py("0"), "pass": "x"}]
    checks = {c["name"]: dict({"secs": 20, "weight": 1}, **c) for c in made}
    wrong = []
    with tempfile.TemporaryDirectory() as tmp:
        for name, want in (("fine", 0), ("fine!", 0), ("red", 1), ("blind", 0), ("blind!", 1), ("crash!", 1), ("late", 0), ("late!", 1), ("start", 0), ("start!", 1), ("slow", 1), ("slow!", 1)):
            if run([name], checks, ROOT, tmp) != want:
                wrong.append("%s should be %s" % (name, "red" if want else "good"))
        if run(["red", "fine"], checks, ROOT, tmp) != 1:
            wrong.append("a good check after a red one hides it")
    c, res = {"pass": "^G: PASS"}, {"verdict": "FAIL", "why": ""}
    if not good(c, True, res, ["G: PASS", "G guest FAIL 2"])[0] or good(c, True, res, ["G: PASS (it must FAIL)", "G: 0 FAIL", "GO: FAIL"])[0] and not BREAK:
        wrong.append("a FAIL line of the check's own is misread")
    for name in ("nobody", "pc", "gone", "pc!", "odd!"):
        if not refused(name, checks):
            wrong.append("%s is not refused" % name)
    if asked("Words about Checks: no\r\nChecks: a, b!  a\r\nChecks: c\r\nThe checks ran.\r\n## Checks\r\nChecks run well\r\n", checks) != (["a", "b!", "c"], []):
        wrong.append("the line in the description is misread")
    for l in ("checks: fine", "- Checks: fine", "**Checks:** fine", " Checks: fine", "Check: fine", "Checks : fine", "Checks fine", "Checks:", "<!-- Checks: fine -->"):
        if len(asked(l, checks)[1]) != 1:
            wrong.append("a line that nearly asks is let through: %s" % l)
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
    names, near = [a for a in argv[2:] if not a.startswith("--")], []
    if argv[1:2] == ["plan"] and len(names) == 1:
        names, near = asked(open(names[0], encoding="utf-8").read(), checks)
    elif argv[1:2] != ["run"] or not names:
        sys.exit(__doc__)
    why = near + [w for w in (refused(n, checks) for n in names) if w]
    if argv[1] == "plan" and os.environ.get("GITHUB_STEP_SUMMARY"):      # the page a person opens from the pull request
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write("\n".join(["Refused: " + w for w in why] or ["Own checks asked for: " + ", ".join(names) if names else "**No own checks asked for.**"]) + "\n")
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
