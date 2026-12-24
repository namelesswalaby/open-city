#!/usr/bin/env python3
"""The sweep: every headless check in tools/sweep.json, run by a script on each new build, on the Mac's spare
cores (walaby, 2026-12-06: "lets make sure we're maximizing our local hardware thru the use of tools that dont
require AI"). It is a script, not a model: it costs nothing.

  tools/sweep.sh                       on a loop, in the main folder (caffeinate -i tools/sweep.sh; Ctrl-C stops it)
  python3 tools/sweep.py loop          the same, without the starter
  python3 tools/sweep.py once          sweep the newest build on origin/main if it has no result yet, then stop
                                       (a build run: the core set and the checks its change asks for, item 812)
  python3 tools/sweep.py pick [<from> [<to>]]  the checks a change (default HEAD~1 to HEAD) asks for, not run
  python3 tools/sweep.py run [<commit>] [--only=a,b] [--break=name] [--out=DIR] [--no-rerun] [--build]
                                       sweep one commit (default origin/main's newest build) now, whatever is saved;
                                       the whole list, or with --build only what its change asks for
  python3 tools/sweep.py show [<commit>] [--core] [--partial | --broken]
                                       one line a check from a saved result (default the newest), the core
                                       checks marked `core`, then "CORE: n of m green"; --core lists only them;
                                       --partial and --broken read the --only and --break runs (item 738)
  python3 tools/sweep.py regrade [<since>]  the saved passes (finished on or after <since>, e.g. 2026-12-07)
                                       that their guest's whole log turns into a FAIL (item 255)
  python3 tools/sweep.py selftest      ends SWEEP: PASS or SWEEP: FAIL; OC_SWEEP_BREAK=1 shows it fails
                                       (OC_SWEEP_BREAK=core: `show --core` lets every check through, and it fails;
                                       OC_SWEEP_BREAK=isolated: a partial or broken run writes the build's result)

The core set is the gate: the checks marked "core": true in sweep.json guard what a player does. A red among
them is a job; a red outside them is reported and waits. The sweep still runs every check.

A check with a guest is judged on both logs: the guest fails it with a line the check must not print, a line of
the check's own with FAIL in it, or, where the check names one ('guest_pass'), no summary (judge_guest).

A build is a commit on origin/main whose subject starts "Iteration N" or "Windows N" (not NOW or STATUS). Each
is checked out in .test/wt_sweep (one checkout, kept between sweeps, so Godot's import cache is kept), its
checks run at nice 19, as many at once as the cores allow (the cores, less what the rest of the machine is
using, less 2), on ports 24701 and up; nothing new starts while tools/godot_running.py sees a copy of the game
with a window (walaby playing). A check marked 'alone' (one that judges time: a frame cost, a fire within
6 s, a drift over a few seconds) runs after all the others, one at a time with nothing of the sweep beside it,
once the machine's load is at most half its cores or after ALONE_WAIT seconds (Iteration 176's busy sweeps
turned these red when the build was fine). A newer build that lands mid-sweep waits until this one is done; then the
newest is taken and the ones between are skipped (their changes are counted in its own).

Item 812 (walaby, 2026-12-22: "I love innovation. go ahead"): a build runs the core set and the checks that guard
the files changed since the last build swept (select: what each check's tool names, and sweep.json's "guards" hand
list), a BUILD run; a check it does not run keeps its last red, or its last green if that ran in the last 24 h, and is
otherwise NOT RUN, never green. From 01:00 the whole list runs once on the newest build, a NIGHT run (night_step),
and it gives way to any newer build, going on with what it has left after it. The result is .test/sweep/<commit>.json: each check PASS,
FAIL, TIMEOUT or OFF, its seconds and the last 30 lines of its log (whole logs in .test/sweep/logs/). A run with
--only goes to .test/sweep/partial/ and one with --break to .test/sweep/break/ instead, so neither is taken for the
build's result (item 738).

A check that passed in the last sweep that ran it and fails now is run once more: failing again it is
"regressed" (with the commit it last passed at), and tools/manage.py shows it under "Needs attention" and
queues one [bea] item for it, once; passing, it is "flaky" and nothing is queued. `--break=<name>` runs that
check with its 'break' args from sweep.json, to show the whole chain goes red.
"""
import datetime as dt, json, os, re, shutil, signal, subprocess, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
HEADING = re.compile(r"^(Iteration|Windows) \d+\b")
PORT0 = 24701
TAIL = 30
ALONE_WAIT = 600        # the longest an 'alone' check waits for the machine to quiet down before it runs anyway
BREAK_SELF = os.environ.get("OC_SWEEP_BREAK") == "1"


def main_root():
    try:
        common = subprocess.run(["git", "rev-parse", "--git-common-dir"], cwd=HERE, capture_output=True, text=True, timeout=30).stdout.strip()
        if common:
            return os.path.dirname(os.path.abspath(os.path.join(HERE, common)))
    except Exception:
        pass
    return os.path.dirname(HERE)


ROOT = main_root()
OUT = os.path.join(ROOT, ".test", "sweep")
WT = os.path.join(ROOT, ".test", "wt_sweep")


def now():
    return dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def log(msg):
    os.makedirs(OUT, exist_ok=True)
    line = "%s %s" % (now(), msg)
    print(line, flush=True)
    with open(os.path.join(OUT, "sweep.log"), "a", encoding="utf-8") as f:
        f.write(line + "\n")


def git(*args, cwd=None, timeout=120):
    return subprocess.run(["git"] + list(args), cwd=cwd or ROOT, capture_output=True, text=True, timeout=timeout)


def godot():
    for p in (os.environ.get("GODOT"), shutil.which("godot"), "/Applications/Godot.app/Contents/MacOS/Godot"):
        if p and os.path.exists(p):
            return p
    return "godot"


# ---------------------------------------------------------------- the list

def load_checks(path, only=None):
    cfg = json.load(open(path, encoding="utf-8"))
    d = cfg.get("defaults", {})
    out = []
    for c in cfg["checks"]:
        x = dict(d)
        x.update(c)
        if only and x["name"] not in only:
            continue
        out.append(x)
    return out


PROGRAM_DIRS = ("/opt/homebrew/bin", "/usr/local/bin")   # Homebrew's, which a shell started by ssh or a loop has not on PATH


def program(argv, dirs=PROGRAM_DIRS):
    """argv with its program found (item 415): `twocopy` runs `pwsh`, which Homebrew puts where a sweep started
    without a login shell (the Mac mini's, by ssh) does not look, and then `nice` ended it in 2 s with no line
    saying why. On PATH, else in Homebrew's folders; if nowhere, a Python line that says so in the check's log."""
    if argv and argv[0] == "python3":      # item 712: the running Python, so one sweep.json serves a machine with only `python`
        return [sys.executable] + argv[1:]
    if not argv or "/" in argv[0] or shutil.which(argv[0]):
        return argv
    if os.environ.get("OC_SWEEP_BREAK") == "program":      # the fault sweep_program shows is caught: PATH only, as before
        dirs = ()
    for d in dirs:
        p = os.path.join(d, argv[0])
        if os.path.isfile(p) and os.access(p, os.X_OK):
            return [p] + argv[1:]
    msg = "CHECK RUNNER: the program '%s' is not on this machine (looked on PATH and in %s), so this check did not start" % (argv[0], ", ".join(dirs))
    return [sys.executable, "-c", "import sys; print(%r); sys.exit(127)" % msg]


def command(c, wt, port, gd, broken=False):
    """(host argv, guest argv or None) for a check."""
    # a fault is one switch, or a list of switches made together (check_earth's nest needs --on=: Iteration 293)
    extra = [x for a in c.get("break", []) for x in (a if isinstance(a, list) else [a])] if broken else []
    if "cmd" in c:      # a script's break is its own switches, after its command (Iteration 293: they were dropped)
        return [a.replace("{godot}", gd).replace("{port}", str(port)) for a in c["cmd"] + extra], None
    pre = list(c.get("godot", []))      # Godot's own switches, before `--` (e.g. --fixed-fps 60: Iteration 232)
    host = [gd, "--headless"] + pre + ["--path", wt, "--", "--port=%d" % port] + c["args"] + extra
    gextra = list(c.get("guest_break", [])) if broken else []     # a fault made on the guest (item 408: playinfo_guest)
    guest = [gd, "--headless"] + pre + ["--path", wt, "--", "--port=%d" % port, "--join=127.0.0.1"] + c["guest"] + gextra if c.get("guest") else None
    return host, guest


# A check's printed verdict: "NAME: PASS" or "NAME: FAIL" at the start of a line, NAME in capitals and perhaps
# a part's name or a bracket after it ("SOAK TRIM", "RBTRAFFIC abreast", "CARFIRE (flame only)").
VERDICT = re.compile(r"^[A-Z][A-Z0-9_\-]*(?:(?: [A-Za-z0-9_\-]+)| \([^)]*\))*: (PASS|FAIL)\b")


def disagreement(c, lines, code):
    """Why the printed verdict and the exit code disagree, or "" when they agree or either is missing. A check
    that names its 'exit' code and ends with it has said what it wants, and that is no disagreement."""
    if code is None or ("exit" in c and code == c["exit"]):
        return ""
    said = [(m.group(1), l) for m, l in ((VERDICT.match(l), l) for l in lines) if m]
    passed = [l for w, l in said if w == "PASS"]
    failed = [l for w, l in said if w == "FAIL"]
    if code != 0 and passed:
        return "printed PASS but exited %s: %s" % (code, (failed or passed)[0][:120])
    if code == 0 and failed and os.environ.get("OC_SWEEP_BREAK") != "agree":
        return "printed FAIL but exited 0: the check must quit non-zero on FAIL: %s" % failed[0][:120]
    return ""


def judge(c, lines, code, timed_out, guest=None):
    """PASS, FAIL or TIMEOUT, and why; `guest` the guest's log lines, when the check has a guest."""
    if timed_out:
        return "TIMEOUT", "over its %d s" % c["secs"]
    pat = re.compile(c["pass"])
    n = sum(1 for l in lines if pat.search(l))
    want = c.get("count", 1)
    if c.get("fail"):
        bad = [l for l in lines if re.search(c["fail"], l)]
        if bad:
            return "FAIL", "a line it must not print: " + bad[0][:160]
    why = disagreement(c, lines, code)
    if why:
        return "FAIL", why
    if c.get("exit0") and code != 0:
        return "FAIL", "exit code %s" % code
    if "exit" in c and code != c["exit"]:     # a control whose green is the tool's own FAIL: that verdict's code, never a crash's (item 774, run 8)
        return "FAIL", "exit code %s, %s wanted" % (code, c["exit"])
    if (n != want) if "count" in c else (n < want):
        last = [l for l in lines if re.search(r"\b(FAIL|PASS)\b", l)]
        return "FAIL", ("%d lines match %s, %d wanted" % (n, c["pass"], want)) + ("; " + last[-1][:160] if last else "")
    if c.get("order") and os.environ.get("OC_SWEEP_BREAK") != "order":     # item 781, run 3: lines wanted one after another
        i = 0
        for k, o in enumerate(c["order"]):
            while i < len(lines) and not re.search(o, lines[i]):
                i += 1
            if i >= len(lines):
                return "FAIL", "no line matching %s%s" % (o, " after one matching " + c["order"][k - 1] if k else "")
            i += 1
    if guest is not None:
        return judge_guest(c, guest)
    return "PASS", ""


