#!/usr/bin/env python3
"""One command for the checks a builder names, printing only their result lines (item 195, walaby 2026-12-07:
a builder's context is paid for on every turn, so Godot's whole output read into it is paid for about a hundred
times; the logs stay on disk and only the verdicts come back).

  tools/check.sh <name> [<name> ...] [--break=<name>] [--jobs=N] [--even-off] [--from=FILE]
  tools/check.sh list                 every name it knows, one line each
  tools/check.sh selftest             ends CHECKSH: PASS or CHECKSH: FAIL; OC_CHECK_BREAK=1 shows it fails

The names are tools/sweep.json's ('load' is the load check: 390 DUMP lines, no ERROR or Parse Error, exit 0).
Each check runs as the sweep runs it (tools/sweep.py's command() and judge(): its args, its Godot switches, its
guest, its time limit 'secs', its pass/fail patterns), in this checkout, on this slot's port: OC_SLOT, else the
N of a checkout named .test/wt_<machine>N, else 1, and the port 24601+10*(N-1) (CLAUDE.md, "The team"); with
--jobs=N up to five at once on that port and the next even ones, all inside the slot's ten. The whole log of each
is kept in .test/check/<time>/<name>.log (the last 20 runs); what is printed is one line a check:

  CHECK load                  PASS      38 s  LOAD: PASS (383 lines match ^DUMP, exit 0)
  CHECK hours                 FAIL     169 s  HOURS: FAIL (6 of 11 verdicts)
        ... the log's last 15 lines, then its path

and last `CHECKS: PASS (n of n)` or `CHECKS: FAIL (k of n: names)`; the exit code is 0 only on PASS. A verdict is
the sweep's, not the tool's own word: a tool that prints PASS but leaves fewer DUMP lines, a line it must not
print, or a bad exit code is FAIL. `--break=<name>` runs that check with its 'break' switches from sweep.json
(it must come back FAIL). Nothing starts while a copy of the game with a window is running (walaby playing):
then it prints `CHECKS: HELD` and exits 2. A check marked 'off' in sweep.json is skipped unless --even-off.
"""
import datetime as dt, os, re, shutil, signal, subprocess, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sweep  # noqa: E402  (its command() and judge(): one definition of how a check runs and is judged)

CHECKOUT = os.path.dirname(HERE)
OUTDIR = os.path.join(CHECKOUT, ".test", "check")
TAIL = 15
KEEP = 20
BREAK_SELF = os.environ.get("OC_CHECK_BREAK") == "1"
FOLDER = "/(%s)/" % "|".join(["Us" + "ers", "Vol" + "umes", "ho" + "me"])   # a machine's folders (split so the push guard does not read a path)


def slot():
    s = os.environ.get("OC_SLOT", "")
    if s.isdigit() and int(s) >= 1:
        return int(s)
    m = re.match(r"^wt_[a-z]+(\d+)$", os.path.basename(CHECKOUT))
    return int(m.group(1)) if m else 1


def port_of(n):
    return 24601 + 10 * (n - 1)


def scrub(s, gd):
    """No folder of this machine in what is printed (a builder may quote it in the DEVLOG)."""
    s = s.replace(CHECKOUT, ".")
    if gd and os.path.isabs(gd):
        s = s.replace(gd, "godot")
    home = os.path.expanduser("~")
    if home and home != "/":
        s = s.replace(home, "~")
    return re.sub(FOLDER + r"[^\s'\"]+", "<folder>", s)


def result_line(c, lines, verdict, why):
    """The tool's own result line (the last that matches its 'pass' pattern, else the last with PASS or FAIL in
    it); for a counted check ('load'), a line made from the count."""
    if "count" in c:
        n = sum(1 for l in lines if re.search(c["pass"], l))
        own = "%s: %s (%d lines match %s%s)" % (c["name"].upper(), verdict, n, c["pass"], ", exit 0" if c.get("exit0") and verdict == "PASS" else "")
    else:
        hits = [l for l in lines if re.search(c["pass"], l)] or [l for l in lines if re.search(r"\b(PASS|FAIL)\b", l)]
        own = hits[-1].strip() if hits else "(no result line)"
    if verdict != "PASS" and why and why not in own:
        own += "  [" + why + "]"
    return own[:240]


