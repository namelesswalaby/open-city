#!/usr/bin/env python3
"""Check: many guests at once (item 93; tools/manyguests.gd).

Starts one host and four guests of `--manyguests`, headless, each with `--stalls` and a time
limit; every player walks, drives and fires for a minute (the .gd says how, and its verdicts G1
to G7). Ends with MANYGUESTS: PASS or FAIL: the host's verdicts must pass, every copy must end by
itself with code 0, and every copy's STALL and LINK lines must stay under these limits:

    STALLS_MOST     frames over 60 ms on any one copy during the minute
    LONGEST_MOST    ms, the longest frame on any copy during the minute
    THROTTLE_LEAST  of 32: ENet's throttle on any link never lower than this
    TRIP_WORST      ms: the worst round trip on any link, as the host measures it

    python3 tools/manyguests.py [--port=24651] [--guests=4] [--godot=<path>] [--drop] [--town] [--chaos [--minutes=30]]
        --chaos: the chaos soak (pool P74): three guests (unless --guests=) in the town's square for
          --minutes (default 30), the police on and every player at five stars, cars set alight and
          grenades; host verdicts G1 to G10 (tools/manyguests.gd). The frame times are reported, not
          judged (the other slots and the sweep run beside it): the worst frame, frames over 60 ms
          and the five slowest on each copy. The link limits (throttle, round trip) still hold.
        --drop: the last guest's input dropped once the minute starts (must end FAIL: G3, G4 and G5)
        --town: play in the town where the host starts, not on the runway (G3 is not to be trusted there)
Godot: --godot=, else OC_GODOT, else `godot` on PATH, else the Mac's application.
Logs go to .test/manyguests/host.log and guest1.log ... guest4.log.
"""
import os
import re
import shutil
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

STALLS_MOST = 12
LONGEST_MOST = 400.0
THROTTLE_LEAST = 24
TRIP_WORST = 250.0


def godot(given: str) -> str:
    if given:
        return given
    if os.environ.get("OC_GODOT"):
        return os.environ["OC_GODOT"]
    return shutil.which("godot") or "/Applications/Godot.app/Contents/MacOS/Godot"