def tool_name(c):
    """The word a check's tool starts its lines with: FOOTSTEPS for a pass pattern '^FOOTSTEPS: PASS'."""
    m = re.match(r"^\^?([A-Z][A-Z0-9_]*)", c.get("pass", ""))
    return m.group(1) if m else None


def judge_guest(c, lines):
    """A guest's log (item 255: Vera found the guest's own F3 failing on every footsteps run, and the sweep never
    looking at the guest's log). It fails the run when it prints a line the check must not print (its 'fail'),
    a line of the check's own with FAIL in it (FOOTSTEPS guest FAIL ...), or, having begun the check's lines
    (FOOTSTEPS guest ok ...), ends without the summary its check names ('guest_pass'). Item 205: a summary is wanted
    only where sweep.json names one; most guests print no PASS line of their own ("WORLD guest: 2 checks, 0 failed",
    "HOURS guest: done"; the host judges what they report), and wanting one turned 34 checks red at Iteration 457.
    A guest whose check names no summary is judged by 'fail' and its own FAIL lines alone."""
    if c.get("fail"):
        bad = [l for l in lines if re.search(c["fail"], l)]
        if bad:
            return "FAIL", "the guest printed a line it must not print: " + bad[0][:150]
    name = tool_name(c)
    own = [l for l in lines if name and re.match(r"^%s\b" % name, l)]
    failed = [l for l in own if re.search(r"\bFAIL\b", l)]
    if failed:
        return "FAIL", "the guest: " + failed[0][:160]
    if c.get("guest_pass"):
        if not any(re.search(c["guest_pass"], l) for l in lines):
            return "FAIL", "the guest printed no line matching %s%s" % (c["guest_pass"], "; its last: " + lines[-1][:120] if lines else "")
    return "PASS", ""


def read_guest(path):
    """A guest's log lines, or None when it has none."""
    try:
        return open(path, encoding="utf-8", errors="replace").read().splitlines()
    except OSError:
        return None


def regrade(out=None, since=""):
    """The saved sweeps (finished on or after `since`) judged again with their guests' logs: the checks that flip.
    A saved result keeps only its host's tail, so a check is judged again from its whole logs on disk."""
    out = out or OUT
    checks = {c["name"]: c for c in load_checks(os.path.join(HERE, "sweep.json"))}
    flips = []
    for r in results(out):
        if r.get("finished", "") < since or r.get("broken"):
            continue
        for name, x in sorted(r.get("checks", {}).items()):
            c = checks.get(name)
            if not c or not c.get("guest") or x.get("verdict") != "PASS":
                continue
            d = os.path.join(out, "logs", r["commit"][:7])
            g = os.path.join(d, "again", name + ".guest.log") if x.get("flaky") else os.path.join(d, name + ".guest.log")
            lines = read_guest(g)
            if lines is None:
                continue
            v, why = judge_guest(c, lines)
            if v != "PASS":
                flips.append((r["commit"][:7], r.get("finished", ""), name, why))
    return flips


# ---------------------------------------------------------------- the machine

def window_open():
    """A copy of Godot or the game with a window is running: walaby may be playing."""
    try:
        sys.path.insert(0, HERE)
        import godot_running
        return any(godot_running.kind(cmd) == "game" for _, cmd in godot_running.listing() if is_godot(cmd))
    except Exception as e:
        log("SWEEP: could not look for a window (%s); holding" % e)
        return True


def is_godot(cmd):
    """The program itself is Godot or the game, not another program whose words name Godot (a Claude session's
    prompt names it, and godot_running.py's listing takes it in: 2026-12-06, five of them listed as tests)."""
    exe = re.split(r" -", cmd or "", 1)[0].rstrip()
    return re.match(r"(?i)^(godot|opencity)", os.path.basename(exe)) is not None


def capacity(cores, load, mine):
    """How many cores the sweep may fill: the cores, less the rest of the machine's load, less 2; at least 1."""
    others = max(0.0, load - mine)
    return max(1, int(cores - others - 2))


class Run:
    def __init__(self, c, port, wt, gd, logdir, broken):
        self.c, self.port, self.t0, self.load = c, port, time.time(), None
        self.path = os.path.join(logdir, c["name"] + ".log")
        self.f = open(self.path, "w", encoding="utf-8", errors="replace")
        host, guest = command(c, wt, port, gd, broken)
        self.f.write("$ " + " ".join(host).replace(wt, ".test/wt_sweep").replace(gd, "godot") + "\n")   # no folder of this machine in a tail that may be posted
        self.f.flush()
        nice = ["nice", "-n", "19"] if shutil.which("nice") else []   # (no nice on a Windows PATH outside Git's shell)
        env = dict(os.environ, **c.get("break_env", {})) if broken else None   # a selftest's break is a variable (OC_X_BREAK=1)
        self.p = subprocess.Popen(nice + program(host), cwd=wt, stdout=self.f, stderr=subprocess.STDOUT, start_new_session=True, env=env)
        self.g = None
        if guest:
            time.sleep(3)
            self.gpath = self.path[:-4] + ".guest.log"
            self.gf = open(self.gpath, "w", encoding="utf-8", errors="replace")
            self.g = subprocess.Popen(nice + guest, cwd=wt, stdout=self.gf, stderr=subprocess.STDOUT, start_new_session=True)

    def stop(self, p):
        # only the copies this sweep started: by their own process group, or on Windows (no process groups, no SIGKILL:
        # os.killpg raised, was swallowed, and a timed-out copy ran on to its end) by their own process id and its tree
        try:
            if os.name == "nt":
                subprocess.run(["taskkill", "/PID", str(p.pid), "/T", "/F"], capture_output=True, timeout=30)
            else:
                os.killpg(p.pid, signal.SIGKILL)
        except Exception:
            pass

    def poll(self):
        """None while running, else the result."""
        if self.p.poll() is not None:
            over = False
        else:
            over = time.time() - self.t0 > self.c["secs"]
            if not over:
                return None
            self.stop(self.p)
            self.p.wait()
        if self.g:
            if self.g.poll() is None:
                try:
                    self.g.wait(timeout=20)
                except subprocess.TimeoutExpired:
                    self.stop(self.g)
                    self.g.wait()
            self.gf.close()
        self.f.close()
        lines = open(self.path, encoding="utf-8", errors="replace").read().splitlines()
        verdict, why = judge(self.c, lines, self.p.returncode, over, read_guest(self.gpath) if self.g else None)
        return {"verdict": verdict, "why": why, "seconds": round(time.time() - self.t0), "tail": lines[-TAIL:], "log": os.path.relpath(self.path, ROOT)}


def quiet_enough(cores, load):
    """May an 'alone' check start: the machine's load (the sweep's own gone by then) at most half its cores."""
    return load <= cores / 2.0


def expected(checks, earlier):
    """{name: seconds it took in the last sweep that ran it whole} from earlier sweeps, oldest first; a check never
    run is given its time limit. The scheduler starts the longest first by this, not by the limit (Iteration 232:
    shells, 210 s every sweep under the default limit of 300, started 14 minutes in and was the last to end)."""
    est = {c["name"]: c["secs"] for c in checks}
    for r in earlier:
        if r.get("broken"):
            continue
        for n, x in r.get("checks", {}).items():
            if n in est and x.get("verdict") in ("PASS", "FAIL") and x.get("seconds") and not x.get("carried"):
                est[n] = x["seconds"]
    return est


def run_all(checks, wt, logdir, broken=(), cores=None, sleep=2, window=window_open, load=None, alone_wait=None, est=None, stop=None):
    """Run each check, as many at once as the cores allow, longest first (by est, its seconds last time, else its
    limit); then the 'alone' ones (those that judge time: frame costs, a fire within 6 s), one at a time with
    nothing else of the sweep beside them, each waiting up to alone_wait seconds for the rest of the machine to
    quiet down. Returns {name: result}. `stop` (item 812: the night's list gives way to a new build) is asked each
    turn: when it says so, the checks running are stopped and left out of the result, and nothing more starts."""
    os.makedirs(logdir, exist_ok=True)
    gd = godot()
    cores = cores or os.cpu_count() or 4
    load = load or (lambda: os.getloadavg()[0])
    alone_wait = ALONE_WAIT if alone_wait is None else alone_wait
    est = est or {}
    order = lambda c: (-est.get(c["name"], c["secs"]), -c.get("weight", 1))
    todo = sorted([c for c in checks if not c.get("alone")], key=order)
    last = sorted([c for c in checks if c.get("alone")], key=order)
    running, done, free_ports = [], {}, list(range(PORT0, PORT0 + 400, 2))
    held = False
    waited = None
    since = [0.0]
    def hold(on):
        """A window opened (on) or closed: log it, with how long the sweep was held (Iteration 232: the holds were
        logged when they began and never when they ended, so what they cost could not be read)."""
        if on:
            since[0] = time.time()
            log("SWEEP: a copy of the game with a window is running: starting nothing until it closes")
            return True
        log("SWEEP: the window closed: held %d s" % (time.time() - since[0]))
        return False
    while todo or running or last:
        if stop and stop():
            for r in running:
                r.stop(r.p)
                if r.g:
                    r.stop(r.g)
            log("SWEEP: stopped for a newer build: %d running stopped, %d not started" % (len(running), len(todo) + len(last)))
            break
        if not todo and not running:
            # the alone part: one check, nothing of the sweep beside it
            if window():
                held = held or hold(True)
                time.sleep(sleep)
                continue
            held = held and hold(False)
            waited = waited if waited is not None else time.time()
            if not quiet_enough(cores, load()) and time.time() - waited < alone_wait:
                time.sleep(sleep)
                continue
            c = last.pop(0)
            busy = round(load(), 1)
            log("SWEEP: %-22s alone (load %.1f on %d cores, after %d s waiting)" % (c["name"], busy, cores, time.time() - waited))
            waited = None
            r = Run(c, free_ports.pop(0), wt, gd, logdir, c["name"] in broken)
            r.load = busy
            running.append(r)
        for r in list(running):
            res = r.poll()
            if res is not None:
                running.remove(r)
                free_ports.append(r.port)
                if r.c.get("alone"):
                    res["alone"] = True
                    res["load"] = r.load
                done[r.c["name"]] = res
                log("SWEEP: %-22s %s (%d s)%s" % (r.c["name"], res["verdict"], res["seconds"], " " + res["why"] if res["why"] else ""))
        if todo:
            if window():
                held = held or hold(True)
            else:
                held = held and hold(False)
                mine = sum(r.c.get("weight", 1) for r in running)
                room = capacity(cores, load(), mine) - mine
                while todo and (room >= todo[0].get("weight", 1) or not running):
                    c = todo.pop(0)
                    running.append(Run(c, free_ports.pop(0), wt, gd, logdir, c["name"] in broken))
                    room -= c.get("weight", 1)
        time.sleep(sleep)
    return done


# ---------------------------------------------------------------- the results