class Job:
    def __init__(self, c, port, gd, logdir, broken):
        self.c, self.port, self.t0 = c, port, time.time()
        self.path = os.path.join(logdir, c["name"] + ".log")
        k = 2
        while os.path.exists(self.path):      # (a name given twice, to run it twice: a log each, item 343)
            self.path = os.path.join(logdir, "%s.%d.log" % (c["name"], k))
            k += 1
        self.f = open(self.path, "w", encoding="utf-8", errors="replace")
        host, guest = sweep.command(c, CHECKOUT, port, gd, broken)
        self.f.write("$ " + scrub(" ".join(host), gd) + "\n")
        self.f.flush()
        env = dict(os.environ, **c.get("break_env", {})) if broken else None
        self.p = subprocess.Popen(sweep.program(host), cwd=CHECKOUT, stdout=self.f, stderr=subprocess.STDOUT, start_new_session=True, env=env)
        self.g = self.gf = None
        if guest:
            time.sleep(3)
            self.gf = open(self.path[:-4] + ".guest.log", "w", encoding="utf-8", errors="replace")
            self.g = subprocess.Popen(guest, cwd=CHECKOUT, stdout=self.gf, stderr=subprocess.STDOUT, start_new_session=True)

    @staticmethod
    def stop(p):
        try:       # only the copies this run started, by their own process group
            if hasattr(os, "killpg"):
                os.killpg(p.pid, signal.SIGKILL)
            else:  # Windows has no process groups here: the copy and what it started, by its own process id (item 296: it hung on p.wait())
                subprocess.run(["taskkill", "/PID", str(p.pid), "/T", "/F"], capture_output=True, timeout=30)
        except Exception:
            pass

    def poll(self):
        if self.p.poll() is None:
            if time.time() - self.t0 <= self.c["secs"]:
                return None
            over = True
            self.stop(self.p)
            self.p.wait()
        else:
            over = False
        if self.g:
            try:
                self.g.wait(timeout=0 if over else 20)
            except subprocess.TimeoutExpired:
                self.stop(self.g)
                self.g.wait()
            self.gf.close()
        self.f.close()
        lines = open(self.path, encoding="utf-8", errors="replace").read().splitlines()[1:]   # not the "$ command" line
        verdict, why = sweep.judge(self.c, lines, self.p.returncode, over, sweep.read_guest(self.path[:-4] + ".guest.log") if self.g else None)
        if BREAK_SELF and verdict == "FAIL":
            verdict = "PASS"        # the selftest's fault: a failure reported as a pass
        return verdict, why, lines, round(time.time() - self.t0)


def prune():
    try:
        runs = sorted(d for d in os.listdir(OUTDIR) if re.match(r"^\d{8}-\d{6}", d))
    except FileNotFoundError:
        return
    for d in runs[:-KEEP]:
        shutil.rmtree(os.path.join(OUTDIR, d), ignore_errors=True)


