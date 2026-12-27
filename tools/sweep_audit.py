#!/usr/bin/env python3
"""Is every check in tools/sweep.json still meaningful? (Pool item P18, Iteration 293.)

A check that cannot go red guards nothing. Its 'break' (switches) or 'break_env' (a variable, for a script's
selftest) makes the fault it guards on purpose; this tool runs each check once as it is, and once with each
fault ON ITS OWN (sweep.py --break puts them all on at once, so one fault that bites hides another that no
longer does), in this checkout, and says of each check:

  proven     green as it is, red with every one of its faults
  DEAD       green with a fault on: the fault switch no longer bites (a switch the game stopped reading is
             ignored, and the check stays green): mend the switch or the check
  crash      a fault turned it red without its own FAIL line (a traceback): not the check seeing it
  timeout    a fault ran out of time: that is not the check seeing it
  base red   red as it is, so its faults prove nothing on this build
  flaky      (--twice) green once and red once as it is
  no break   no fault to make: not shown to be able to fail

  python3 tools/sweep_audit.py breaks [--only=a,b] [--skip=a,b] [--faulted] [--jobs=4] [--port=24651] [--twice] [--out=DIR]
        ends SWEEPAUDIT: PASS (no check DEAD) or SWEEPAUDIT: FAIL; the rest are listed, not judged
  python3 tools/sweep_audit.py history   from the sweep's saved results: each check's times, and which change verdict
  python3 tools/sweep_audit.py selftest [--break] [--tools=DIR]  ends SWEEPAUDIT: PASS or FAIL; --break (or
        OC_SWEEPAUDIT_BREAK=1) shows it fails; --tools reads that folder's .gd files for the window rule

Ports: --port and the next --jobs-1 odd ones after it (a guest joins its host's port), so a second slot keeps
to its own (CLAUDE.md, "The team"). Nothing starts while a copy of the game with a window is open. Logs and
the result (audit.json) in .test/sweep_audit/ of this checkout.
"""
import json, os, re, statistics, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sweep  # noqa: E402

CHECKOUT = os.path.dirname(HERE)
BREAK_SELF = os.environ.get("OC_SWEEPAUDIT_BREAK") == "1"


def faults(c):
    """[(tag, check with only that fault)] for a check: each 'break' switch alone, and its 'break_env' as one."""
    out = []
    for a in c.get("break", []):
        x = dict(c, **{"break": [a], "break_env": {}})
        out.append((" ".join(a).replace("--", "") if isinstance(a, list) else a.lstrip("-"), x))
    if c.get("break_env"):
        x = dict(c, **{"break": []})
        out.append(("env " + ",".join("%s=%s" % kv for kv in sorted(c["break_env"].items())), x))
    return out


def game_switch(x):
    """One of the game's (or a script's) own switches: --name or --name=value, with no white space."""
    return isinstance(x, str) and re.fullmatch(r"--[A-Za-z0-9]\S*", x) is not None


def runs_test_ps1(c):
    """Does check c run tools/test.ps1?"""
    return c.get("cmd", [])[:4] == ["pwsh", "-NoProfile", "-File", "tools/test.ps1"]


def fault_ok(c, a):
    """Is this 'break' entry of check c well formed? A switch, or a list of switches made together. The one other
    shape is ["-HostArgs", switch], tools/test.ps1's way to hand the host a fault, on a check that runs that
    script and does not already pass -HostArgs (PowerShell refuses a parameter given twice)."""
    if not isinstance(a, list):
        return game_switch(a)
    if a[:1] == ["--"]:
        # Godot's -s scripts read the switches after the engine's separator.
        cmd = c.get("cmd", [])
        return (cmd[:1] == ["{godot}"] and "-s" in cmd and "--" not in cmd
                and len(a) > 1 and all(game_switch(x) for x in a[1:]))
    if len(a) == 2 and a[0] == "-HostArgs":
        cmd = c.get("cmd", [])
        return runs_test_ps1(c) and "-hostargs" not in [x.lower() for x in cmd] and game_switch(a[1])
    return bool(a) and all(game_switch(x) for x in a)