def results(out=None):
    """Every saved sweep, oldest first."""
    out = out or OUT
    rs = []
    if os.path.isdir(out):
        for f in os.listdir(out):
            if re.match(r"^[0-9a-f]{40}\.json$", f):
                try:
                    rs.append(json.load(open(os.path.join(out, f), encoding="utf-8")))
                except Exception:
                    pass
    return sorted(rs, key=lambda r: r.get("finished", ""))


def history_of(name, earlier):
    """(the verdict the last sweep that ran it gave, the commit it last passed at) from earlier sweeps, oldest first."""
    last, passed = None, None
    for r in earlier:
        if r.get("broken"):            # a sweep with a check broken on purpose says nothing about the build
            continue
        x = r.get("checks", {}).get(name)
        if not x or x["verdict"] in ("OFF", "NOT RUN") or x.get("carried"):   # item 812: a carried verdict is not a run
            continue
        last = x["verdict"]
        if x["verdict"] == "PASS":
            passed = r["commit"]
    return last, passed


def needs_rerun(name, first, earlier):
    last, _ = history_of(name, earlier)
    return first["verdict"] in ("FAIL", "TIMEOUT") and last == "PASS"


def settle(name, first, rerun, earlier):
    """The check's entry after its rerun: regressed (failed twice, passed before), flaky (the rerun passed)."""
    _, passed = history_of(name, earlier)
    x = dict(first)
    if rerun is None:
        return x
    x["rerun"] = {k: rerun[k] for k in ("verdict", "why", "seconds")}
    if rerun["verdict"] == "PASS":
        x.update(verdict="PASS", flaky=True, why="failed once (%s), passed when run again" % first["why"])
    else:
        x.update(regressed=True, last_pass=passed)
    return x


def summary(checks):
    """N of M passing (M every check not left out), the red, the regressed, the flaky and (item 812) those a build run
    did not run and has no verdict of the day for: NOT RUN is neither green nor red."""
    on = {k: v for k, v in checks.items() if v["verdict"] != "OFF"}
    return {"passing": sum(1 for v in on.values() if v["verdict"] == "PASS"), "total": len(on),
            "red": sorted(k for k, v in on.items() if v["verdict"] not in ("PASS", "NOT RUN")),
            "not_run": sorted(k for k, v in on.items() if v["verdict"] == "NOT RUN"),
            "regressed": sorted(k for k, v in on.items() if v.get("regressed")),
            "flaky": sorted(k for k, v in on.items() if v.get("flaky"))}


# ---------------------------------------------------------------- the builds

def builds(ref="origin/main", n=200):
    """[(hash, subject)] of builds on ref, newest first."""
    out = git("log", "--format=%H\t%s", "-n", str(n), ref).stdout
    return [tuple(l.split("\t", 1)) for l in out.splitlines() if "\t" in l and HEADING.match(l.split("\t", 1)[1])]


def checkout(commit):
    if not os.path.isdir(WT):
        git("worktree", "prune")
        r = git("worktree", "add", "-q", "--detach", WT, commit, timeout=600)
        if r.returncode:
            raise RuntimeError("could not make .test/wt_sweep: " + r.stderr.strip()[:200])
    else:
        r = git("checkout", "-q", "--detach", "--force", commit, cwd=WT, timeout=600)
        if r.returncode:
            raise RuntimeError("could not check out %s: %s" % (commit[:7], r.stderr.strip()[:200]))
    # Godot's import first, so the checks do not each start one (and a scene block's models are there)
    try:
        subprocess.run(["nice", "-n", "19", godot(), "--headless", "--path", WT, "--import"], cwd=WT,
                       capture_output=True, timeout=600)
    except subprocess.TimeoutExpired:
        log("SWEEP: the import ran over 600 s; going on")


# Item 738: only a full run of a build takes its place. A run with checks broken on purpose (--break) writes
# out/break/<commit>.json, a run of some checks (--only) out/partial/<commit>.json, each with its logs beside it; only
# a full run writes out/<commit>.json, the file once() and tools/manage.py read. So a partial or broken run never makes
# or changes a build's result, and once() still sweeps that build in full. running.json is taken away however the run
# ends (and its error goes on as it was). Files saved before item 738 are left as they are: a top-level file with
# "only" or "broken" set is one of those.
# OC_SWEEP_BREAK=isolated restores the single path (the selftest fails).
def result_dir(out, only=None, broken=()):
    """Where a run's result and logs go: out itself for a full run, out/break or out/partial for the others. A run
    given both --break and --only is a broken run."""
    if os.environ.get("OC_SWEEP_BREAK") == "isolated":
        return out
    return os.path.join(out, "break") if broken else os.path.join(out, "partial") if only else out


def swept(commit, out=None):
    """Has <commit> a full run's result? once() sweeps a build only when it has not."""
    return os.path.exists(os.path.join(out or OUT, commit + ".json"))


def sweep(commit, subject="", only=None, broken=(), out=None, rerun=True, cores=None, kind="full"):
    out = out or OUT
    os.makedirs(out, exist_ok=True)
    running = os.path.join(out, "running.json")
    with open(running, "w", encoding="utf-8") as f:
        json.dump({"commit": commit, "subject": subject, "started": now()}, f)
    try:
        return sweep_run(commit, subject, only, broken, out, rerun, cores, kind)
    finally:
        try:
            os.remove(running)
        except OSError:
            pass


def sweep_run(commit, subject, only, broken, out, rerun, cores, kind="full"):
    t0 = time.time()
    started = now()
    base = result_dir(out, only, broken)
    os.makedirs(base, exist_ok=True)
    log("SWEEP: %s %s: checking out%s" % (commit[:7], subject[:60], " (broken: %s)" % ", ".join(sorted(broken)) if broken
                                           else " (partial: %s)" % ", ".join(sorted(only)) if only else ""))
    checkout(commit)
    lst = os.path.join(WT, "tools", "sweep.json")
    checks = load_checks(lst if os.path.exists(lst) else os.path.join(HERE, "sweep.json"), only)   # a build from before the sweep: today's list
    for c in checks:
        if "cmd" in c and not c.get("off") and c["cmd"][1:2] and c["cmd"][1].startswith("tools/") and not os.path.exists(os.path.join(WT, c["cmd"][1])):
            c["off"] = "not in this build"
    on = [c for c in checks if not c.get("off")]
    earlier = [r for r in results(out) if r.get("commit") != commit]
    since, picked = None, None
    if kind == "build" and not only and not broken:    # item 812: the core set and what this build's change asks for
        since = last_build_swept(commit, out)
        if since is None:
            kind = "full"
            log("SWEEP: %s: no earlier build swept to count its change from: the whole list" % commit[:7])
        else:
            changed = changed_files(since, commit)
            picked = select(checks, changed, WT, hand_list(lst), changed_entries(since, commit))
            on = [c for c in on if c["name"] in picked]
            log("SWEEP: %s: a build run: %d files changed since %s; the core set and %d checks they ask for" % (
                commit[:7], len(changed), since[:7], sum(1 for v in picked.values() if v != "core")))
    elif kind == "build":
        kind = "full"
    log("SWEEP: %s: %d checks (%d left out), %d cores" % (commit[:7], len(on), len(checks) - len(on), cores or os.cpu_count()))
    logdir = os.path.join(base, "logs", commit[:7])
    first = run_all(on, WT, logdir, broken, cores, est=expected(on, earlier))
    again = [c for c in on if rerun and needs_rerun(c["name"], first[c["name"]], earlier)]
    second = {}
    if again:
        log("SWEEP: %d passed last time and failed now; running them once more: %s" % (len(again), ", ".join(c["name"] for c in again)))
        second = run_all(again, WT, os.path.join(logdir, "again"), broken, cores)
    res = {c["name"]: settle(c["name"], first[c["name"]], second.get(c["name"]), earlier) for c in on}
    for c in checks:
        if c.get("off"):
            res[c["name"]] = {"verdict": "OFF", "why": c["off"], "seconds": 0, "tail": []}
        elif c["name"] not in res:     # item 812: a build run left it to the night
            res[c["name"]] = carry(c["name"], earlier)
        elif picked:
            res[c["name"]]["picked"] = picked[c["name"]]
        res[c["name"]]["lane"] = c.get("lane", "Mac")
    r = {"commit": commit, "subject": subject, "started": started, "finished": now(), "seconds": round(time.time() - t0),
         "cores": cores or os.cpu_count(), "broken": sorted(broken), "only": sorted(only) if only else None, "checks": res,
         "kind": kind if not (only or broken) else "partial" if not broken else "broken", "since": since}
    r.update(summary(res))
    path = os.path.join(base, commit + ".json")
    json.dump(r, open(path, "w", encoding="utf-8"), indent=1)
    log("SWEEP: %s done in %d min: %d of %d passing%s%s" % (commit[:7], r["seconds"] // 60, r["passing"], r["total"],
        "; red: " + ", ".join(r["red"]) if r["red"] else "", "; regressed: " + ", ".join(r["regressed"]) if r["regressed"] else ""))
    return r


# ---------------------------------------------------------------- which checks a build's change asks for (item 812)
# walaby, 2026-12-22: "I love innovation. go ahead". A build runs the core set and the checks that guard the files it
# changed; the whole list runs once a night (night_step). A check guards: its tool (a script's file; for a Godot
# check, the files the game's dispatcher (main.gd) loads in its switch's block), the files that tool names, the files a
# scene or script of the tools folder it names names in turn (one step further), the game script and data folder
# named like it (the traffic check: traffic.gd and the traffic folder), and sweep.json's hand list ("guards": glob to
# names) where that is not enough. A name with a pattern in it (a street file's name made with %s) or a folder guards
# all under it. Too broad to tell anything (a whole mod, all the game's scripts, the dispatcher every Godot check
# runs through) is left out: the core set covers those. OC_SWEEP_BREAK=match: no file matches anything (the selftest fails).
PATH_RE = re.compile(r"(?:res://)?\b((?:core|mods|tools|art)/[A-Za-z0-9_./%<>{}*-]*)")
BROAD = ("core/", "core/main.gd", "core/blocks/", "mods/", "mods/base/", "tools/", "art/", "art/data/", "mods/base/maps/")
# the list itself is read by many tools; a change to it asks for the checks whose entries changed (changed_entries)
# and those sweep.json's hand list names, not for every tool that mentions it
BROAD += ("tools/sweep.json",)
GENERIC = {"--host", "--solo", "--map", "--join", "--mod-root", "--no-capture", "--weather", "--world-folder", "--rule",
           "--dump", "--port", "--keep-perimeter", "--spawn-unclear", "--title", "--host-until-alone"}
_read_cache = {}


def _read(path):
    if path not in _read_cache:
        try:
            _read_cache[path] = open(path, encoding="utf-8", errors="replace").read()
        except OSError:
            _read_cache[path] = None
    return _read_cache[path]


def named_paths(text, wt):
    """The project files a text names, as globs: a whole path as it is, a pattern or a folder as all under it."""
    out = set()
    for m in PATH_RE.finditer(text or ""):
        p = m.group(1)
        cut = re.split(r"[%<{*]", p)[0]
        if cut != p or p.endswith("/") or os.path.isdir(os.path.join(wt, p.rstrip("./"))):
            cut = cut if cut != p else p.rstrip(".") + ("" if p.endswith("/") else "/")
            if any(b.startswith(cut) for b in BROAD) or cut.count("/") < 1:
                continue
            out.add(cut + "*")
        else:
            p = p.rstrip(".,")
            if p not in BROAD and "." in os.path.basename(p):
                out.add(p)
    return out