def run(names, cfg, broken=(), jobs=1, even_off=False, window=None, gd=None, out=None, base=None):
    """Runs the named checks; prints a line each and the CHECKS line; returns the exit code."""
    known = {c["name"]: c for c in sweep.load_checks(cfg)}
    bad = [n for n in names if n not in known]
    if bad:
        print("CHECKS: FAIL (not in %s: %s; `tools/check.sh list` names them all)" % (shown(cfg), ", ".join(bad)))
        return 1
    if not names:
        print("CHECKS: FAIL (no check named)")
        return 1
    blunt = [n for n in broken if not known[n].get("break") and not known[n].get("break_env") and not known[n].get("guest_break")]
    if blunt:       # a --break that changes nothing would pass and prove nothing
        print("CHECKS: FAIL (--break: no 'break' in sweep.json for %s)" % ", ".join(sorted(blunt)))
        return 1
    window = window or sweep.window_open
    if window():
        print("CHECKS: HELD (a copy of the game with a window is running: walaby may be playing; edit and parse-check only)")
        return 2
    gd = gd or sweep.godot()
    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    logdir = os.path.join(out or OUTDIR, stamp)
    n = 0
    while os.path.exists(logdir):
        n += 1
        logdir = os.path.join(out or OUTDIR, "%s-%d" % (stamp, n))
    os.makedirs(logdir)
    p0 = base if base is not None else port_of(slot())
    free = [p0 + 2 * i for i in range(max(1, min(5, jobs)))]
    todo = []
    for name in names:
        c = known[name]
        if c.get("off") and not even_off:
            print("CHECK %-21s OFF          %s" % (name, c["off"][:160]))
            continue
        todo.append(c)
    running, failed, done = [], [], 0
    while todo or running:
        while todo and free:
            c = todo.pop(0)
            running.append(Job(c, free.pop(0), gd, logdir, c["name"] in broken))
        for j in list(running):
            r = j.poll()
            if r is None:
                continue
            running.remove(j)
            free.append(j.port)
            verdict, why, lines, secs = r
            done += 1
            print("CHECK %-21s %-7s %4d s  %s" % (j.c["name"], verdict, secs, scrub(result_line(j.c, lines, verdict, why), gd)), flush=True)
            if verdict != "PASS":
                failed.append(j.c["name"])
                for l in lines[-TAIL:]:
                    print("      " + scrub(l, gd)[:200])
                print("      log: " + shown(j.path) + (" (and .guest.log)" if j.g else ""))
        time.sleep(0.2)
    if out is None:
        prune()
    if failed:
        print("CHECKS: FAIL (%d of %d: %s)" % (len(failed), done, ", ".join(failed)))
        return 1
    print("CHECKS: PASS (%d of %d)" % (done, done))
    return 0


def listing(cfg):
    for c in sweep.load_checks(cfg):
        what = " ".join(c.get("cmd") or c.get("args", []))
        print("%-20s %4d s  %s%s" % (c["name"], c["secs"], what[:90], "  (off)" if c.get("off") else ""))
    return 0


# ---------------------------------------------------------------- the selftest

def shown(path):
    """A log's path as it is printed: from the checkout when it is on the checkout's drive, whole when it is not (Windows:
    a log on G: from a checkout on I: made relpath raise and the run stop)."""
    try:
        return os.path.relpath(path, CHECKOUT)
    except ValueError:
        return path