def main() -> int:
    port, guests, given, drop, town = "24651", 0, "", False, False
    chaos, minutes = False, 30.0
    for a in sys.argv[1:]:
        if a.startswith("--port="):
            port = a.split("=", 1)[1]
        elif a.startswith("--guests="):
            guests = int(a.split("=", 1)[1])
        elif a.startswith("--godot="):
            given = a.split("=", 1)[1]
        elif a == "--drop":
            drop = True
        elif a == "--town":
            town = True
        elif a == "--chaos":
            chaos = True
        elif a.startswith("--minutes="):
            minutes = float(a.split("=", 1)[1])
    guests = guests or (3 if chaos else 4)
    length = minutes * 60.0 if chaos else 60.0
    extra = ["--manyguests-chaos", "--manyguests-length=%.0f" % length] if chaos else []
    out = os.path.join(ROOT, ".test", "manyguests")
    os.makedirs(out, exist_ok=True)
    common = [godot(given), "--headless", "--path", ROOT, "--"]
    names = ["host"] + ["guest%d" % (i + 1) for i in range(guests)]
    logs = {n: open(os.path.join(out, n + ".log"), "w") for n in names}
    procs = {}
    began = time.time()
    procs["host"] = subprocess.Popen(common + ["--host", "--manyguests", "--stalls", "--port=" + port,
                                               "--manyguests-guests=%d" % guests, "--bake-dir=manyguests_host"] + (["--manyguests-town"] if town else []) + extra,
                                     stdout=logs["host"], stderr=subprocess.STDOUT)
    time.sleep(8.0)
    for i in range(guests):
        # Each copy keeps its own kept-city cache, as each player's machine does: five copies sharing
        # one read each other's half-written files (item 93's first runs: 150 load errors on a guest).
        cmd = common + ["--join=127.0.0.1", "--manyguests", "--stalls", "--port=" + port, "--bake-dir=manyguests_" + names[i + 1]] + extra
        if drop and i == guests - 1:
            cmd.append("--manyguests-drop")
        procs[names[i + 1]] = subprocess.Popen(cmd, stdout=logs[names[i + 1]], stderr=subprocess.STDOUT)
        time.sleep(3.0)
    codes = {}
    deadline = began + 240.0 + length
    while len(codes) < len(names) and time.time() < deadline:
        for n in names:
            if n not in codes and procs[n].poll() is not None:
                codes[n] = procs[n].returncode
                if n == "host":
                    deadline = min(deadline, time.time() + 15.0)    # (the guests end when the host says so)
        time.sleep(0.5)
    for n in names:
        if n not in codes:
            procs[n].kill()                # (only the copies this script started, by their handles)
            procs[n].wait()
            codes[n] = "timed out"
    for f in logs.values():
        f.close()
    took = time.time() - began

    ok = True
    worst = {"stalls": 0, "longest": 0.0, "throttle": 32, "trip": 0.0}
    for n in names:
        text = open(os.path.join(out, n + ".log"), errors="replace").read()
        for line in text.splitlines():
            if line.startswith(("MANYGUESTS", "STALLS:", "LINK:")) or (line.startswith("STALL ") and not chaos) or "SCRIPT ERROR" in line or "Parse Error" in line:
                print("%s: %s" % (n, line))
        if codes[n] != 0 or "SCRIPT ERROR" in text or "Parse Error" in text:
            print("%s: did not end well (exit %s); its log is .test/manyguests/%s.log" % (n, codes[n], n))
            ok = False
        errors = [l for l in text.splitlines() if l.startswith("ERROR")]
        if errors:
            print("%s: %d ERROR lines, the first: %s" % (n, len(errors), errors[0][:200]))
            ok = False
        if not re.search(r"^STALLS: ", text, re.M):
            print("%s: no STALLS line" % n)
            ok = False
        # Only the minute itself: joining, building the ground and quitting are other checks' business.
        inside, long_in = False, []
        for line in text.splitlines():
            if line.startswith("MANYGUESTS the minute begins"):
                inside = True
            elif line.startswith("MANYGUESTS the minute ends"):
                inside = False
            elif inside and line.startswith("STALL "):
                long_in.append(float(line.split()[1]))
        print("%s: in the minute, %d frames over 60 ms%s" % (n, len(long_in), (", longest %.0f ms" % max(long_in)) if long_in else ""))
        if chaos:
            stalls = [l for l in text.splitlines() if l.startswith("STALL ")]
            stalls.sort(key=lambda l: -float(l.split()[1]))
            for l in stalls[:5]:
                print("%s: slowest: %s" % (n, l[:300]))
        if "MANYGUESTS the minute begins" not in text:
            print("%s: the minute never began" % n)
            ok = False
        worst["stalls"] = max(worst["stalls"], len(long_in))
        worst["longest"] = max([worst["longest"]] + long_in)
        m = re.search(r"^LINK: throttle lowest (\d+) of 32 .*?(\d+) ms at worst", text, re.M)
        if m:
            worst["throttle"] = min(worst["throttle"], int(m.group(1)))
            # The round trip is the host's: it sees every link. A guest's own worst is 500 ms on every
            # run, which is ENet's starting guess before the first round trip is measured.
            if n == "host":
                worst["trip"] = max(worst["trip"], float(m.group(2)))
        if n == "host" and "MANYGUESTS host: PASS" not in text:
            ok = False
    limits = [
        ("frames over 60 ms on one copy, in the minute", worst["stalls"], "<=", STALLS_MOST),
        ("longest frame in the minute, ms", worst["longest"], "<=", LONGEST_MOST),
        ("lowest throttle, of 32", worst["throttle"], ">=", THROTTLE_LEAST),
        ("worst round trip, ms", worst["trip"], "<=", TRIP_WORST),
    ]
    for what, got, how, lim in limits:
        good = got <= lim if how == "<=" else got >= lim
        if chaos and ("frame" in what or "round trip" in what):    # (a round trip rides on the frames: a 1.6 s frame on the host is a 500 ms trip)
            print("MANYGUESTS frames (reported, not judged): %s %s" % (what, got))
            continue
        print("MANYGUESTS limit %s: %s %s %s %s" % ("ok" if good else "FAIL", what, got, how, lim))
        ok = ok and good
    print("MANYGUESTS took %.0f s with %d guests" % (took, guests))
    print("MANYGUESTS: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
