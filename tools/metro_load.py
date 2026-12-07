#!/usr/bin/env python3
"""Check: the metro under load (pool P33; tools/metro_load.gd says what the players do).

Starts one host and two guests of `--metro-load`, headless, on the game's own map (the region), each with
a kept-city cache of its own and a time limit: the host rides a Ditch line train, guest 1 steps into the
host's train's doorways station after station, guest 2 rides a train of the other ride, the day's clock at
a day a minute. Every game minute each copy prints an MLOAD sample line; this script adds each process's
resident memory, read from outside every minute, and judges:

    ends      every copy ends by itself with code 0, no ERROR (ENet's own "Unable to send packet" with no
              script under it excepted), SCRIPT ERROR or Parse Error line
    aboard    the host and guest 2 boarded, and were off their train at most OFF_MOST seconds in all
    doors     guest 1 stepped into a doorway at least DOOR_STEPS times and was put in or out every time,
              none stuck, and none later than DOOR_MOST s past the moment the doors would shut; no player carried in a doorway
              of a running train
    riders    the host's trains had riders, and none was ever more than 0.01 m outside their car
    match     each guest's cars, every 0.25 s, within MATCH m of where the host's clock put them (moving)
    clock     the day's clock passed midnight at least once a game minute, less one
Reported, not judged: memory (Godot's and resident) after a 5-minute warm-up and its growth a minute, the
worst frame and frames over 50 ms each minute, each guest's kB/s, people, riders, cars made.

    python3 tools/metro_load.py [--port=24631] [--mins=30] [--godot=<path>] [--out=metro_load] [--read]
        [--break=doors]  the host's doorways hold their train 60 s: doors must FAIL
        [--break=clock]  each guest's trains' clock a second out (--trains-break=clock): match must FAIL
Logs go to .test/metro_load/host.log, guest1.log, guest2.log.
"""
import os
import re
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from soak import godot, outside, judge  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMES = ["host", "guest1", "guest2"]
OFF_MOST = 2.0
DOOR_STEPS = 5
DOOR_MOST = 6.0           # seconds past the moment the doors would shut: door_hold (4 s) and two to spare
MATCH = 1.0