def breaks_ok(c):
    """Is check c's whole 'break' list well formed? Each entry must pass fault_ok. On tools/test.ps1, a list that
    is not empty must be exactly one ["-HostArgs", switch]: sweep.command flattens every entry into one command
    line, where a second -HostArgs is a duplicate parameter and a bare switch is not handed to the host."""
    brk = c.get("break", [])
    if runs_test_ps1(c) and brk:
        return len(brk) == 1 and isinstance(brk[0], list) and brk[0][:1] == ["-HostArgs"] and fault_ok(c, brk[0])
    return all(fault_ok(c, a) for a in brk)


def seen(c, res):
    """A run's verdict, with a FAIL that is not the check's own FAIL line (a script's traceback, a crash before
    the verdict) called CRASH: red, but not the check seeing the fault (Iteration 293: check_earth's nest and
    bench broke the script, not the rule). A check whose pass line has no FAIL twin (load: ^DUMP) is taken at
    its word."""
    if res["verdict"] != "FAIL" or "PASS" not in c["pass"]:
        return res["verdict"]
    if res.get("why", "").startswith(("a line it must not print", "exit code")):
        return "FAIL"
    twin = re.compile("FAIL".join(c["pass"].rsplit("PASS", 1)))   # the last PASS only: ^PASSENGERS: PASS (P100)
    lines = open(res["log_path"], encoding="utf-8", errors="replace").read().splitlines() if res.get("log_path") else res.get("tail", [])
    return "FAIL" if any(twin.search(l) for l in lines) else "CRASH"


def classify(base, broken):
    """base: [verdict as it is, ...]; broken: {tag: verdict}. The check's state (see the docstring)."""
    if not broken:
        return "no break"
    if any(v == "PASS" for v in broken.values()):
        return "DEAD"
    if any(v == "CRASH" for v in broken.values()):
        return "crash"
    if len(set(base)) > 1:
        return "flaky"
    if base and base[0] != "PASS":
        return "base red"
    if any(v == "TIMEOUT" for v in broken.values()):
        return "timeout"
    return "proven"


def safe(s):
    return re.sub(r"[^A-Za-z0-9_.=-]+", "_", s)[:80]


def run_jobs(jobs, logdir, ports, alone_names):
    """jobs: [(key, check, broken)]. Run them, len(ports) at once (a check with a guest counts 2), the
    baselines of the 'alone' checks last, one at a time. Returns {key: result}."""
    gd = sweep.godot()
    os.makedirs(logdir, exist_ok=True)
    first = [j for j in jobs if not (j[0][1].startswith("base") and j[1]["name"] in alone_names)]
    last = [j for j in jobs if j not in first]
    first.sort(key=lambda j: -j[1].get("_est", j[1]["secs"]))
    free, running, done, held = list(ports), [], {}, False
    while first or last or running:
        for key, r in list(running):
            res = r.poll()
            if res is not None:
                running.remove((key, r))
                free.append(r.port)
                res["log_path"] = r.path
                done[key] = res
                print("AUDIT: %-44s %-7s %4d s %s" % ("%s [%s]" % key, res["verdict"], res["seconds"], res["why"][:110]), flush=True)
        if sweep.window_open():
            if not held:
                print("AUDIT: a copy of the game with a window is running: starting nothing until it closes", flush=True)
            held = True
            time.sleep(3)
            continue
        held = False
        used = sum(2 if r.c.get("guest") else 1 for _, r in running)
        while first and free and (used + (2 if first[0][1].get("guest") else 1) <= len(ports) or not running):
            key, c, broken = first.pop(0)
            r = sweep.Run(dict(c, name=safe(key[0] + "~" + key[1])), free.pop(0), CHECKOUT, gd, logdir, broken)
            running.append((key, r))
            used += 2 if c.get("guest") else 1
        if not first and not running and last:
            key, c, broken = last.pop(0)
            print("AUDIT: %s alone" % key[0], flush=True)
            running.append((key, sweep.Run(dict(c, name=safe(key[0] + "~" + key[1])), free.pop(0), CHECKOUT, gd, logdir, broken)))
        time.sleep(1)
    return done