def handlers(wt):
    """[(how, switch, paths)] from core/main.gd: each `arg == "--x"` / `arg.begins_with("--x")` that opens a block (not
    the long list that only says a switch is a tool's), with the files its block names."""
    src = _read(os.path.join(wt, "core", "main.gd")) or ""
    lines = src.splitlines()
    out = []
    for i, l in enumerate(lines):
        if len(l) > 400 or not re.match(r"^\s*(el)?if\b.*\barg\b", l):
            continue
        keys = [("==", k) for k in re.findall(r'\barg == "(--[\w-]+(?:=[\w-]*)?)"', l)]
        keys += [("begins", k) for k in re.findall(r'\barg\.begins_with\("(--[\w-]+=?)"\)', l)]
        if not keys:
            continue
        ind = len(l) - len(l.lstrip("\t "))
        j = i + 1
        while j < len(lines) and (not lines[j].strip() or len(lines[j]) - len(lines[j].lstrip("\t ")) > ind):
            j += 1
        paths = named_paths("\n".join(lines[i:j]), wt)
        out += [(how, k, paths) for how, k in keys]
    return out


def guards(c, wt, hs=None):
    """The globs of the files check c guards (see above)."""
    hs = handlers(wt) if hs is None else hs
    first = set()
    for a in list(c.get("cmd", [])) + list(c.get("godot", [])) + list(c.get("args", [])) + list(c.get("guest", [])):
        if isinstance(a, str):
            first |= named_paths(a, wt)
    for a in list(c.get("args", [])) + list(c.get("guest", [])):
        if isinstance(a, str) and a.startswith("--autotest="):     # a tool started by its name (core/main.gd, _run_tool)
            first.add("tools/%s.gd" % a.split("=", 1)[1])
            continue
        if not isinstance(a, str) or not a.startswith("--") or a.split("=", 1)[0] in GENERIC:
            continue
        for how, k, paths in hs:
            if (a == k or a.split("=", 1)[0] == k) if how == "==" else a.startswith(k):
                first |= paths
    seen, out, step = set(), set(first), set(first)
    for depth in range(2):              # the tool, what it names, and what a tools/ scene or script it names names
        nxt = set()
        for p in step:
            if p in seen or "*" in p or not p.startswith("tools/") or (depth and not p.endswith((".gd", ".tscn"))):
                continue
            seen.add(p)
            nxt |= named_paths(_read(os.path.join(wt, p)), wt)
        nxt -= out
        out |= nxt
        step = nxt
    # by name: a check, or its tool, named like a game script or a data folder guards it
    stems = {c["name"], c["name"].split("_")[0]} | {os.path.splitext(os.path.basename(p))[0] for p in first if p.startswith("tools/")}
    for st in stems:
        if len(st) >= 4:
            out |= {"core/%s.gd" % st, "mods/base/%s/*" % st}
    return out


def guarded(path, globs):
    import fnmatch
    return any(path == g or fnmatch.fnmatchcase(path, g) for g in globs)


def select(checks, changed, wt, hand=None, entries_changed=()):
    """{name: why} of the checks a build that changed these files runs: the core set, the checks whose files it
    changed, the hand list's, and the checks whose own entry in sweep.json it changed."""
    hand = hand or {}
    pick = {c["name"]: "core" for c in checks if c.get("core") and not c.get("off")}
    if os.environ.get("OC_SWEEP_BREAK") == "match":
        return pick
    names = {c["name"] for c in checks if not c.get("off")}
    for n in entries_changed:
        if n in names:
            pick.setdefault(n, "its entry in sweep.json changed")
    hs = handlers(wt)
    for c in checks:
        if c["name"] in pick or c.get("off"):
            continue
        g = guards(c, wt, hs)
        hit = [f for f in changed if guarded(f, g)]
        if hit:
            pick[c["name"]] = "guards " + ", ".join(hit[:3]) + (" and %d more" % (len(hit) - 3) if len(hit) > 3 else "")
    for glob_, ns in hand.items():
        hit = [f for f in changed if guarded(f, [glob_])]
        for n in ns if hit else []:
            if n in names:
                pick.setdefault(n, "the hand list: %s" % hit[0])
    return pick


def hand_list(path):
    try:
        return {k: v for k, v in json.load(open(path, encoding="utf-8")).get("guards", {}).items() if not k.startswith("_")}
    except (OSError, ValueError):
        return {}


def changed_entries(base, commit):
    """The names of the checks whose entry in tools/sweep.json differs between two commits (a new check is one)."""
    def entries(ref):
        try:
            return {c["name"]: c for c in json.loads(git("show", "%s:tools/sweep.json" % ref).stdout).get("checks", [])}
        except ValueError:
            return {}
    a, b = entries(base), entries(commit)
    return sorted(n for n in b if a.get(n) != b[n])


def changed_files(base, commit):
    return [l for l in git("diff", "--name-only", base, commit).stdout.splitlines() if l]


def last_build_swept(commit, out=None):
    """The newest build swept before <commit> that is its ancestor: what this build's change is counted from."""
    for r in reversed(results(out)):
        h = r.get("commit", "")
        if h and h != commit and git("merge-base", "--is-ancestor", h, commit).returncode == 0:
            return h
    return None


def carry(name, earlier, hours=24):
    """A check a build did not run: its last real verdict, carried. A red is carried whatever its age (the job stays a
    job); a green only if run within `hours` (a check not run that day is never shown green): else NOT RUN."""
    for r in reversed(earlier):
        if r.get("broken"):
            continue
        x = r.get("checks", {}).get(name)
        if not x or x.get("carried") or x["verdict"] in ("OFF", "NOT RUN"):
            continue
        at = x.get("at") or r.get("finished", "")
        fresh = at >= (dt.datetime.now() - dt.timedelta(hours=hours)).strftime("%Y-%m-%d %H:%M:%S")
        if x["verdict"] != "PASS" or fresh:
            y = {k: x[k] for k in ("verdict", "why", "seconds", "tail", "log") if k in x}
            y.update(carried=x.get("at_commit") or r["commit"], at=at)
            return y
        break
    return {"verdict": "NOT RUN", "why": "this build's change asks nothing of it, and it has not run in the last %d h" % hours,
            "seconds": 0, "tail": []}


def core_names(path=None):
    """The gate: the checks sweep.json marks "core": true (and has not left out), in its order."""
    return [c["name"] for c in load_checks(path or os.path.join(HERE, "sweep.json")) if c.get("core") and "off" not in c]


def core_view(checks, core, only=True):
    """(the names to list, how many core checks are green, how many there are) for a saved result's checks. A core
    check the result does not hold (not run, or left out when it was made) is listed NOT RUN and is not green."""
    names = sorted(set(checks) | set(core))
    if only and os.environ.get("OC_SWEEP_BREAK") != "core":     # the fault the selftest shows is caught: no filter
        names = [n for n in names if n in core]
    return names, sum(1 for n in core if checks.get(n, {}).get("verdict") == "PASS"), len(core)


def by_chance(c, v):
    """What is known of a red check that goes red by chance on one line of its own (its "by_chance" in sweep.json: the line, how often, why). It
    stays red and is counted: the words only send the reader to the log, to see whether it was that line and no other."""
    if not c or not c.get("by_chance") or v.get("verdict") not in ("FAIL", "TIMEOUT"):
        return ""
    k = c["by_chance"]
    return "      KNOWN to go red by chance on one line, \"%s\" (%s): look in its log that it is that one and no other. Not run again until green. %s" % (k["line"], k["seen"], k["why"])


