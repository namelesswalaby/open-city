#!/usr/bin/env python3
"""Roles and usage for the watchers (tools/watch.sh, tools/watch.ps1).

  watch_role.py resolve "<queue line>"   one tab-separated line: role model effort minutes brief
  watch_role.py name <role>                its name (Bea for builder)
  watch_role.py tools <role>             the --allowedTools entries of the role, one a line
  watch_role.py turns <role>             its turn cap for --max-turns (0: none; item 196)
  watch_role.py drop "<queue line>"      take that item (and its carried lines) out of NOW.md
  watch_role.py note "<inbox>" "<line>"  append a line to an inbox section of NOW.md
                                         (for either, `-` in place of the line reads it from stdin)
  watch_role.py report "<line>" <file>   with "reports_local" in roles.json: append the line, scrubbed, to
                                         that file and exit 0 (no commit); else exit 1 (it goes into NOW.md)
  watch_role.py digest <machine> <role> <model> <effort> <label>
                                         reads `claude -p --output-format json` on stdin; prints the
                                         session's text, then one line `STATUS: ok|capped|login|error`;
                                         appends a line to .test/usage.csv (cost, tokens, turns)
Ends with WATCHROLE: PASS|FAIL when run as `watch_role.py selftest`."""
import csv, json, os, re, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CFG = json.load(open(os.path.join(HERE, "roles.json"), encoding="utf-8"))
MAC_GODOT = "/Applications/Godot.app/Contents/MacOS/Godot"


def resolve(text):
    role, effort, model = CFG["default"], None, None
    if os.environ.get("OC_WATCHROLE_BREAK") == "1":   # P100: the tags are not read (the selftest must go red)
        text = ""
    for m in re.finditer(r"\[([A-Za-z]+)!?(?: ([A-Za-z]+))?!?\]", text):   # [bea!], [bea high!]: walaby's urgent (manage.py gate)
        a, b = m.group(1).lower(), (m.group(2) or "").lower()
        byname = {v.get("name", "").lower(): k for k, v in CFG["roles"].items()}
        if a in byname:
            a = byname[a]
        if a in CFG["roles"] or a in CFG["models"]:
            if a in CFG["roles"]:
                role = a
            else:
                role, model = "builder", a
            effort = b if b in CFG["efforts"] else None
            break
    r = CFG["roles"][role]
    return role, model or r["model"], effort or r["effort"], int(os.environ.get("OC_WATCH_MINUTES") or r["minutes"]), r["brief"]


PC_GODOT = r"G:\Steam\steamapps\common\Godot Engine\godot.windows.opt.tools.64.exe"
# What only Windows needs, all read-only. Its python is "python" ("python3" is the Microsoft Store's
# stand-in); the Mac's `ps` is not there, so where a role may run `ps` it may run the game's own lister
# (tools/godot_running.py: names each copy editor, test or game) and `tasklist`. Never taskkill.
PC_EXTRA = {"Bash(python3:*)": ["Bash(python:*)"],
            "Bash(ps:*)": ["Bash(python tools/godot_running.py:*)", "Bash(tasklist:*)"]}


def turns(role):
    """Item 196: the role's turn cap, for the claude program's --max-turns; 0 is none.
    OC_WATCH_TURNS overrides it (a test, or a human trying a session by hand)."""
    env = os.environ.get("OC_WATCH_TURNS")
    if env:
        return int(env)
    return int(CFG["roles"].get(role, {}).get("turns") or 0)


def tools(role, windows=None):
    windows = os.name == "nt" if windows is None else windows
    godot = os.environ.get("OC_GODOT") or (PC_GODOT if windows else MAC_GODOT)
    out = [t.replace("{godot}", godot) for t in CFG["tool_sets"][CFG["roles"][role]["tools"]]]
    if windows:
        for t in list(out):
            out += [x for x in PC_EXTRA.get(t, []) if x not in out]
    return out