def main() -> int:
    port, mins, given, outname, read, brk = "24631", "30", "", "metro_load", False, ""
    for a in sys.argv[1:]:
        if a.startswith("--port="):
            port = a.split("=", 1)[1]
        elif a.startswith("--mins="):
            mins = a.split("=", 1)[1]
        elif a.startswith("--godot="):
            given = a.split("=", 1)[1]
        elif a.startswith("--out="):
            outname = a.split("=", 1)[1]
        elif a.startswith("--break="):
            brk = a.split("=", 1)[1]
        elif a == "--read":
            read = True
    out = os.path.join(ROOT, ".test", outname)
    os.makedirs(out, exist_ok=True)
    seen = {n: [] for n in NAMES}
    took = 0.0
    if read:
        codes = {n: 0 for n in NAMES}
    else:
        common = [godot(given), "--headless", "--path", ROOT, "--", "--map=base:region", "--metro-load", "--mins=" + mins, "--port=" + port]
        extra = {"host": ["--mload-break=doors"] if brk == "doors" else [],
                 "guest": ["--trains-break=clock"] if brk == "clock" else []}
        logs = {n: open(os.path.join(out, n + ".log"), "w") for n in NAMES}
        tag = "mload" if outname == "metro_load" else "mload_" + re.sub(r"[^A-Za-z0-9]", "_", outname)      # (a kept-city cache of each copy's own, and each run's own)
        procs = {}
        began = time.time()
        procs["host"] = subprocess.Popen(common + ["--host", "--bake-dir=%s_host" % tag] + extra["host"], stdout=logs["host"], stderr=subprocess.STDOUT)
        time.sleep(8.0)
        for n in NAMES[1:]:
            procs[n] = subprocess.Popen(common + ["--join=127.0.0.1", "--bake-dir=%s_%s" % (tag, n), "--player-secret=mload-" + n] + extra["guest"],
                                        stdout=logs[n], stderr=subprocess.STDOUT)
            time.sleep(3.0)
        codes = {}
        deadline = began + float(mins) * 60.0 * 1.6 + 700.0
        next_look = time.time()
        while len(codes) < len(NAMES) and time.time() < deadline:
            for n in NAMES:
                if n not in codes and procs[n].poll() is not None:
                    codes[n] = procs[n].returncode
                    if n == "host":
                        deadline = min(deadline, time.time() + 30.0)
            if time.time() >= next_look:
                next_look += 60.0
                for n in NAMES:
                    if n not in codes:
                        rss, _files = outside(procs[n].pid)
                        seen[n].append(((time.time() - began) / 60.0, rss))
            time.sleep(0.5)
        for n in NAMES:
            if n not in codes:
                procs[n].kill()                # (only the copies this script started, by their handles)
                procs[n].wait()
                codes[n] = "timed out"
        for f in logs.values():
            f.close()
        took = time.time() - began

    verdicts = []

    def verdict(name, ok, text):
        verdicts.append((name, ok))
        print("MLOAD %s: %s: %s" % ("ok" if ok else "FAIL", name, text))

    texts = {n: open(os.path.join(out, n + ".log"), errors="replace").read() for n in NAMES}
    samples = {n: [] for n in NAMES}
    bad_end = []
    for n in NAMES:
        lines = texts[n].splitlines()
        for line in lines:
            if line.startswith("MLOAD sample"):
                w = line.split()
                d = {"min": float(w[2])}
                for i in range(3, len(w) - 1, 2):
                    try:
                        d[w[i]] = float(w[i + 1])
                    except ValueError:
                        pass
                samples[n].append(d)
            elif line.startswith(("MLOAD ride", "MLOAD host", "MLOAD guest", "MLOAD 0", "MLOAD 1", "MLOAD 2", "MLOAD carried", "MLOAD doorway")) or "SCRIPT ERROR" in line or "Parse Error" in line:
                print("%s: %s" % (n, line[:300]))
        errors = []
        for i, l in enumerate(lines):
            if l.startswith("ERROR") or "SCRIPT ERROR" in l or "Parse Error" in l:
                scripted = any("GDScript backtrace" in x for x in lines[i + 1:i + 3])
                if not ("Unable to send packet on channel 0" in l and not scripted):
                    errors.append(l)
        if codes[n] != 0 or errors:
            bad_end.append("%s exit %s, %d error lines%s" % (n, codes[n], len(errors), (", the first: " + errors[0][:200]) if errors else ""))
    verdict("ends", not bad_end, "; ".join(bad_end) if bad_end else "all three ended with code 0 and no error line")

    def aboard_of(n, who):
        m = re.search(r"MLOAD %d: aboard (\S+) \((\S+)\) after (\d+) s: (\w+)" % who, texts[n])
        off = sum(s.get("off", 0.0) for s in samples[n])
        return m, off
    # (the roles go by the guests' peer ids, not by the order they were started: find each by its lines)
    g1 = next((n for n in NAMES[1:] if "MLOAD guest: role 1" in texts[n]), "guest1")
    g2 = next((n for n in NAMES[1:] if "MLOAD guest: role 2" in texts[n]), "guest2")
    hm, hoff = aboard_of("host", 0)
    gm, goff = aboard_of(g2, 2)
    verdict("aboard", bool(hm and hm.group(4) == "true" and gm and gm.group(4) == "true" and hoff <= OFF_MOST and goff <= OFF_MOST),
            "the host on %s, off it %.1f s in all; guest 2 on %s, off it %.1f s (%.0f)" % (hm.group(2) if hm else "nothing", hoff, gm.group(2) if gm else "nothing", goff, OFF_MOST))

    steps = re.findall(r"MLOAD door [\d.]+ (-?[\d.]+) (\w+)", texts[g1])
    doors = re.findall(r"MLOAD doors [\d.]+ episodes (\d+) longest ([\d.]+) carried (\d+) holds (\d+) moved (\d+) longest_hold ([\d.]+)", texts["host"])
    last = doors[-1] if doors else ("0", "0", "0", "0", "0", "0")
    stuck = [s for s in steps if s[1] == "stuck"]
    longest_step = max([float(s[0]) for s in steps] or [0.0])
    verdict("doors", len(steps) >= DOOR_STEPS and not stuck and longest_step <= DOOR_MOST and last[2] == "0",
            "guest 1 stepped into a doorway %d times (%d): %d put in, %d put out, %d stuck, the longest %.1f s past the moment the doors would shut (%.0f); the host saw %s people in doorways, the longest there %s s (doors open or held), %s carried in a running train's doorway; door holds %s, moved %s, the longest hold %s s" % (
                len(steps), DOOR_STEPS, sum(1 for s in steps if s[1] == "in"), sum(1 for s in steps if s[1] == "out"), len(stuck), longest_step, DOOR_MOST, last[0], last[1], last[2], last[3], last[4], last[5]))

    riders = re.findall(r"MLOAD riders [\d.]+ now (\d+) looked (\d+) worst ([\d.]+) out (\d+)", texts["host"])
    most_riders = max([int(r[0]) for r in riders] or [0])
    rl = riders[-1] if riders else ("0", "0", "1", "1")
    verdict("riders", most_riders > 0 and int(rl[1]) > 1000 and int(rl[3]) == 0,
            "up to %d riders in the host's trains; %s looks, at worst %s m outside their car, %s over 0.01 m" % (most_riders, rl[1], rl[2], rl[3]))

    match_ok = True
    parts = []
    for g in ("1", "2"):
        ms = re.findall(r"MLOAD match [\d.]+ guest %s rows (\d+) worst ([\d.]+) worst_moving ([\d.]+) settling (\d+)" % g, texts["host"])
        rows = sum(int(x[0]) for x in ms)
        wm = max([float(x[2]) for x in ms] or [99.0])
        wa = max([float(x[1]) for x in ms] or [99.0])
        st = sum(int(x[3]) for x in ms)
        match_ok = match_ok and rows > 100 and wm <= MATCH
        parts.append("guest %s: %d looks in %d batches, the worst moving %.3f m, standing or not %.3f m, %d left out by a change of word" % (g, rows, len(ms), wm, wa, st))
    verdict("match", match_ok, "; ".join(parts) + " (%.1f)" % MATCH)

    days = re.findall(r"MLOAD days ([\d.]+) (\d+)", texts["host"])
    dm, dn = (float(days[-1][0]), int(days[-1][1])) if days else (0.0, 0)
    verdict("clock", dn >= max(1, int(dm) - 1), "%d midnights in %.1f game minutes" % (dn, dm))

    print("MLOAD figures (after a 5-minute warm-up: first -> end, a minute; worst frame and kB/s: the largest):")
    for n in NAMES:
        ss = samples[n]
        if not ss:
            print("  %s: no samples" % n)
            continue
        for key in ("mem", "nodes", "objects", "orphans"):
            r = judge([(s["min"], s[key]) for s in ss if key in s])
            if r:
                print("  %-6s %-8s %10.1f -> %10.1f, %+8.2f a minute, last third %+8.2f%s" % (n, key, r[0], r[1], r[2], r[3], "  still climbing" if r[4] else ""))
        r = judge([(p[0], p[1]) for p in seen[n] if p[1] >= 0])
        if r:
            print("  %-6s %-8s %10.1f -> %10.1f MB, %+8.2f a minute, last third %+8.2f%s" % (n, "rss", r[0], r[1], r[2], r[3], "  still climbing" if r[4] else ""))
        after = [s for s in ss if s["min"] >= 1.0]
        if after:
            print("  %-6s worst frame %.0f ms (minute %.0f), frames over 50 ms %d in all, the most in a minute %d; sent %.1f kB/s, received %.1f kB/s at most (%.1f / %.1f on average); people up to %d, riders up to %d, cars up to %d" % (
                n, max(s["worst"] for s in after), max(after, key=lambda s: s["worst"])["min"], sum(s["slow"] for s in after), max(s["slow"] for s in after),
                max(s["sent"] for s in after), max(s["recv"] for s in after), sum(s["sent"] for s in after) / len(after), sum(s["recv"] for s in after) / len(after),
                max(s["people"] for s in after), max(s["riders"] for s in after), max(s["shown"] for s in after)))
    failed = [v[0] for v in verdicts if not v[1]]
    print("MLOAD took %.0f s" % took)
    print("METRO_LOAD: %s" % ("PASS" if not failed else "FAIL (%s)" % ", ".join(failed)))
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