def breaks(opts):
    only = set(opts["only"].split(",")) if "only" in opts else None
    checks = [c for c in sweep.load_checks(os.path.join(HERE, "sweep.json"), only) if not c.get("off")]
    njobs = int(opts.get("jobs", 4))
    port = int(opts.get("port", 24651))
    ports = [port + 2 * i for i in range(njobs)]
    out = opts.get("out") or os.path.join(CHECKOUT, ".test", "sweep_audit")
    est = sweep.expected(checks, [r for r in sweep.results()])
    skip = set(opts.get("skip", "").split(","))
    checks = [c for c in checks if c["name"] not in skip]
    jobs = []
    for c in checks:
        c = dict(c, _est=est.get(c["name"], c["secs"]))
        fs = faults(c)
        if not fs and "faulted" in opts:     # --faulted: only the checks that have a fault to make
            continue
        jobs.append(((c["name"], "base"), c, False))
        if "twice" in opts:
            jobs.append(((c["name"], "base2"), c, False))
        for tag, x in fs:
            jobs.append(((c["name"], tag), x, True))
    t0 = time.time()
    print("AUDIT: %d checks, %d runs, %d at once on ports %s" % (len(checks), len(jobs), njobs, ",".join(map(str, ports))), flush=True)
    done = run_jobs(jobs, os.path.join(out, "logs"), ports, {c["name"] for c in checks if c.get("alone")})
    rows = {}
    for c in checks:
        n = c["name"]
        base = [done[(n, k)]["verdict"] for k in ("base", "base2") if (n, k) in done]
        brk = {k: seen(c, v) for (m, k), v in done.items() if m == n and not k.startswith("base")}
        rows[n] = {"state": classify(base, brk), "base": base, "breaks": brk,
                   "seconds": [done[(n, k)]["seconds"] for k in ("base", "base2") if (n, k) in done],
                   "why": {k: done[(n, k)]["why"] for k in brk if done[(n, k)]["verdict"] != "FAIL"}}
    json.dump({"finished": sweep.now(), "seconds": round(time.time() - t0), "commit": sweep.git("rev-parse", "HEAD", cwd=CHECKOUT).stdout.strip(),
               "checks": rows}, open(os.path.join(out, "audit.json"), "w"), indent=1)
    by = {}
    for n, r in sorted(rows.items()):
        by.setdefault(r["state"], []).append(n)
    for s in ("DEAD", "crash", "timeout", "base red", "flaky", "no break", "proven"):
        if by.get(s):
            print("AUDIT %-9s %3d: %s" % (s, len(by[s]), ", ".join(by[s])))
    for n in by.get("DEAD", []) + by.get("crash", []) + by.get("timeout", []):
        for k, v in rows[n]["breaks"].items():
            if v != "FAIL":
                print("AUDIT   %s with %s: %s" % (n, k, v))
    print("AUDIT took %d min" % ((time.time() - t0) // 60))
    print("SWEEPAUDIT: " + ("PASS" if not by.get("DEAD") else "FAIL (dead: %s)" % ", ".join(by["DEAD"])))
    return 0 if not by.get("DEAD") else 1


def history(opts):
    """Each check's seconds and verdicts over the sweep's saved results (not those run with a fault on)."""
    rs = [r for r in sweep.results() if not r.get("broken")]
    per = {}
    for r in rs:
        for n, x in r.get("checks", {}).items():
            if x["verdict"] == "OFF":
                continue
            p = per.setdefault(n, {"v": [], "s": [], "flaky": 0})
            p["v"].append(x["verdict"])
            p["s"].append(x.get("seconds", 0))
            p["flaky"] += 1 if x.get("flaky") else 0
    print("AUDIT history: %d sweeps (%s to %s)" % (len(rs), rs[0]["commit"][:7] if rs else "-", rs[-1]["commit"][:7] if rs else "-"))
    print("  %-22s %4s %6s %6s  %s" % ("check", "runs", "median", "max", "verdicts (oldest first; f = failed once, passed on its rerun)"))
    for n, p in sorted(per.items(), key=lambda kv: -statistics.median(kv[1]["s"])):
        print("  %-22s %4d %5ds %5ds  %s" % (n, len(p["v"]), statistics.median(p["s"]), max(p["s"]), "".join(v[0] for v in p["v"]) + (" f%d" % p["flaky"] if p["flaky"] else "")))
    return 0


def windowed_spawns(folder):
    """tools/*.gd lines that build a new copy's command from OS.get_cmdline_args(). Godot hands that back without
    --headless and --path, so the copy opens a window on the owner's screen, and the sweep, seeing a window, holds
    (Iteration 293: troll, sluice and wardrobe's guests did, and held the audit for minutes at a time)."""
    out = []
    for f in sorted(os.listdir(folder)):
        if f.endswith(".gd"):
            for n, l in enumerate(open(os.path.join(folder, f), encoding="utf-8", errors="replace"), 1):
                if "OS.get_cmdline_args()" in l.split("#", 1)[0]:
                    out.append("%s:%d" % (f, n))
    return out


def selftest(opts=None):
    opts = opts or {}
    bad = []

    def check(name, ok):
        if not ok:
            bad.append(name)
    check("a green fault is DEAD", classify(["PASS"], {"a": "FAIL", "b": "PASS"}) == "DEAD")
    check("all red with a green base is proven", classify(["PASS"], {"a": "FAIL", "b": "FAIL"}) == "proven")
    check("a fault that only times out is not proof", classify(["PASS"], {"a": "TIMEOUT"}) == "timeout")
    check("a red base proves nothing", classify(["FAIL"], {"a": "FAIL"}) == "base red")
    check("green then red is flaky", classify(["PASS", "FAIL"], {"a": "FAIL"}) == "flaky")
    check("no fault is said", classify(["PASS"], {}) == "no break")
    check("a crash under a fault is not proof", classify(["PASS"], {"a": "FAIL", "b": "CRASH"}) == "crash")
    c = {"pass": "^E: PASS"}
    check("a FAIL is the check's own only with its FAIL line", seen(c, {"verdict": "FAIL", "why": "0 lines", "tail": ["E: FAIL (2)"]}) == "FAIL"
          and seen(c, {"verdict": "FAIL", "why": "0 lines", "tail": ["Traceback", "IndexError"]}) == "CRASH"
          and seen({"pass": "^DUMP"}, {"verdict": "FAIL", "why": "", "tail": []}) == "FAIL"
          and seen(c, {"verdict": "TIMEOUT", "why": "", "tail": []}) == "TIMEOUT")
    check("a check whose name holds PASS has its own FAIL line (PASSENGERS, P100)",
          seen({"pass": "^PASSENGERS: PASS"}, {"verdict": "FAIL", "why": "0 lines", "tail": ["PASSENGERS: FAIL (3)"]}) == "FAIL")
    fs = faults({"name": "t", "args": ["--host"], "break": ["--t-break=a", "--t-break=b"], "break_env": {"OC_T_BREAK": "1"}})
    check("each fault alone: two switches and the variable are three runs", [t for t, _ in fs] == ["t-break=a", "t-break=b", "env OC_T_BREAK=1"]
          and fs[0][1]["break"] == ["--t-break=a"] and fs[1][1]["break"] == ["--t-break=b"] and fs[2][1]["break"] == [] and not fs[0][1]["break_env"])
    ps = {"name": "t", "cmd": ["pwsh", "-NoProfile", "-File", "tools/test.ps1", "-Port", "{port}"]}
    pair = ["-HostArgs", "--t-break=a"]
    script = {"cmd": ["{godot}", "--headless", "--path", ".", "-s", "tools/bank.gd"]}
    check("only Godot scripts take a separator before the fault",
          fault_ok(script, ["--", "--bank-break=mint"])
          and not fault_ok(ps, ["--", "--a"])
          and not fault_ok(script, ["--"]) and not fault_ok(script, ["--", "--", "--a"]))
    check("good faults pass: a switch, switches together, and test.ps1's -HostArgs pair, kept together",
          fault_ok({}, "--t-break") and fault_ok({}, ["--t-break=a", "--on=b"]) and fault_ok(ps, pair)
          and [x["break"] for _, x in faults(dict(ps, **{"break": [pair]}))] == [[pair]])
    wrong = [({}, a) for a in ("", "--", "---a", "-a", "a", "--a b", "--a\tb", 1, [], ["--a", "-b"], ["--a", ["--b"]])]
    wrong += [(ps, a) for a in ("-HostArgs", ["-HostArgs"], ["--a", "-HostArgs"], ["-HostArgs", "--a", "--b"],
                                ["--a", "-HostArgs", "--b"], ["-HostArgs", "-HostArgs"], ["-HostArgs", ""],
                                ["-HostArgs", "--"], ["-HostArgs", "-a"], ["-HostArgs", "--a b"],
                                ["-hostargs", "--a"], ["-HostArg", "--a"], ["-GuestArgs", "--a"])]
    wrong += [(dict(ps, cmd=cmd), pair) for cmd in (
        [], ["python", "tools/test.ps1"], ["pwsh", "-NoProfile", "-File", "tools/other.ps1"],
        ["pwsh", "-NoProfile", "-Command", "tools/test.ps1"], ps["cmd"] + ["-HostArgs", "--b"])]
    wrong += [({}, pair)]
    taken = ["%r on %r" % (a, c.get("cmd")) for c, a in wrong if fault_ok(c, a)]
    check("malformed, standalone and misplaced switches are refused: " + ", ".join(taken), not taken)
    good = dict(ps, **{"break": [pair]})
    check("whole lists pass: none or one host fault on test.ps1, several groups elsewhere",
          breaks_ok(ps) and breaks_ok(dict(ps, **{"break": []})) and breaks_ok(good)
          and all(breaks_ok(dict(c, **{"break": ["--a", ["--b", "--c"]]})) for c in ({}, {"cmd": ["python", "t.py"]})))
    wrong = [(ps, b) for b in ([pair, pair], [pair, ["-HostArgs", "--b"]], ["--a"], [["--a"]], [["--a", "--b"]],
                               [pair, "--a"], ["--a", pair], pair, [["-HostArgs"]], [["-HostArgs", "-a"]], [1])]
    wrong += [(dict(ps, cmd=ps["cmd"] + ["-HostArgs", "--b"]), [pair]), ({}, [pair]), ({}, ["--a", "-b"])]
    taken = ["%r on %r" % (b, c.get("cmd")) for c, b in wrong if breaks_ok(dict(c, **{"break": b}))]
    check("malformed whole lists are refused: " + ", ".join(taken), not taken)
    plain = ["pwsh", "-NoProfile", "-File", "tools/test.ps1", "-Port", "1"]
    x = faults(good)[0][1]      # the check as breaks() runs it with its fault
    check("the host fault is two final arguments of a broken run only",
          sweep.command(x, CHECKOUT, 1, "godot", True)[0] == plain + ["-HostArgs", "--t-break=a"]
          and sweep.command(x, CHECKOUT, 1, "godot", False)[0] == plain)
    checks = [c for c in sweep.load_checks(os.path.join(HERE, "sweep.json")) if not c.get("off")]
    refused = [c["name"] for c in checks if not breaks_ok(c)]
    check("every check's 'break' list in the sweep is well formed: " + ", ".join(refused), not refused)
    # (a game check may carry one too, as tools/sweep.py allows, if no guest joins it: remap's OC_REMAP_FAULT, Iteration 402)
    check("a variable fault is on a script, or on a game check with no guest", all("cmd" in c or not c.get("guest") for c in checks if c.get("break_env")))
    windowed = windowed_spawns(opts.get("tools", HERE))
    check("no tool starts a copy of the game from OS.get_cmdline_args() (it comes back without --headless: a window): "
          + ", ".join(windowed), not windowed)
    if BREAK_SELF or "break" in opts:
        check("OC_SWEEPAUDIT_BREAK: made to fail", False)
    print("SWEEPAUDIT: " + ("PASS" if not bad else "FAIL: " + "; ".join(bad)))
    return 0 if not bad else 1


def main(argv):
    cmd = argv[1] if len(argv) > 1 else ""
    opts = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in argv[2:] if a.startswith("--"))
    if cmd == "selftest":
        return selftest(opts)
    if cmd == "breaks":
        return breaks(opts)
    if cmd == "history":
        return history(opts)
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