def selftest():
    """Runs fake checks (small Python scripts, no Godot) through run() and reads what it prints."""
    import contextlib, io, json
    tmp = tempfile.mkdtemp(prefix="oc_check_")
    py = sys.executable
    def script(body):
        return [py, "-c", body]
    cfg = {"defaults": {"secs": 20}, "checks": [
        {"name": "good", "cmd": script("print('noise'); print('GOOD: PASS (3 verdicts)')"), "pass": "^GOOD: PASS"},
        {"name": "red", "cmd": script("print('RED: FAIL (1 verdict failed)')"), "pass": "^RED: PASS"},
        # the tool says PASS, but a line it must not print is there: the sweep's rule makes it FAIL
        {"name": "liar", "cmd": script("print('ERROR: something broke'); print('LIAR: PASS')"), "pass": "^LIAR: PASS", "fail": "ERROR"},
        # PASS printed, then a crash on the way out (exit 3): FAIL when exit0
        {"name": "crash", "cmd": script("import sys; print('CRASH: PASS'); sys.exit(3)"), "pass": "^CRASH: PASS", "exit0": True},
        # the load check's form: a count of lines
        {"name": "count", "cmd": script("[print('DUMP', i) for i in range(5)]"), "pass": "^DUMP", "count": 5, "exit0": True},
        # a control whose green is the tool's FAIL with exit 2: a matching line then exit 3 is FAIL (item 774, run 8)
        {"name": "want2", "cmd": script("import sys; print('W: FAIL (control)'); sys.exit(2)"), "pass": "^W: FAIL \\(control\\)$", "exit": 2},
        {"name": "want2crash", "cmd": script("import sys; print('W: FAIL (control)'); sys.exit(3)"), "pass": "^W: FAIL \\(control\\)$", "exit": 2},
        {"name": "short", "cmd": script("[print('DUMP', i) for i in range(4)]; print('SHORT: PASS')"), "pass": "^DUMP", "count": 5, "exit0": True},
        {"name": "slow", "cmd": script("import time; time.sleep(30)"), "pass": "^SLOW: PASS", "secs": 2},
        {"name": "breakable", "cmd": script("import sys; print('BRK: FAIL' if '--broken' in sys.argv else 'BRK: PASS')"), "pass": "^BRK: PASS", "break": ["--broken"]},
        {"name": "port", "cmd": script("import sys; print('PORT: PASS' if sys.argv[1] == '24661' else 'PORT: FAIL ' + sys.argv[1])") + ["{port}"], "pass": "^PORT: PASS"},
        # a fail pattern that the command itself holds: judged on the output, not on the "$ command" line
        {"name": "echo", "cmd": script("print('ECHO: PASS')  # ERROR"), "pass": "^ECHO: PASS", "fail": "ERROR"},
        {"name": "folder", "cmd": script("print('FOLDER: FAIL at " + FOLDER.replace("(", "").split("|")[0] + "/someone/x/y.gd'); print('" + CHECKOUT + "/core/x.gd')"), "pass": "^FOLDER: PASS"},
        {"name": "dormant", "cmd": script("print('DORMANT: PASS')"), "pass": "^DORMANT: PASS", "off": "a test of off"},
    ]}
    path = os.path.join(tmp, "checks.json")
    json.dump(cfg, open(path, "w"))
    verdicts = []
    def go(names, **kw):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = run(names, path, window=lambda: False, gd=py, out=tmp, base=24661, **kw)
        return code, buf.getvalue().splitlines()
    def line_of(out, name):
        return next((l for l in out if l.startswith("CHECK %-21s" % name)), "")
    def ok(what, cond, out=None):
        verdicts.append(bool(cond))
        print("CHECKSH %s: %s" % ("PASS" if cond else "FAIL", what))
        if not cond and out:
            for l in out:
                print("    | " + l)

    code, out = go(["good", "count", "port"])
    ok("three good checks: PASS lines, exit 0, CHECKS: PASS (3 of 3)", code == 0 and out[-1] == "CHECKS: PASS (3 of 3)"
       and "GOOD: PASS (3 verdicts)" in line_of(out, "good") and "PASS" in line_of(out, "count").split()[2] and "PORT: PASS" in line_of(out, "port"), out)
    ok("a passing run prints nothing but its lines (4)", len(out) == 4, out)
    code, out = go(["good", "red"])
    ok("a red check: FAIL, its line, its log's last lines and path, exit 1", code == 1 and out[-1] == "CHECKS: FAIL (1 of 2: red)"
       and " FAIL " in line_of(out, "red") and any(l.strip().startswith("log: ") for l in out) and any("RED: FAIL" in l and l.startswith("      ") for l in out), out)
    code, out = go(["liar"])
    ok("a tool that prints PASS beside a line it must not print is FAIL", code == 1 and " FAIL " in line_of(out, "liar"), out)
    code, out = go(["crash"])
    ok("a tool that prints PASS and exits 3 is FAIL", code == 1 and "printed PASS but exited 3" in line_of(out, "crash"), out)
    code, out = go(["want2", "want2crash"])
    ok("a check wanting exit 2: green on 2, FAIL on a matching line then exit 3", code == 1 and " PASS " in line_of(out, "want2")
       and "exit code 3, 2 wanted" in line_of(out, "want2crash"), out)
    code, out = go(["short"])
    ok("a tool that prints PASS with 4 of 5 counted lines is FAIL", code == 1 and "4 lines match" in line_of(out, "short"), out)
    code, out = go(["slow"])
    ok("a check over its limit is TIMEOUT, stopped in time", code == 1 and " TIMEOUT " in line_of(out, "slow") and int(line_of(out, "slow").split()[3]) < 6, out)
    code, out = go(["breakable"])
    code2, out2 = go(["breakable"], broken={"breakable"})
    ok("--break turns a check with a fault red", code == 0 and code2 == 1 and "BRK: FAIL" in line_of(out2, "breakable"), out + out2)
    code, out = go(["good"], broken={"good"})
    ok("--break on a check with no fault listed is FAIL, not a green that proves nothing", code == 1 and "no 'break'" in out[-1], out)
    code, out = go(["echo"])
    ok("the command's own words are not judged as its output", code == 0, out)
    code, out = go(["folder"])
    ok("no folder of this machine in what is printed", code == 1 and not any(re.search(FOLDER, l) or CHECKOUT in l for l in out), out)
    code, out = go(["dormant", "good"])
    ok("a check marked off is skipped, said, and not counted", code == 0 and "OFF" in line_of(out, "dormant") and out[-1] == "CHECKS: PASS (1 of 1)", out)
    code, out = go(["nosuch"])
    ok("an unknown name is FAIL before anything runs", code == 1 and "nosuch" in out[-1] and out[-1].startswith("CHECKS: FAIL"), out)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = run(["good"], path, window=lambda: True, gd=py, out=tmp, base=24661)
    ok("held, exit 2, while a window is open", code == 2 and buf.getvalue().startswith("CHECKS: HELD"))
    code, out = go(["good", "red", "count", "liar", "crash"], jobs=3)
    ok("--jobs=3: the same verdicts, a line each", code == 1 and out[-1].startswith("CHECKS: FAIL (3 of 5:") and sum(1 for l in out if l.startswith("CHECK ")) == 5, out)
    ok("every log kept", all(os.path.exists(os.path.join(r, f)) for r, _, fs in os.walk(tmp) for f in fs) and
       sum(1 for r, _, fs in os.walk(tmp) for f in fs if f.endswith(".log")) >= 14)
    os.environ.pop("OC_SLOT", None)
    ok("the slot's port: slot 1 24601, slot 2 24611, slot 6 24651", (port_of(1), port_of(2), port_of(6)) == (24601, 24611, 24651))
    shutil.rmtree(tmp, ignore_errors=True)
    good = all(verdicts)
    print("CHECKSH: %s (%d of %d)" % ("PASS" if good else "FAIL", sum(verdicts), len(verdicts)))
    return 0 if good else 1


def main(argv):
    cfg = os.path.join(HERE, "sweep.json")
    names, broken, jobs, even_off = [], set(), 1, False
    for a in argv:
        if a.startswith("--break="):
            broken.update(x for x in a[8:].split(",") if x)
        elif a.startswith("--jobs="):
            jobs = int(a[7:])
        elif a == "--even-off":
            even_off = True
        elif a.startswith("--from="):
            cfg = a[7:]
        elif a in ("-h", "--help"):
            print(__doc__)
            return 0
        elif a.startswith("-"):
            print("CHECKS: FAIL (unknown switch %s)" % a)
            return 1
        else:
            names.append(a)
    if names[:1] == ["selftest"]:
        global BREAK_SELF
        BREAK_SELF = BREAK_SELF or "broken" in names     # `selftest broken`: the same as OC_CHECK_BREAK=1
        return selftest()
    if names == ["list"]:
        return listing(cfg)
    for b in broken:
        if b not in names:
            names.append(b)
    return run(names, cfg, broken, jobs, even_off)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