HEADER = ["time", "machine", "role", "model", "effort", "cost_usd", "turns", "seconds", "input", "output", "cache_read", "cache_write", "status", "label"]
PLAN_HEADER = ["time", "weekly_all_pct", "weekly_fable_pct", "mac_usage_csv_total_usd", "note"]


def _row(path, row, header):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    new = not os.path.exists(path)
    with open(path, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new:
            w.writerow(header)
        w.writerow(row)


def _total(path):
    try:
        return round(sum(float(r.get("cost_usd") or 0) for r in csv.DictReader(open(path, encoding="utf-8"))), 2)
    except (OSError, ValueError):
        return ""


def digest(machine, role, model, effort, label, raw, test_dir=None):
    """Reads `claude -p --output-format json` (one object) or `stream-json --verbose` (one a line).
    From a stream, the first rate_limit_event is the plan's reading as the session began: its
    "seven_day" window is "Weekly, all models", and "seven_day_overage_included" (there when the
    session is Fable's) is "Weekly, Fable". It goes to .test/plan.csv with the cost log's total
    before this session, so that tools/manage.py can measure percent per dollar."""
    tdir = test_dir or os.path.join(ROOT, ".test")
    path = os.path.join(tdir, "usage.csv")
    status, text, d, limits = "error", raw.strip(), None, None
    try:
        d = json.loads(raw)
    except ValueError:
        for line in raw.splitlines():
            try:
                o = json.loads(line)
            except ValueError:
                continue
            if isinstance(o, dict) and o.get("type") == "result":
                d = o
            elif isinstance(o, dict) and o.get("type") == "rate_limit_event" and limits is None:
                limits = (o.get("rate_limit_info") or {}).get("unifiedWindows") or {}
    if limits and (limits.get("seven_day") or {}).get("utilization") is not None:
        fab = (limits.get("seven_day_overage_included") or {}).get("utilization")
        _row(os.path.join(tdir, "plan.csv"), [time.strftime("%Y-%m-%d %H:%M"), round(limits["seven_day"]["utilization"] * 100, 1),
                                              "" if fab is None else round(fab * 100, 1), _total(path),
                                              "auto: the start of a %s session (%s)" % (role, model)], PLAN_HEADER)
    if isinstance(d, dict):
        text = str(d.get("result", ""))
        status = "error" if d.get("is_error") else "ok"
        if d.get("subtype") == "error_max_turns":   # item 196: it reached --max-turns; not a failure
            status = "capped"
        u = d.get("usage", {}) or {}
        _row(path, [time.strftime("%F %T"), machine, role, model, effort, d.get("total_cost_usd"), d.get("num_turns"),
                    round((d.get("duration_ms") or 0) / 1000), u.get("input_tokens"), u.get("output_tokens"),
                    u.get("cache_read_input_tokens"), u.get("cache_creation_input_tokens"), d.get("subtype"), label[:60]], HEADER)
    else:
        # no JSON: a session killed by the time limit, or not signed in. It still gets its row.
        _row(path, [time.strftime("%F %T"), machine, role, model, effort, "", "", "", "", "", "", "", "nojson", label[:60]], HEADER)
    # a sign-in failure is a session that did not finish: a finished one may mention these words in its report
    if status not in ("ok", "capped") and any(t in raw for t in ("Not logged in", "OAuth access token has expired", "Failed to authenticate", "Please run /login")):
        status = "login"
    return text, status


PRIVATE_PATHS = re.compile(r"`?(?:[A-Za-z]:[\\/]Users[\\/]|/Users/|/home/|/Volumes/|/private/var/|/var/folders/)[^\s`]*`?")


def scrub(line):
    """A folder on a machine names its owner (C:\\Users\\<name>, /Users/<name>, a drive): NOW.md is
    published, so a session's report loses its folders before it goes in (2026-12-06: two of Vera's
    reports put the PC's home folder in NOW.md)."""
    return PRIVATE_PATHS.sub("a local folder", line)


def note(inbox, line, path="NOW.md"):
    """Append one line to the end of an inbox section of NOW.md (in the current folder), its folders scrubbed."""
    line = scrub(line)
    text = open(path, encoding="utf-8").read()
    head = "## " + inbox + "\n"
    i = text.index(head)
    j = text.find("\n## ", i + len(head))
    j = len(text) if j < 0 else j
    text = text[:j].rstrip("\n") + "\n\n" + line.strip() + "\n" + text[j:]
    open(path, "w", encoding="utf-8").write(text)


def report(line, path, cfg=None):
    """One builder, one list (walaby, 2026-12-10): a session's report is kept in a local file, its folders
    scrubbed as a note's are, instead of being committed into NOW.md. True if it was kept there; False when
    roles.json does not say "reports_local": true, and then the watcher posts it as before."""
    if (CFG if cfg is None else cfg).get("reports_local") is not True:
        return False
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        f.write(scrub(line).strip() + "\n")
    return True


def drop(item, path="NOW.md"):
    """Take a queue item out of NOW.md: the line that is `item` (its first line, as the watcher read it)
    and the lines that carry on from it, up to a blank line, the next item or the next section.
    A verifier cannot edit, so the watcher closes her item when it posts her report. Returns True if found."""
    lines = open(path, encoding="utf-8").read().split("\n")
    for i, l in enumerate(lines):
        if l.strip() == item.strip():
            j = i + 1
            while j < len(lines) and lines[j].strip() and not re.match(r"^([0-9]+\. |## )", lines[j]):
                j += 1
            del lines[i:j]
            open(path, "w", encoding="utf-8").write("\n".join(lines))
            return True
    return False


def arg_or_stdin(a):
    """`-` reads the text from stdin as UTF-8: Windows PowerShell 5.1 strips the double quotes inside an
    argument it hands to a native program, and queue lines and reports carry quotes."""
    return sys.stdin.buffer.read().decode("utf-8-sig", "replace").strip("\r\n") if a == "-" else a


def main(argv):
    # Under a C or POSIX locale (a LaunchAgent has one) Python decodes argv with surrogateescape and writes
    # stdout as ASCII: a curly quote or an accented letter in a note then raised UnicodeEncodeError and the
    # note was lost. Take argv back to bytes and read it as UTF-8, and write UTF-8 whatever the locale.
    argv = [os.fsencode(a).decode("utf-8", "replace") for a in argv]
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8", errors="replace")
    cmd = argv[1] if len(argv) > 1 else ""
    if cmd == "resolve":
        print("\t".join(str(x) for x in resolve(argv[2] if len(argv) > 2 else "")))
    elif cmd == "name":
        print(CFG["roles"].get(argv[2], {}).get("name", argv[2]))
    elif cmd == "tools":
        print("\n".join(tools(argv[2])))
    elif cmd == "turns":
        print(turns(argv[2]))
    elif cmd == "digest":
        text, status = digest(argv[2], argv[3], argv[4], argv[5], argv[6] if len(argv) > 6 else "",
                              sys.stdin.buffer.read().decode("utf-8", "replace"))
        print(text[:4000])
        print("STATUS: " + status)
    elif cmd == "drop":
        sys.exit(0 if drop(arg_or_stdin(argv[2])) else 1)
    elif cmd == "note":
        note(argv[2], arg_or_stdin(argv[3]))
    elif cmd == "report":
        sys.exit(0 if report(arg_or_stdin(argv[2]), argv[3]) else 1)
    elif cmd == "selftest":
        bad = []
        def check(name, ok):
            if not ok:
                bad.append(name)
        check("untagged is the default role", resolve("1. **x**")[0] == "builder")
        check("role tag", resolve("1. [architect] x")[:3] == ("architect", "fable", "high"))
        check("role and effort", resolve("1. [builder high] x")[:3] == ("builder", "opus", "high"))
        check("a model alone", resolve("1. [fable] x")[:3] == ("builder", "fable", "medium"))
        check("model and effort", resolve("1. [fable high] x")[:3] == ("builder", "fable", "high"))
        check("a name stands for its role", resolve("1. [bea high] x")[:3] == ("builder", "opus", "high") and resolve("1. [vera] x")[0] == "verifier")
        check("every name begins with its department's letter", all(v["name"][0] == v["dept"][0] for v in CFG["roles"].values()))
        check("other brackets are skipped", resolve("1. [ask] y [verifier] x")[0] == "verifier")
        check("bad effort is ignored", resolve("1. [opus banana] x")[2] == "medium")
        check("every role has real tools", all(tools(r) for r in CFG["roles"]))
        import tempfile
        td = tempfile.mkdtemp()   # the checks' rows go here, not into the real cost log
        check("an expired sign-in is seen", digest("t", "builder", "opus", "medium", "", "Failed to authenticate. API Error: 401 OAuth access token has expired", td)[1] == "login")
        check("login is seen", digest("t", "builder", "opus", "medium", "", "Not logged in · Please run /login", td)[1] == "login")
        said = json.dumps({"type": "result", "result": "the watcher stops on 'Not logged in' and 'Please run /login'", "total_cost_usd": 1.0})
        check("a finished session that only mentions signing in is ok", digest("t", "builder", "opus", "medium", "", said, td)[1] == "ok")
        check("the ! of an urgent tag is taken", resolve("1. [ada!] x")[0] == "architect" and resolve("1. [bea high!] x")[:3] == ("builder", "opus", "high"))
        one = json.dumps({"type": "result", "result": "hi", "total_cost_usd": 0.1})
        check("one JSON object still reads", digest("t", "builder", "opus", "medium", "", one, td)[:2] == ("hi", "ok"))
        capped = json.dumps({"type": "result", "subtype": "error_max_turns", "is_error": True, "num_turns": 151, "total_cost_usd": 2.0})
        check("a session stopped by --max-turns is capped, not an error", digest("t", "builder", "opus", "medium", "", json.dumps({"type": "system"}) + "\n" + capped, td)[1] == "capped")
        saved = os.environ.pop("OC_WATCH_TURNS", None)
        check("the turn caps are as item 196 set them (the builder's 80 since 2026-12-10, walaby)", (turns("builder"), turns("architect"), turns("verifier")) == (80, 80, 60))
        check("a role without a cap has none", turns("dispatcher") == 0 and turns("nobody") == 0)
        if saved is not None:
            os.environ["OC_WATCH_TURNS"] = saved
        check("a stream reads",digest("t", "builder", "opus", "medium", "", json.dumps({"type": "system"}) + "\n" + one, td)[:2] == ("hi", "ok"))
        g = os.path.join(tempfile.mkdtemp(), "NOW.md")
        open(g, "w").write("## Queue\n\n1. [vera] check a\n   more of a\n2. [bea] b\n\n## Next\n")
        check("a verifier's item is taken out with its carried lines", drop("1. [vera] check a", g) and open(g).read() == "## Queue\n\n2. [bea] b\n\n## Next\n")
        check("an item not there is not found", not drop("9. nothing", g))
        import subprocess
        q = '0. [vera] **Check "Windows 21" · the 03: 40 one**'   # quotes and a non-ASCII mark, as real lines have
        open(g, "w", encoding="utf-8").write("## Queue\n\n" + q + "\n\n1. [bea] b\n")
        r = subprocess.run([sys.executable, os.path.abspath(__file__), "drop", "-"], cwd=os.path.dirname(g), input=(q + "\r\n").encode("utf-8"))
        check("drop - takes the line from stdin, quotes and all", r.returncode == 0 and open(g, encoding="utf-8").read() == "## Queue\n\n\n1. [bea] b\n")
        d = tempfile.mkdtemp(); f = os.path.join(d, "NOW.md")
        open(f, "w").write("# x\n\n## Back to Claudia\n\n- a\n\n## Next\n\n- b\n")
        note("Back to Claudia", "- new", f)
        got = open(f).read()
        check("a note goes at the end of its own section", got.index("- new") > got.index("- a") and got.index("- new") < got.index("## Next"))
        note("Back to Claudia", "- logs in `C:\\Users\\someone\\AppData\\x\\` and /Users/someone/y, /Volumes/Drive/z and /tmp/oc1/", f)
        got = open(f).read()
        check("a note's folders are scrubbed", "someone" not in got and "Drive" not in got and got.count("a local folder") == 3 and "/tmp/oc1/" in got)
        rl = os.path.join(d, "sub", "reports.log")
        check("a report is kept in a local file when roles.json says reports_local, its folders scrubbed, one line each",
              report("- one, logs in /Users/someone/y", rl, {"reports_local": True}) and report("- two", rl, {"reports_local": True})
              and open(rl).read() == "- one, logs in a local folder\n- two\n")
        check("... and is not kept there without it (the watcher then posts it into NOW.md)",
              not report("- three", rl, {}) and not report("- three", rl, {"reports_local": "no"}) and "three" not in open(rl).read())
        # 2026-12-22: bash cuts a note at a byte count (${x:0:90}) in the C locale, in the middle of a curly quote or an
        # accented letter; python then met a lone surrogate in argv (UnicodeEncodeError) or a bad byte on stdin and
        # the note was lost. Whole and cut, by argument and by stdin, the note must be kept.
        ul = os.path.join(d, "utf.log")
        whole = "- it’s a café, ‘quoted’"
        cut = whole.encode("utf-8")[:-2]    # ends inside the closing curly quote
        cfg_on = os.path.join(d, "utf_roles")
        # item 832: Windows builds its command line with list2cmdline, which decodes each argument and raises
        # UnicodeDecodeError on the cut bytes before python starts; there the cut text goes by stdin (as the PC's
        # watcher would send it), on POSIX by the argument, as bash passes it
        cut_arg = ("cut, stdin (Windows)", b"-", cut) if os.name == "nt" else ("cut, argument", cut, None)
        for how, a, inp in (("whole, argument", whole.encode("utf-8"), None), cut_arg,
                            ("whole, stdin", b"-", whole.encode("utf-8")), ("cut, stdin", b"-", cut)):
            rr = subprocess.run([sys.executable, os.path.abspath(__file__), "report", a, ul], input=inp, capture_output=True)
            check("a note with a curly quote and an accent is kept, not lost to an encoding error (%s; rc %d)" % (how, rr.returncode),
                  rr.returncode == 0 and b"Error" not in rr.stderr)
        got = open(ul, encoding="utf-8").read() if os.path.exists(ul) else ""
        check("... and the whole note is kept as written", got.count(whole + "\n") == 2 and got.count("\n") == 4)
        check("the verifier has no Edit", "Edit" not in tools("verifier") and "Write" not in tools("verifier"))
        pc, mac = tools("verifier", windows=True), tools("verifier", windows=False)
        check("Vera on the PC can see whether Godot is running", "Bash(python tools/godot_running.py:*)" in pc and "Bash(tasklist:*)" in pc and "Bash(python:*)" in pc)
        check("the Mac's tools are as written", "Bash(tasklist:*)" not in mac and "Bash(python:*)" not in mac)
        stop = re.compile(r"taskkill|Stop-Process|kill|pkill|wmic|Get-Process|Invoke-|powershell", re.I)
        check("no role may stop or change a process", not any(stop.search(t) for r in CFG["roles"] for w in (True, False) for t in tools(r, w)))
        print("WATCHROLE: " + ("PASS" if not bad else "FAIL: " + "; ".join(bad)))
        return 0 if not bad else 1
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