def show(r, core=None, only_core=False):
    known = {c["name"]: c for c in load_checks(os.path.join(HERE, "sweep.json"))}
    core = core_names() if core is None else core
    names, green, total = core_view(r["checks"], core, only_core)
    print("SWEEP %s (%s) %s to %s, %d min: %d of %d passing" % (r["commit"][:7], r.get("subject", "")[:60], r["started"], r["finished"], r["seconds"] // 60, r["passing"], r["total"]))
    if r.get("broken"):         # item 738: not the build's result
        print("  BROKEN on purpose (%s): a demonstration, not this build's result" % ", ".join(r["broken"]))
    if r.get("only"):
        print("  PARTIAL (only %s): not this build's result" % ", ".join(r["only"]))
    print("  " + kind_line(r))
    for k in names:
        v = r["checks"].get(k) or {"verdict": "NOT RUN", "seconds": 0, "why": "a core check this result does not hold"}
        tag = " core" if k in core and not only_core else ""
        tag += " alone (load %.1f)" % v.get("load", 0) if v.get("alone") else ""
        tag += " REGRESSED (last passed at %s)" % (v.get("last_pass") or "?")[:7] if v.get("regressed") else " flaky" if v.get("flaky") else ""
        tag += " carried from %s, run %s" % (v["carried"][:7], v.get("at", "?")[:16]) if v.get("carried") else ""
        print("  %-22s %-7s %5d s%s %s" % (k, v["verdict"], v["seconds"], tag, v.get("why", "")[:120]))
        if by_chance(known.get(k), v):
            print(by_chance(known.get(k), v))
    red = [n for n in core if r["checks"].get(n, {}).get("verdict") != "PASS"]
    print("CORE: %d of %d green%s" % (green, total, "; red: " + ", ".join(red) if red else ""))


def kind_line(r):
    """Item 812: which kind of run a result is, in words."""
    k = r.get("kind", "full")
    cs = r.get("checks", {}).values()
    ran = sum(1 for v in cs if v["verdict"] not in ("OFF", "NOT RUN") and not v.get("carried"))
    if k == "build":
        asked = sum(1 for v in cs if v.get("picked") not in (None, "core"))
        return ("BUILD run: the core set and %d checks this build's change asks for (since %s), %d run; %d carried from "
                "earlier runs, %d NOT RUN (never counted green)" % (asked, (r.get("since") or "?")[:7], ran,
                sum(1 for v in cs if v.get("carried")), sum(1 for v in cs if v["verdict"] == "NOT RUN")))
    if k == "night":
        return "NIGHT run: the whole list, %d run, from %s" % (ran, r.get("started", "?")[:16])
    return "%s run: %d checks run" % (k.upper(), ran)


def once():
    git("fetch", "-q", "origin")
    b = builds()
    if not b:
        return None
    h, s = b[0]
    if swept(h):
        return None
    return sweep(h, s, kind="build")


# ---------------------------------------------------------------- the night's whole list (item 812)
# From NIGHT_HOUR the whole list runs once on the newest build. It gives way to a newer build: the checks running are
# stopped, the build's own run goes first, and the night's list goes on, with what it has not done, on the newest
# build. What it has done is kept in out/night.json; when the list is done, its result is out/<newest>.json, kind
# "night", each check saying the build it ran on where that is not the result's.
NIGHT_HOUR = 1


def night_file(out=None):
    return os.path.join(out or OUT, "night.json")


def night_due(out=None, clock=None):
    """Today's date when the night's list is due and not yet done, else None."""
    t = clock or dt.datetime.now()
    if t.hour < NIGHT_HOUR:
        return None
    day = t.strftime("%Y-%m-%d")
    try:
        st = json.load(open(night_file(out), encoding="utf-8"))
    except (OSError, ValueError):
        st = {}
    return None if st.get("date") == day and st.get("complete") else day


def newer_build(than, every=60):
    """A stop for run_all: true once a build newer than `than` with no result is on origin (looked at each minute)."""
    seen = [0.0, False]
    def ask():
        if not seen[1] and time.time() - seen[0] >= every:
            seen[0] = time.time()
            git("fetch", "-q", "origin")
            b = builds()
            seen[1] = bool(b) and b[0][0] != than and not swept(b[0][0])
        return seen[1]
    return ask


def night_step(out=None, cores=None, stop=None, clock=None):
    """Run (or go on with) the night's whole list on the newest build; its result when done, else None."""
    out = out or OUT
    day = night_due(out, clock)
    if not day:
        return None
    b = builds()
    if not b:
        return None
    h, s = b[0]
    try:
        st = json.load(open(night_file(out), encoding="utf-8"))
    except (OSError, ValueError):
        st = {}
    if st.get("date") != day:
        st = {"date": day, "started": now(), "done": {}}
    elif st.get("commit") and st["commit"] != h:
        # item 812, run 2 (Codex): a verdict is about the build it ran on. Resumed on a newer build, what the night did
        # on the older one says nothing of this one (its load may now fail): the list starts over on the newest.
        log("SWEEP: the night's list moves from %s to %s: its %d checks done there are run again" % (
            st["commit"][:7], h[:7], len(st["done"])))
        st = {"date": day, "started": now(), "done": {}, "restarts": st.get("restarts", 0) + 1}
    if not os.path.isdir(WT) or git("rev-parse", "HEAD", cwd=WT).stdout.strip() != h:
        checkout(h)
    lst = os.path.join(WT, "tools", "sweep.json")
    checks = load_checks(lst if os.path.exists(lst) else os.path.join(HERE, "sweep.json"))
    on = [c for c in checks if not c.get("off")]
    todo = [c for c in on if c["name"] not in st["done"]]
    earlier = [r for r in results(out) if r.get("commit") != h]
    log("SWEEP: the night's list for %s on %s: %d of %d checks left" % (day, h[:7], len(todo), len(on)))
    got = run_all(todo, WT, os.path.join(out, "logs", "night_" + day), cores=cores, est=expected(todo, earlier),
                  stop=stop or newer_build(h))
    for n, x in got.items():
        x.update(at_commit=h, at=now())
        st["done"][n] = x
    st["commit"] = h
    json.dump(st, open(night_file(out), "w", encoding="utf-8"), indent=1)
    if any(c["name"] not in st["done"] for c in on):
        return None
    res = {}
    for c in checks:
        x = {"verdict": "OFF", "why": c["off"], "seconds": 0, "tail": []} if c.get("off") else dict(st["done"][c["name"]])
        x["lane"] = c.get("lane", "Mac")
        res[c["name"]] = x
    r = {"commit": h, "subject": s, "started": st["started"], "finished": now(), "seconds": 0, "cores": cores or os.cpu_count(),
         "broken": [], "only": None, "checks": res, "kind": "night", "since": None}
    r["seconds"] = round((dt.datetime.now() - dt.datetime.strptime(st["started"], "%Y-%m-%d %H:%M:%S")).total_seconds())
    r.update(summary(res))
    json.dump(r, open(os.path.join(out, h + ".json"), "w", encoding="utf-8"), indent=1)
    st["complete"] = True
    json.dump(st, open(night_file(out), "w", encoding="utf-8"), indent=1)
    log("SWEEP: the night's list for %s done on %s: %d of %d passing%s" % (day, h[:7], r["passing"], r["total"],
        "; red: " + ", ".join(r["red"]) if r["red"] else ""))
    return r


def postcards():
    """Item 391: once a night (from 03:00), the postcards in the build's checkout; the page is in the main
    folder's .test/postcards/. tools/postcards.py skips itself while a copy with a window is open, and tries
    again the next minute; one already taken today is not taken again."""
    if not (3 <= time.localtime().tm_hour < 7) or not os.path.isfile(os.path.join(WT, "tools", "postcards.py")):
        return
    if os.path.isfile(os.path.join(ROOT, ".test", "postcards", time.strftime("%Y-%m-%d"), "manifest.json")):
        return
    try:
        r = subprocess.run(["python3", os.path.join(WT, "tools", "postcards.py"), "--if-due", "--port=24791"],
                           cwd=WT, capture_output=True, text=True, timeout=1500)
        last = (r.stdout.strip().splitlines() or ["(nothing said)"])[-1]
        if not last.startswith("POSTCARDS: SKIPPED"):
            log("SWEEP: postcards: %s" % last)
    except Exception as e:
        log("SWEEP: postcards failed: %s" % str(e)[:200])


def loop():
    run_copy = os.path.abspath(__file__)
    lock = os.path.join(ROOT, ".test", "sweep.lock")
    os.makedirs(os.path.dirname(lock), exist_ok=True)
    try:
        os.mkdir(lock)
    except FileExistsError:
        try:
            pid = int(open(os.path.join(lock, "pid")).read())
            os.kill(pid, 0)
            print("SWEEP: already running (pid %d)" % pid)
            return 1
        except (OSError, ValueError):
            pass
    open(os.path.join(lock, "pid"), "w").write(str(os.getpid()))
    log("SWEEP: started (pid %d): every new build on origin/main, looked at each minute" % os.getpid())
    try:
        while True:
            try:
                if once() is None:       # item 812: a new build first; the night's list only when none waits
                    night_step()
            except Exception as e:
                log("SWEEP: the sweep failed: %s" % str(e)[:200])
            postcards()
            time.sleep(60)
            git("fetch", "-q", "origin")
            new = git("show", "origin/main:tools/sweep.py").stdout
            if new and new != open(run_copy, encoding="utf-8").read():
                log("SWEEP: a new tools/sweep.py is on origin: restarting with it")
                shutil.rmtree(lock, ignore_errors=True)
                os.execvp("bash", ["bash", os.path.join(ROOT, ".test", "sweep_run", "sweep.sh")])
    finally:
        shutil.rmtree(lock, ignore_errors=True)


def lane_faults(checks, now_text):
    """Item 737: [(check, lane)] for each check whose lane (default "Mac") has no '## Queue for the <lane> (' heading
    in NOW.md's text, case counted: tools/manage.py queues a red at the top of its lane's queue, and a lane written
    "pc" or "P" had sent the reds nowhere."""
    return [(c["name"], c.get("lane", "Mac")) for c in checks
            if not re.search(r"^## Queue for the " + re.escape(c.get("lane", "Mac")) + r" \(", now_text, re.M)]


# ---------------------------------------------------------------- the selftest

def pick_checks(check, checks):
    """Item 812's controls: what a build's change asks for, on this checkout's own files and list; a build run's
    result (kinds, carried and NOT RUN); the night's list, giving way to a newer build and going on after it."""
    global checkout, run_all, WT, builds, last_build_swept, changed_files, changed_entries
    wt = os.path.dirname(HERE)
    hand = hand_list(os.path.join(HERE, "sweep.json"))
    on = {c["name"] for c in checks if not c.get("off")}
    core = {c["name"] for c in checks if c.get("core") and not c.get("off")}
    signs = select(checks, ["mods/base/street/sign.json"], wt, hand)
    glb = select(checks, ["mods/base/models/" + "sign.glb"], wt, hand)
    check("a build that changes only signs runs the core set and the signs' check, not the whole list (%d of %d)" % (len(signs), len(on)),
          core | {"signs"} <= set(signs) and core | {"signs"} <= set(glb) and len(signs) < len(on) / 2)
    people = select(checks, ["core/" + "figure.gd"], wt, hand)
    want = {"wardrobe", "clothes", "hours_people", "weathers_people", "brawl", "sitpeople"}
    check("a build that changes the figure runs the core set and the people's checks, not the whole list (%d of %d; missing %s)" % (
          len(people), len(on), ", ".join(sorted(want - set(people))) or "none"), core | want <= set(people) and len(people) < len(on) / 2)
    check("a build that changes only the DEVLOG runs the core set alone", set(select(checks, ["DEVLOG.md"], wt, hand)) == core)
    check("a check whose entry in sweep.json changed is run", "signs" in select(checks, [], wt, {}, ["signs"]))
    check("the dispatcher and the whole base mod guard nothing by name", not named_paths('"res://core/' + 'main.gd" mods/base/ res://mods/base/%s.json', wt))
    check("a pattern guards all under it", guarded("mods/base/street/sign.json", named_paths("res://mods/base/" + "street/%s.json", wt)))
    # a build run's result: core and the asked-for run, the rest carried (a red always, a green of the last 24 h) or NOT RUN
    keep = (checkout, run_all, WT, builds, last_build_swept, changed_files, changed_entries)
    out = tempfile.mkdtemp()
    seen = []
    def stand_in(cs, wt_, logdir, broken=(), cores=None, stop=None, **_):
        got = {}
        for c in cs:
            if stop and stop():
                break
            seen.append(c["name"])
            got[c["name"]] = {"verdict": "PASS", "why": "", "seconds": 1, "tail": []}
        return got
    try:
        checkout, run_all, WT = (lambda commit: None), stand_in, wt      # this checkout stands for the build's: never checked out
        old = (dt.datetime.now() - dt.timedelta(hours=30)).strftime("%Y-%m-%d %H:%M:%S")
        P = lambda: {"verdict": "PASS", "why": "", "seconds": 5, "tail": []}
        rest = sorted(on - core - {"signs"})
        fresh_g, old_g, old_r = rest[0], rest[1], rest[2]
        a = "a8120" * 8
        prior = {"commit": a, "subject": "Iteration 1", "started": old, "finished": now(), "kind": "night", "broken": [], "only": None,
                 "checks": {fresh_g: P(), old_g: dict(P(), at=old), old_r: dict(P(), verdict="FAIL", why="x", at=old)}}
        json.dump(prior, open(os.path.join(out, a + ".json"), "w"))
        last_build_swept = lambda commit, out=None: a
        changed_files = lambda base, commit: ["mods/base/street/sign.json"]
        changed_entries = lambda base, commit: []
        b = "b8120" * 8
        r = sweep(b, "Iteration 2 (x): signs", out=out, rerun=False, kind="build")
        x = r["checks"]
        check("a build run runs the core set and what its change asks for, nothing else (item 812)",
              set(seen) == set(select(checks, ["mods/base/street/sign.json"], wt, hand)) and r["kind"] == "build" and r["since"] == a)
        check("a check it did not run: green of the last 24 h carried, an older green NOT RUN, a red carried whatever its age",
              x[fresh_g]["verdict"] == "PASS" and x[fresh_g]["carried"] == a and x[old_g]["verdict"] == "NOT RUN"
              and x[old_r]["verdict"] == "FAIL" and x[old_r]["carried"] == a)
        check("NOT RUN is neither green nor red: not passing, not in red, listed as not run",
              old_g in r["not_run"] and old_g not in r["red"] and old_r in r["red"] and r["passing"] < r["total"])
        check("a carried verdict is not a run: history and the order skip it",
              history_of(fresh_g, [r]) == (None, None) and expected([{"name": fresh_g, "secs": 77}], [r]) == {fresh_g: 77})
        buf = __import__("io").StringIO()
        so, sys.stdout = sys.stdout, buf
        try:
            show(r, core=sorted(core))
        finally:
            sys.stdout = so
        said = buf.getvalue()
        check("show says a build run is one, and marks the carried and the NOT RUN",
              "BUILD run: the core set and" in said and "carried from a8120a8" in said and "NOT RUN" in said)
        # the night's list: not before 01:00; gives way to a newer build; goes on and ends with all of it
        seen.clear()
        n_ = "c8120" * 8
        builds = lambda ref="origin/main", n=200: [(n_, "Iteration 3 (x): night")]
        at = lambda h: dt.datetime.now().replace(hour=h, minute=5)
        check("the night's list is not run before 01:00", night_step(out, stop=lambda: False, clock=at(0)) is None and not seen)
        calls = []
        def give_way():
            calls.append(1)
            return len(calls) > 5
        r1 = night_step(out, stop=give_way, clock=at(1))
        st = json.load(open(night_file(out)))
        check("a newer build stops the night's list: no result yet, what it did kept",
              r1 is None and len(seen) == 5 and len(st["done"]) == 5 and not st.get("complete") and not swept(n_, out))
        r2 = night_step(out, stop=lambda: False, clock=at(2))
        check("the night's list goes on with what is left and its result is the whole list, kind night",
              r2 is not None and len(seen) == len(on) and len(set(seen)) == len(on) and r2["kind"] == "night"
              and not r2["not_run"] and r2["passing"] == len(on) and swept(n_, out))
        check("done once a night", night_due(out, at(3)) is None and night_step(out, stop=lambda: False, clock=at(4)) is None)
        # item 812, run 2 (Codex): start on A, pass load, give way; B's build fails load; resume on B: B's red stands
        out2 = tempfile.mkdtemp()
        try:
            A, B = "a8121" * 8, "b8121" * 8
            cur = [A]
            def on_build(cs, wt_, logdir, broken=(), cores=None, stop=None, **_):
                got = {}
                for c in cs:
                    if stop and stop():
                        break
                    seen.append((cur[0], c["name"]))
                    bad_ = c["name"] == "load" and cur[0] == B
                    got[c["name"]] = {"verdict": "FAIL" if bad_ else "PASS", "why": "x" if bad_ else "", "seconds": 1, "tail": []}
                return got
            run_all, checkout = on_build, (lambda commit: cur.__setitem__(0, commit))
            builds = lambda ref="origin/main", n=200: [(cur[0], "Iteration 4 (x): night")]
            seen.clear()
            calls.clear()
            ra = night_step(out2, stop=give_way, clock=at(1))
            done_a = json.load(open(night_file(out2)))["done"]
            builds = lambda ref="origin/main", n=200: [(B, "Iteration 5 (x): breaks load")]
            rb = on_build([c for c in checks if c["name"] == "load"], wt, out2)
            json.dump({"commit": B, "subject": "Iteration 5", "started": now(), "finished": now(), "kind": "build", "broken": [],
                       "only": None, "checks": rb}, open(os.path.join(out2, B + ".json"), "w"))
            r3 = night_step(out2, stop=lambda: False, clock=at(2))
            x3 = (r3 or {}).get("checks", {})
            check("a night resumed on a newer build keeps that build's red: load FAIL on B, not A's PASS (item 812, run 2)",
                  ra is None and done_a.get("load", {}).get("verdict") == "PASS" and r3 is not None and r3["commit"] == B
                  and x3.get("load", {}).get("verdict") == "FAIL" and "load" in r3["red"]
                  and all(v.get("at_commit") == B for v in x3.values() if v["verdict"] != "OFF"))
            check("and the night's list on B is the whole list, run on B",
                  {n for (s_, n) in seen if s_ == B} >= on and r3["kind"] == "night")
        finally:
            shutil.rmtree(out2, ignore_errors=True)
    finally:
        checkout, run_all, WT, builds, last_build_swept, changed_files, changed_entries = keep
        shutil.rmtree(out, ignore_errors=True)


def isolation_checks(check):
    """Item 738's controls: sweep() in a folder of its own, with a stand-in for the checkout and the runner (no Godot,
    no git): (a) a partial run, (b) a broken run, each leaving out/<sha>.json absent, once() willing and
    tools/manage.py's sweep_latest() with no result; (c) neither changes a full result already there, byte for byte;
    (d) OC_SWEEP_BREAK=isolated (the single path) fails (a) to (c)."""
    global checkout, run_all, WT
    sys.path.insert(0, HERE)
    import manage
    keep = (checkout, run_all, WT)
    seen = []
    def stand_in(checks, wt, logdir, broken=(), cores=None, **_):
        seen.append((sorted(c["name"] for c in checks), sorted(broken), logdir))
        return {c["name"]: {"verdict": "PASS", "why": "", "seconds": 1, "tail": []} for c in checks}
    out = tempfile.mkdtemp()
    try:
        checkout, run_all, WT = (lambda commit: None), stand_in, os.path.join(out, "no_checkout")
        names = [c["name"] for c in load_checks(os.path.join(HERE, "sweep.json")) if not c.get("off") and "cmd" not in c]
        one, two = names[0], names[1]
        top = lambda sha: os.path.join(out, sha + ".json")
        clean = lambda sha: (not os.path.exists(top(sha)) and not swept(sha, out) and manage.sweep_latest(out) == (None, None)
                             and not os.path.exists(os.path.join(out, "running.json")))
        a, b, c = "a7380" * 8, "b7380" * 8, "c7380" * 8
        ra = sweep(a, "Windows 1 (x): a", only={one}, out=out, rerun=False)
        check("(a) a partial run writes out/partial/<sha>.json and its logs beside it (item 738)",
              os.path.isfile(os.path.join(out, "partial", a + ".json")) and seen[-1][2] == os.path.join(out, "partial", "logs", a[:7]))
        check("(a) after a partial run out/<sha>.json is absent, once() would sweep it, sweep_latest() has no result, running.json gone (item 738)", clean(a))
        rb = sweep(b, "Windows 2 (x): b", broken={one}, out=out, rerun=False)
        check("(b) a broken run writes out/break/<sha>.json, broken as asked (item 738)",
              os.path.isfile(os.path.join(out, "break", b + ".json")) and seen[-1][1] == [one] and seen[-1][2] == os.path.join(out, "break", "logs", b[:7]))
        check("(b) after a broken run out/<sha>.json is absent, once() would sweep it, sweep_latest() has no result, running.json gone (item 738)", clean(b))
        sweep(c, "Windows 3 (x): c", out=out, rerun=False)
        full = open(top(c), "rb").read() if os.path.isfile(top(c)) else b""
        got = manage.sweep_latest(out)[0]
        check("a full run writes out/<sha>.json, which once() skips and sweep_latest() reads (item 738)",
              bool(full) and swept(c, out) and got is not None and got["commit"] == c and got["only"] is None and not got["broken"])
        sweep(c, "Windows 3 (x): c", only={two}, out=out, rerun=False)
        sweep(c, "Windows 3 (x): c", broken={two}, out=out, rerun=False)
        check("(c) a partial and a broken run after a full one leave its out/<sha>.json byte for byte, and sweep_latest() still reads it (item 738)",
              os.path.isfile(top(c)) and open(top(c), "rb").read() == full and manage.sweep_latest(out)[0] == got
              and not os.path.exists(os.path.join(out, "running.json")))
        boom = RuntimeError("stand-in: the runner failed")
        def fails(checks, wt, logdir, broken=(), cores=None, **_):
            raise boom
        run_all, caught, marked = fails, None, []
        lg = log
        def log_marked(msg):            # running.json is there while the run is under way
            marked.append(os.path.exists(os.path.join(out, "running.json")))
            lg(msg)
        globals()["log"] = log_marked
        try:
            sweep("d7380" * 8, "Windows 4 (x): d", out=out)
        except RuntimeError as e:
            caught = e
        finally:
            globals()["log"] = lg
            run_all = stand_in
        check("a run whose runner raises after running.json is written leaves no running.json, and its own error goes on, unchanged (item 738)",
              any(marked) and caught is boom and str(caught) == "stand-in: the runner failed"
              and not os.path.exists(os.path.join(out, "running.json")) and not swept("d7380" * 8, out))
        e_ = "e7380" * 8
        sweep(e_, "Windows 5 (x): e", only={one, two}, broken={one}, out=out, rerun=False)
        check("a run given both --only and --break is a broken run: out/break/<sha>.json only, not out/partial/ nor out/<sha>.json (item 738)",
              os.path.isfile(os.path.join(out, "break", e_ + ".json")) and not os.path.exists(os.path.join(out, "partial", e_ + ".json"))
              and not os.path.exists(top(e_)) and seen[-1][0] == sorted({one, two}) and seen[-1][1] == [one]
              and seen[-1][2] == os.path.join(out, "break", "logs", e_[:7]))
        buf = __import__("io").StringIO()
        so, sys.stdout = sys.stdout, buf
        try:
            for r in (ra, rb, got or ra):
                show(r, core=[])
        finally:
            sys.stdout = so
        said = buf.getvalue()
        check("show labels a partial result PARTIAL and a broken one BROKEN, and a full one neither (item 738)",
              said.count("PARTIAL (only %s)" % one) == 1 and said.count("BROKEN on purpose (%s)" % one) == 1
              and "PARTIAL" not in said.split("SWEEP " + c[:7])[1] and "BROKEN" not in said.split("SWEEP " + c[:7])[1])
    finally:
        checkout, run_all, WT = keep
        shutil.rmtree(out, ignore_errors=True)


def selftest():
    global OUT
    bad = []
    def check(name, ok):
        if not ok:
            bad.append(name)
    OUT = tempfile.mkdtemp()           # its log lines go to a folder of its own, not the real sweep's log
    checks = load_checks(os.path.join(HERE, "sweep.json"))
    names = [c["name"] for c in checks]
    check("names are one each", len(names) == len(set(names)))
    check("every check says what passes and how long", all(c.get("pass") and c.get("secs") for c in checks))
    check("no check carries a port of its own", not any(a == "--port" or a.startswith("--port=")
                                                         for c in checks for a in c.get("args", [])))   # (not --portlessons: item 297)
    check("no check needs a window: every Godot run is headless", all("--headless" in command(c, "/w", 1, "g")[0] for c in checks if "args" in c))
    check("no check runs a window-only tool", not any(a in ("--pad", "--ui", "--title", "--crowd", "--playtest") for c in checks for a in c.get("args", [])))
    check("each left-out check says why", all(isinstance(c.get("off"), str) and c["off"] for c in checks if "off" in c))
    # item 737: every check's lane is a queue's heading in NOW.md, written as the heading writes it
    try:
        now_md = open(os.path.join(os.path.dirname(HERE), "NOW.md"), encoding="utf-8").read()
    except OSError:
        now_md = None
    lf = lane_faults(checks, now_md) if now_md is not None else [("NOW.md", "not found")]
    check("every check's lane has a '## Queue for the <lane> (' heading in NOW.md (%s)" % (
        ", ".join("`%s` lane `%s`" % x for x in lf) or "all match"), not lf)
    qs = "## Queue for the Mac (Claudia), in order\n\n## Queue for the PC (Claude), in order\n"
    check("a lane written 'pc' or 'P' matches no queue heading; 'PC' and the default 'Mac' do (item 737)",
          lane_faults([{"name": "a", "lane": "pc"}, {"name": "b", "lane": "P"}, {"name": "c", "lane": "PC"}, {"name": "d"}], qs)
          == [("a", "pc"), ("b", "P")])
    h, g = command({"name": "b", "args": ["--host", "--blood"], "guest": ["--blood"]}, "/w", 24703, "god")
    check("a guest joins its host's port", g == ["god", "--headless", "--path", "/w", "--", "--port=24703", "--join=127.0.0.1", "--blood"] and "--port=24703" in h)
    h2, _ = command({"name": "k", "args": ["--host", "--kerbs"], "break": ["--kerbs-none"]}, "/w", 1, "g", broken=True)
    check("--break adds the check's own break", h2[-1] == "--kerbs-none")
    h3, _ = command({"name": "m", "cmd": ["python3", "tools/mod.py", "--port={port}"], "break": ["--break=horn"]}, "/w", 7, "g", broken=True)
    h4, _ = command({"name": "m", "cmd": ["python3", "tools/mod.py", "--port={port}"], "break": ["--break=horn"]}, "/w", 7, "g")
    check("a script's break is put after its command, and only when broken", h3 == ["python3", "tools/mod.py", "--port=7", "--break=horn"] and h4 == h3[:-1])
    h5, _ = command({"name": "e", "cmd": ["python3", "e.py"], "break": ["--break=a", ["--break=b", "--on=x"]]}, "/w", 7, "g", broken=True)
    check("a fault of several switches is put in whole", h5 == ["python3", "e.py", "--break=a", "--break=b", "--on=x"])
    # a script's program is found off PATH too, and one that is nowhere says so in the log (item 415: twocopy's pwsh)
    tmpd = tempfile.mkdtemp()
    fake = os.path.join(tmpd, "oc_fake_prog_415")
    open(fake, "w").write("#!/bin/sh\necho hi\n")
    os.chmod(fake, 0o755)
    found = program(["oc_fake_prog_415", "-x"], dirs=(tmpd,))
    gone = program(["oc_no_such_prog_415", "-x"], dirs=(tmpd,))
    said = subprocess.run(gone, capture_output=True, text=True, timeout=30)
    shutil.rmtree(tmpd, ignore_errors=True)
    check("a script's program is found in Homebrew's folders when not on PATH; one found nowhere prints why and exits 127 (item 415)",
          found == [fake, "-x"] and program(["python3", "a"]) == [sys.executable, "a"] and program(["/bin/sh"]) == ["/bin/sh"]
          and said.returncode == 127 and "'oc_no_such_prog_415' is not on this machine" in said.stdout)
    gb = {"name": "p", "args": ["--host"], "guest": ["--p"], "guest_break": ["--p-break=pos"]}
    h6, g6 = command(gb, "/w", 7, "g", broken=True)
    _, g7 = command(gb, "/w", 7, "g")
    check("a guest_break goes to the guest only, and only when broken (item 408)", g6[-1] == "--p-break=pos" and "--p-break=pos" not in h6 and g7 == g6[:-1])
    # a variable reaches the host's Popen only, so a Godot check may carry one when it has no guest (Iteration 402's remap)
    check("every check with a break can be broken: switches on a Godot check or a script, a variable on a script or a Godot check with no guest",
          all(isinstance(c.get("break", []), list) and isinstance(c.get("break_env", {}), dict) and ("cmd" in c or not c.get("break_env") or not c.get("guest")) for c in checks))
    c = {"name": "x", "pass": "^X: PASS", "secs": 10}
    check("a PASS line passes", judge(c, ["a", "X: PASS (3 verdicts)"], 0, False)[0] == "PASS")
    check("no PASS line fails", judge(c, ["X: FAIL (2 of 3)"], 0, False)[0] == "FAIL")
    check("a time-out is a TIMEOUT", judge(c, ["X: PASS"], -9, True)[0] == "TIMEOUT")
    # the printed verdict and the exit code must agree, on every check, with exit0 or without it
    v, why = judge(c, ["X: PASS"], 1, False)
    check("a made PASS that exits 1 fails, and says so", v == "FAIL" and why.startswith("printed PASS but exited 1"))
    v, why = judge(c, ["X: FAIL (2 of 3)"], 0, False)
    check("a made FAIL that exits 0 fails with the class named", v == "FAIL" and why.startswith("printed FAIL but exited 0: the check must quit non-zero on FAIL"))
    check("a part's FAIL beside the wanted PASS, exit 0, fails", judge(c, ["X part: FAIL", "X: PASS"], 0, False)[0] == "FAIL")
    check("a FAIL that exits 1 keeps its old reason", judge(c, ["X: FAIL (2 of 3)"], 1, False)[1].startswith("0 lines"))
    check("a crash with no verdict line keeps its old reason", judge(dict(c, exit0=True), ["boom"], 134, False) == ("FAIL", "exit code 134"))
    check("a named exit code is no disagreement", judge({"name": "w", "pass": "^W: FAIL", "exit": 2, "secs": 1}, ["W: FAIL (control)", "W part: PASS"], 2, False) == ("PASS", ""))
    check("an exit code not known judges by the words alone", judge(c, ["X: PASS"], None, False) == ("PASS", ""))
    # the guest's log (item 255)
    fs = {"name": "footsteps", "pass": "^FOOTSTEPS: PASS", "fail": "ERROR|Parse Error", "secs": 10}
    host = ["FOOTSTEPS ok F3 wood", "FOOTSTEPS: PASS"]
    check("a guest's FAIL line fails the run", judge(fs, host, 0, False, ["FOOTSTEPS guest ok F1", "FOOTSTEPS guest FAIL F3 tiles: walking 0 steps", "FOOTSTEPS guest: PASS"])[0] == "FAIL")
    check("a guest that ends without the summary its check names fails the run", judge(dict(fs, guest_pass="^FOOTSTEPS guest: PASS"), host, 0, False, ["FOOTSTEPS guest ok F1", "FOOTSTEPS guest ok F3 wood"])[0] == "FAIL")
    check("a guest whose check names no summary passes on its own lines (item 205: WORLD guest: 2 checks, 0 failed)",
          judge({"name": "world", "pass": "^WORLD: PASS", "secs": 10}, ["WORLD: PASS"], 0, False, ["WORLD guest: 2 checks, 0 failed", "BAKE AHEAD: x"]) == ("PASS", ""))
    check("a guest's ERROR line fails the run", judge(fs, host, 0, False, ["FOOTSTEPS guest ok F1", "ERROR: The multiplayer instance isn't currently active.", "FOOTSTEPS guest: PASS"])[0] == "FAIL")
    check("a guest with its summary passes", judge(fs, host, 0, False, ["FOOTSTEPS guest ok F1", "FOOTSTEPS guest: PASS"]) == ("PASS", ""))
    check("a guest that prints nothing of its own passes, and no guest at all", judge(fs, host, 0, False, ["BAKE AHEAD: x"])[0] == "PASS" and judge(fs, host, 0, False)[0] == "PASS")
    check("a guest summary a check names is wanted", judge(dict(fs, guest_pass="^FOOTSTEPS guest: PASS"), host, 0, False, ["BAKE"])[0] == "FAIL")
    check("a host's own failure still comes first", judge(fs, ["FOOTSTEPS: FAIL (1)"], 0, False, ["FOOTSTEPS guest: PASS"])[1].startswith("printed FAIL but exited 0"))
    ld = {"name": "load", "pass": "^DUMP", "count": 3, "fail": "ERROR|Parse Error", "exit0": True, "secs": 10}
    # item 781, run 3: the movie checks want the probe sounding, then a WAV hushed, then none left, in that order
    for mv in [c for c in checks if c["name"] in ("town_day_movie", "town_day_movie_bare")]:
        probe = "TOWNDAY probe: a WAV sounding before the quit"
        hush = "QUIT hush: 9 players held a playback, 3 of them WAV (quarry_belt.wav x3); all stopped; the metro's 0 queued and 0 sounding; cars none; draining 0.5 s"
        end = "QUIT at the end: 0 players still hold a playback"
        good = ["x", probe, hush, end]
        made = {"no probe": ([hush, end], 0), "no end count": ([probe, hush], 0), "hush only": ([hush], 0),
                "1 left": ([probe, hush, "QUIT at the end: 1 players still hold a playback (quarry_belt.wav)"], 0),
                "a leak": (good + ["WARNING: ObjectDB instances leaked at exit", "ERROR: 1 resources still in use at exit"], 0),
                "zero WAV": ([probe, hush.replace("3 of them WAV", "0 of them WAV"), end], 0),
                "exit 1": (good, 1), "probe NOTHING": ([probe.replace("a WAV", "NOTHING"), hush, end], 0),
                "out of order": ([hush, probe, end], 0), "end before hush": ([probe, end, hush], 0)}
        check("%s: the three lines in order pass" % mv["name"], judge(mv, good, 0, False) == ("PASS", ""))
        for what, (ls, code) in made.items():
            check("%s: %s fails (item 781)" % (mv["name"], what), judge(mv, ls, code, False)[0] == "FAIL")
    check("both movie checks are judged in order (item 781)", sum(1 for c in checks if c["name"].startswith("town_day_movie") and c.get("order")) == 2)
    check("the load check: the count, no ERROR, exit 0", judge(ld, ["DUMP"] * 3, 0, False)[0] == "PASS"
          and judge(ld, ["DUMP"] * 2, 0, False)[0] == "FAIL" and judge(ld, ["DUMP"] * 3 + ["ERROR: x"], 0, False)[0] == "FAIL"
          and judge(ld, ["DUMP"] * 3, 134, False)[0] == "FAIL")
    check("a Claude session that names Godot is not a copy of it", not is_godot("/x/claude.app/Contents/MacOS/claude -p run godot --path .")
          and is_godot("/Applications/Godot.app/Contents/MacOS/Godot --path .") and is_godot("C:/g/godot.windows.opt.tools.64.exe --headless") and is_godot("OpenCity.exe"))
    check("the cores: less the others' load, less 2, at least 1", capacity(10, 3.0, 0) == 5 and capacity(10, 9.0, 6) == 5 and capacity(10, 20, 0) == 1)
    # regressions and flakes
    P = lambda: {"verdict": "PASS", "why": "", "seconds": 1, "tail": []}
    F = lambda: {"verdict": "FAIL", "why": "x", "seconds": 1, "tail": []}
    old = [{"commit": "a" * 40, "finished": "1", "checks": {"k": P(), "j": F()}}, {"commit": "b" * 40, "finished": "2", "checks": {"k": P(), "j": F()}}]
    check("a check that passed last time and fails now is run again", needs_rerun("k", F(), old))
    check("a check red before is not run again", not needs_rerun("j", F(), old) and not needs_rerun("new", F(), old))
    s = settle("k", F(), F(), old)
    check("failing twice it is regressed, with the commit it last passed at", s.get("regressed") and s["last_pass"] == "b" * 40 and s["verdict"] == "FAIL")
    s2 = settle("k", F(), P(), old)
    check("passing the second time it is flaky and PASS", s2["verdict"] == "PASS" and s2.get("flaky") and not s2.get("regressed"))
    sm = summary({"k": s, "j": F(), "z": P(), "o": {"verdict": "OFF"}, "f": s2})
    check("the summary: N of M, red, regressed, flaky; OFF not counted", sm == {"passing": 2, "total": 4, "red": ["j", "k"], "not_run": [], "regressed": ["k"], "flaky": ["f"]})
    luck = {"name": "p", "by_chance": {"line": "seen for 3 s", "seen": "3 of 12", "why": "w"}}
    check("a check known to go red by chance: said on a red, with its line, and not on a green or on another check's red",
          "seen for 3 s" in by_chance(luck, {"verdict": "FAIL"}) and not by_chance(luck, {"verdict": "PASS"}) and not by_chance({"name": "q"}, {"verdict": "FAIL"}))
    # the builds: only Iteration and Windows commits
    check("a build is an Iteration or Windows commit", HEADING.match("Iteration 170 (x): y") and HEADING.match("Windows 56 (x)")
          and not HEADING.match("NOW: Mac 6 takes item 41") and not HEADING.match("STATUS: the manager's report"))
    # the scheduler, with python standing in for Godot, and a window that holds it
    d = tempfile.mkdtemp()
    fake = [{"name": "ok", "cmd": [sys.executable, "-c", "print('OK: PASS')"], "pass": "^OK: PASS", "secs": 20, "weight": 1},
            {"name": "no", "cmd": [sys.executable, "-c", "print('NO: FAIL')"], "pass": "^NO: PASS", "secs": 20, "weight": 1},
            {"name": "slow", "cmd": [sys.executable, "-c", "import time; time.sleep(30)"], "pass": "^S: PASS", "secs": 2, "weight": 1}]
    looks = []
    def win():
        looks.append(1)
        return len(looks) < 3          # a window for the first two looks: nothing may start
    t0 = time.time()
    got = run_all(fake, d, d, cores=8, sleep=0.3, window=win, load=lambda: 0.0)
    check("the scheduler: PASS, FAIL, TIMEOUT", {k: v["verdict"] for k, v in got.items()} == {"ok": "PASS", "no": "FAIL", "slow": "TIMEOUT"})
    check("a timed-out run is stopped", got["slow"]["seconds"] < 15)
    # the alone checks: after the rest, one at a time, each waiting for the machine to quiet down
    stamp = "import time, sys; print('%s', time.time()); time.sleep(0.6); print('%s', time.time()); print(sys.argv[1] + ': PASS')"
    mk = lambda n, alone, secs: {"name": n, "cmd": [sys.executable, "-c", stamp % ("B", "E"), n.upper()], "pass": "^%s: PASS" % n.upper(), "secs": secs, "weight": 1, "alone": alone}
    mixed = [mk("a1", True, 50), mk("s1", False, 10), mk("a2", True, 40), mk("s2", False, 9), mk("s3", False, 8)]
    looks2 = []
    def ld2():                         # the machine: busy for a few looks, then quiet

        looks2.append(1)
        return 7.0 if 4 <= len(looks2) <= 8 else 0.0
    got2 = run_all(mixed, d, os.path.join(d, "mixed"), cores=8, sleep=0.1, window=lambda: False, load=ld2, alone_wait=30)
    span = {}
    for n in got2:
        t = dict(l.split() for l in got2[n]["tail"] if l[:2] in ("B ", "E "))
        span[n] = (float(t["B"]), float(t["E"]))
    check("every mixed check passes", all(v["verdict"] == "PASS" for v in got2.values()) and len(got2) == 5)
    shared_end = max(span[n][1] for n in ("s1", "s2", "s3"))
    check("the shared checks run together", max(span[n][0] for n in ("s1", "s2", "s3")) < min(span[n][1] for n in ("s1", "s2", "s3")))
    check("an alone check starts only when the rest of the sweep is done", min(span["a1"][0], span["a2"][0]) >= shared_end)
    check("alone checks never overlap, longest first", span["a1"][1] <= span["a2"][0])
    check("an alone check is marked alone, with the load it began at", got2["a1"].get("alone") and "load" in got2["a1"] and not got2["s1"].get("alone"))
    check("an alone check waits while the machine is busy", quiet_enough(8, 4.0) and not quiet_enough(8, 4.5) and len(looks2) > 8)
    stuck = run_all([mk("a3", True, 20)], d, os.path.join(d, "stuck"), cores=8, sleep=0.1, window=lambda: False, load=lambda: 99.0, alone_wait=0.5)
    check("a machine that stays busy delays an alone check, never stops it", stuck["a3"]["verdict"] == "PASS" and stuck["a3"]["load"] == 99.0)
    # the order: longest first by the seconds it took last time, not by its limit (Iteration 232)
    hist = [{"commit": "c" * 40, "finished": "1", "checks": {"lim": {"verdict": "PASS", "seconds": 300}, "late": {"verdict": "PASS", "seconds": 5}}},
            {"commit": "d" * 40, "finished": "2", "broken": ["lim"], "checks": {"lim": {"verdict": "FAIL", "seconds": 999}}},
            {"commit": "e" * 40, "finished": "3", "checks": {"lim": {"verdict": "PASS", "seconds": 2}, "late": {"verdict": "OFF", "seconds": 0}}}]
    ex = expected([{"name": "lim", "secs": 300}, {"name": "late", "secs": 60}, {"name": "new", "secs": 77}], hist)
    check("expected: the last whole sweep's seconds; a broken sweep and OFF skipped; never run, its limit", ex == {"lim": 2, "late": 5, "new": 77})
    seq = [mk("big_limit", False, 50), mk("long_last", False, 10)]
    got3 = run_all(seq, d, os.path.join(d, "order"), cores=3, sleep=0.1, window=lambda: False, load=lambda: 0.0, est={"big_limit": 1, "long_last": 30})
    sp3 = {n: float(dict(l.split() for l in got3[n]["tail"] if l[:2] in ("B ", "E "))["B"]) for n in got3}
    check("the shared checks start longest-last-time first, whatever their limits", sp3["long_last"] < sp3["big_limit"])
    hf, gf = command({"name": "f", "args": ["--host", "--roll"], "guest": ["--roll"], "godot": ["--fixed-fps", "60"]}, "/w", 5, "g")
    check("a check's godot switches go before `--`, on host and guest", hf[:6] == ["g", "--headless", "--fixed-fps", "60", "--path", "/w"] and gf[:4] == ["g", "--headless", "--fixed-fps", "60"])
    check("no alone check runs faster than the clock (--fixed-fps)", not any("--fixed-fps" in c.get("godot", []) for c in checks if c.get("alone")))
    clocked = {"skate", "traffic", "bodies"}       # they judge or wait by Time.get_ticks_msec (Iteration 232)
    check("no check that reads the wall clock runs faster than it: " + ", ".join(sorted(clocked)),
          not any("--fixed-fps" in c.get("godot", []) for c in checks if c["name"] in clocked))
    timing = {"twocopy","ahead", "arrive", "standing", "hurtcost", "country"}
    check("the checks that judge time are marked alone: " + ", ".join(sorted(timing)), timing <= {c["name"] for c in checks if c.get("alone")})
    check("nothing starts while a window is open", len(looks) >= 3 and time.time() - t0 >= 0.6)
    check("the log's tail is kept", got["ok"]["tail"][-1] == "OK: PASS")
    # the gate: the core set (sweep.json's "core": true), and `show --core`'s filter and count
    core = core_names()
    # (the upper limit is there so that the core set does not grow unnoticed: raised from 40 to 45 in Iteration 926)
    check("the core set is 30 to 45 checks, none left out, the load check and the save and mod checks among them (%d)" % len(core),
          30 <= len(core) <= 45 and {"load", "savecompat", "mod", "broken_mods"} <= set(core)
          and not any(c.get("core") and "off" in c for c in checks))
    fake = {"a": {"verdict": "PASS"}, "b": {"verdict": "FAIL"}, "d": {"verdict": "PASS"}, "e": {"verdict": "OFF"}}
    check("show --core lists the core checks alone, one not run among them, and counts the green of them",
          core_view(fake, ["a", "b", "c"]) == (["a", "b", "c"], 1, 3))
    check("plain show lists every check and counts the core the same", core_view(fake, ["a", "b", "c"], only=False) == (["a", "b", "c", "d", "e"], 1, 3))
    isolation_checks(check)
    pick_checks(check, checks)
    if BREAK_SELF:
        check("OC_SWEEP_BREAK: made to fail", False)
    src = open(os.path.abspath(__file__), encoding="utf-8").read().split("\ndef selftest")[0]
    check("it stops only what it started (by its own process group, never a name)", "pkill" not in src and "killall" not in src)
    print("SWEEP: " + ("PASS" if not bad else "FAIL: " + "; ".join(bad)))
    return 0 if not bad else 1


def main(argv):
    cmd = argv[1] if len(argv) > 1 else ""
    opts = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in argv[2:] if a.startswith("--"))
    pos = [a for a in argv[2:] if not a.startswith("--")]
    if cmd == "selftest":
        return selftest()
    if cmd == "loop":
        return loop()
    if cmd == "once":
        once()
        return 0
    if cmd == "run":
        git("fetch", "-q", "origin")
        if pos:
            h = git("rev-parse", pos[0]).stdout.strip()
            s = git("log", "-1", "--format=%s", h).stdout.strip()
        else:
            h, s = builds()[0]
        only = set(opts["only"].split(",")) if "only" in opts else None
        broken = set(opts["break"].split(",")) if "break" in opts else set()
        r = sweep(h, s, only=only, broken=broken, out=opts.get("out"), rerun="no-rerun" not in opts,
                  cores=int(opts["cores"]) if "cores" in opts else None, kind="build" if "build" in opts else "full")
        show(r)
        return 0
    if cmd == "regrade":
        flips = regrade(opts.get("out"), pos[0] if pos else "")
        for h, fin, name, why in flips:
            print("REGRADE %s %s %-20s PASS -> FAIL: %s" % (h, fin, name, why[:160]))
        print("REGRADE: %d saved passes fail on their guest's log" % len(flips))
        return 0
    if cmd == "pick":          # item 812: which checks a change asks for, without running them
        wt = os.path.dirname(HERE)
        base = pos[0] if pos else "HEAD~1"
        top = pos[1] if len(pos) > 1 else "HEAD"
        changed = [l for l in git("diff", "--name-only", base, top, cwd=wt).stdout.splitlines() if l]
        lst = os.path.join(HERE, "sweep.json")
        p = select(load_checks(lst), changed, wt, hand_list(lst), changed_entries(base, top))
        for n, why in sorted(p.items(), key=lambda x: (x[1] == "core", x[0])):
            print("  %-24s %s" % (n, why))
        print("PICK: %d files changed, %d checks: the core set and %d more" % (len(changed), len(p), sum(1 for v in p.values() if v != "core")))
        return 0
    if cmd == "show":
        d = opts.get("out") or OUT
        rs = results(os.path.join(d, "partial") if "partial" in opts else os.path.join(d, "break") if "broken" in opts else d)
        if pos:
            rs = [r for r in rs if r["commit"].startswith(pos[0])]
        if not rs:
            print("SWEEP: no saved result")
            return 1
        show(rs[-1], only_core="core" in opts)
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
