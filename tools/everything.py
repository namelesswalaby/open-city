#!/usr/bin/env python3
"""Check: everything at once (pool P7; tools/everything.gd says what the players do, and E1 to E9).

Starts one host and two guests of `--everything`, headless, on the game's own map, each with
`--stalls`, a kept-city cache of its own and a time limit; the host leads them through five stops
(home, metro, mill, town, city), about five minutes of play. Prints every copy's EVERYTHING, STALL,
STALLS and LINK lines, then a table, stop by stop and copy by copy: the worst frame after arriving,
frames over 60 ms, the worst frame while arriving, the link's kB/s each way, the bodies, shapes,
nodes, people and vehicles; and the slowest frames of all with what ran in them.

Ends EVERYTHING: PASS or FAIL: the host's verdicts must pass, every copy must end by itself with
code 0, with no ERROR, SCRIPT ERROR or Parse Error line (one kind excepted: ENet's own "Unable to
send packet" with no script under it, as the two guests leave at once; see below). The frame times are reported, not judged:
the sweep and the other slots run beside it on the same machine, so a number here is the machine's
as much as the game's (`tools/manyguests.py` holds the limits, on one stop at a time).

    python3 tools/everything.py [--port=24651] [--godot=<path>] [--break=lift] [--out=everything] [switches...]
        any other switch is passed to every copy: --weather=storm runs it all in a storm (WS9)
        --break=lift: every copy with --lines-break=lift (players in the metro's box are lifted
        onto the land): must end FAIL (E5).
Logs go to .test/everything/host.log, guest1.log, guest2.log (--out=NAME: .test/NAME/ instead).
"""
import os
import re
import shutil
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMES = ["host", "guest1", "guest2"]


def godot(given: str) -> str:
    if given:
        return given
    if os.environ.get("OC_GODOT"):
        return os.environ["OC_GODOT"]
    return shutil.which("godot") or "/Applications/Godot.app/Contents/MacOS/Godot"


def main() -> int:
    port, given, brk, outname = "24651", "", "", "everything"
    passed = []
    for a in sys.argv[1:]:
        if a.startswith("--port="):
            port = a.split("=", 1)[1]
        elif a.startswith("--godot="):
            given = a.split("=", 1)[1]
        elif a.startswith("--break="):
            brk = a.split("=", 1)[1]
        elif a.startswith("--out="):
            outname = a.split("=", 1)[1]
        else:
            passed.append(a)          # (passed on to every copy: --weather=storm for WS9, Iteration 325)
    out = os.path.join(ROOT, ".test", outname)
    os.makedirs(out, exist_ok=True)
    common = [godot(given), "--headless", "--path", ROOT, "--", "--map=base:region"]    # (the game's own map: the metro, the mill and Stanehollow are on it)
    extra = (["--lines-break=lift"] if brk == "lift" else []) + passed
    logs = {n: open(os.path.join(out, n + ".log"), "w") for n in NAMES}
    procs = {}
    began = time.time()
    procs["host"] = subprocess.Popen(common + ["--host", "--everything", "--stalls", "--port=" + port, "--bake-dir=everything_host"] + extra,
                                     stdout=logs["host"], stderr=subprocess.STDOUT)
    time.sleep(8.0)
    for n in NAMES[1:]:
        procs[n] = subprocess.Popen(common + ["--join=127.0.0.1", "--everything", "--stalls", "--port=" + port, "--bake-dir=everything_" + n,
                                     "--player-secret=everything-" + n] + extra,     # (each its own player: two copies on one machine are otherwise one visitor, refused a home)
                                    stdout=logs[n], stderr=subprocess.STDOUT)
        time.sleep(3.0)
    codes = {}
    deadline = began + 600.0
    while len(codes) < len(NAMES) and time.time() < deadline:
        for n in NAMES:
            if n not in codes and procs[n].poll() is not None:
                codes[n] = procs[n].returncode
                if n == "host":
                    deadline = min(deadline, time.time() + 15.0)
        time.sleep(0.5)
    for n in NAMES:
        if n not in codes:
            procs[n].kill()                # (only the copies this script started, by their handles)
            procs[n].wait()
            codes[n] = "timed out"
    for f in logs.values():
        f.close()
    took = time.time() - began

    ok = True
    rows = {}
    slow = []
    for n in NAMES:
        text = open(os.path.join(out, n + ".log"), errors="replace").read()
        stop = "joining"
        for line in text.splitlines():
            m = re.match(r"EVERYTHING stop (\w+) begins", line)
            if m:
                stop = m.group(1)
            if line.startswith(("EVERYTHING", "STALLS:", "LINK:")) or "SCRIPT ERROR" in line or "Parse Error" in line:
                print("%s: %s" % (n, line))
            m = re.match(r"STALL (\d+) ms at ([\d.]+) s; during it: (.*)", line)
            if m:
                slow.append((int(m.group(1)), n, stop, m.group(3)[:160]))
            m = re.match(r"EVERYTHING (\w+) frames \d+: after arriving worst (\d+) ms, 99th ([\d.]+) ms, (\d+) over 60 ms; arriving worst (\d+) ms", line)
            if m:
                rows.setdefault((m.group(1), n), {}).update(worst=m.group(2), p99=m.group(3), over=m.group(4), arrive=m.group(5))
            m = re.match(r"EVERYTHING (\w+) link \d+: sent ([\d.]+) kB/s, received ([\d.]+) kB/s", line)
            if m:
                rows.setdefault((m.group(1), n), {}).update(sent=m.group(2), recv=m.group(3))
            m = re.match(r"EVERYTHING (\w+) world \d+: bodies (\d+), moving bodies (\d+), shapes (\d+), nodes (\d+), people (\d+), vehicles (\d+)", line)
            if m:
                rows.setdefault((m.group(1), n), {}).update(bodies=m.group(2), shapes=m.group(4), nodes=m.group(5), people=m.group(6), cars=m.group(7))
        if codes[n] != 0 or "SCRIPT ERROR" in text or "Parse Error" in text:
            print("%s: did not end well (exit %s); its log is .test/%s/%s.log" % (n, codes[n], outname, n))
            ok = False
        # Every ERROR fails it, but one: ENet's "Unable to send packet on channel 0" with no script
        # under it, as two guests leave in one poll (the engine itself tells the one that left about
        # the other; nothing the game says). With a GDScript backtrace it is the game's own message to
        # a link already gone, which core/main.gd's deferred leave handler is there to stop.
        lines = text.splitlines()
        errors, engine = [], []
        for i, l in enumerate(lines):
            if l.startswith("ERROR"):
                scripted = any("GDScript backtrace" in x for x in lines[i + 1:i + 3])
                if "Unable to send packet on channel 0" in l and not scripted:
                    engine.append(l)
                else:
                    errors.append(l + ("  (" + "; ".join(x.strip() for x in lines[i + 3:i + 5]) + ")" if scripted else ""))
        if engine:
            print("%s: %d of ENet's own sends to a link gone, as the guests left (not judged)" % (n, len(engine)))
        if errors:
            print("%s: %d ERROR lines, the first: %s" % (n, len(errors), errors[0][:300]))
            ok = False
        if n == "host" and "EVERYTHING host: PASS" not in text:
            ok = False
    print("EVERYTHING table: stop copy | worst ms after arriving, 99th, over 60 | arriving worst | kB/s sent, received | bodies, shapes, nodes, people, vehicles")
    for stop in ["home", "metro", "mill", "town", "city"]:
        for n in NAMES:
            r = rows.get((stop, n), {})
            print("EVERYTHING table: %-5s %-6s | %s, %s, %s | %s | %s, %s | %s, %s, %s, %s, %s" % (stop, n, r.get("worst", "-"), r.get("p99", "-"), r.get("over", "-"),
                  r.get("arrive", "-"), r.get("sent", "-"), r.get("recv", "-"), r.get("bodies", "-"), r.get("shapes", "-"), r.get("nodes", "-"), r.get("people", "-"), r.get("cars", "-")))
    slow.sort(reverse=True)
    for ms, n, stop, what in slow[:10]:
        print("EVERYTHING slowest: %d ms, %s, in %s: %s" % (ms, n, stop, what))
    print("EVERYTHING took %.0f s" % took)
    print("EVERYTHING: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
