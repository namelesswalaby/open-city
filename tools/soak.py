#!/usr/bin/env python3
"""Check: a long soak, does anything grow? (pool P12; tools/soak.gd says what the players do).

Starts one host and two guests of `--soak`, headless, on the game's own map, each with a kept-city
cache of its own and a time limit; the host is carried along the motorway (the bot), guest 1 walks
and shoots about the spawn, guest 2 is carried along the motorway from its other end. Every minute of
game time each copy prints a SOAK sample line (memory, objects, resources, nodes, orphan nodes, bodies,
shapes, the loader's queues, its link's kB/s, people, vehicles) and a census of its scripts' lists; this
script adds each process's resident memory and open files, read from outside every SAMPLE seconds.

Then, for every figure of every copy: its value after the warm-up (WARM minutes), at the end, the growth
a minute over the whole and over the last third, and whether it levelled off. A figure is said to GROW
when its last third still climbs by more than its own share (SLOPE_LEAST of its size a minute, and more
than FLOOR in the third in all). Ends SOAK: PASS or FAIL: every copy must end by itself with code 0, with
no ERROR, SCRIPT ERROR or Parse Error line (ENet's own "Unable to send packet" with no script under it
excepted, as in tools/everything.py), and no script list, orphan count or open-file count may GROW
(those are leaks with a name; memory, objects and nodes are reported, the engine's own pools rise and
settle on their own time).

    python3 tools/soak.py [--port=24651] [--mins=30] [--godot=<path>] [--out=soak] [--read]
        --read: start nothing; judge the logs already in .test/<out>/ (a run still going, or one
        before; no resident memory or open files then, and an unfinished copy is not failed for it)
Logs go to .test/soak/host.log, guest1.log, guest2.log (--out=NAME: .test/NAME/ instead).
"""
import os
import re
import shutil
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMES = ["host", "guest1", "guest2"]
WARM = 5.0                # minutes: the city first built, the caches first filled
SLOPE_LEAST = 0.002       # of the figure's size, a minute, in the last third
FLOOR = 8                 # the last third must add more than this in all
SAMPLE = 60.0
KEEPER_US = 300        # the weather keeper's step, a frame on average (Iteration 287, WS3 and WS9)
# Lists that fill as the players go somewhere new and are bounded by the map itself (a memo per square,
# junction, lane or kind of piece; Iteration 275 read each): reported as "bounded by the map", not failed.
# A new list is not added here without reading that it cannot outgrow the map.
MAP_BOUNDED = {
    "city.gd:_lines": "a lane into a junction",
    "city.gd:_lands": "a square's land",
    "city.gd:_est": "a kind of piece, block and ways",
    "city.gd:_near_in": "a square whose real square is in",
    "city.gd:_up": "a square with something built on it",
    "ambient.gd:_sizes_of": "a junction",
    "bake_ahead.gd:done": "a square's kept file",
    "bake_ahead.gd:idle_list": "a square the idle bake baked",
    "windows.gd:broken": "a pane, broken until mended (the world's state, sent to every machine)",
    "windows.gd:_panes": "a broken pane drawn",
}


def godot(given: str) -> str:
    if given:
        return given
    if os.environ.get("OC_GODOT"):
        return os.environ["OC_GODOT"]
    return shutil.which("godot") or "/Applications/Godot.app/Contents/MacOS/Godot"


def outside(pid: int) -> tuple:
    """Resident memory (MB) and open files of one process, read with ps and lsof."""
    rss, files = -1.0, -1
    try:
        rss = int(subprocess.run(["ps", "-o", "rss=", "-p", str(pid)], capture_output=True, text=True, timeout=20).stdout.strip() or -1024) / 1024.0
        out = subprocess.run(["lsof", "-n", "-P", "-p", str(pid)], capture_output=True, text=True, timeout=30).stdout
        files = max(0, len(out.splitlines()) - 1)
    except (subprocess.TimeoutExpired, ValueError):
        pass
    return rss, files


def slope(points: list) -> float:
    """Least-squares growth a minute of [(minute, value)]."""
    if len(points) < 2:
        return 0.0
    n = len(points)
    mx = sum(p[0] for p in points) / n
    my = sum(p[1] for p in points) / n
    d = sum((p[0] - mx) ** 2 for p in points)
    return 0.0 if d == 0 else sum((p[0] - mx) * (p[1] - my) for p in points) / d


def judge(points: list) -> tuple:
    """(value after warm-up, value at the end, growth a minute after warm-up, in the last third, grows?)"""
    warm = [p for p in points if p[0] >= WARM]
    if len(warm) < 3:
        return None
    end = warm[-1][0]
    third = [p for p in warm if p[0] >= end - (end - warm[0][0]) / 3.0]
    s_all, s_last = slope(warm), slope(third)
    size = max(1.0, abs(warm[-1][1]))
    added = s_last * (third[-1][0] - third[0][0])
    grows = s_last > SLOPE_LEAST * size and added > FLOOR
    return warm[0][1], warm[-1][1], s_all, s_last, grows


def main() -> int:
    port, mins, given, outname, read = "24651", "30", "", "soak", False
    extra = []
    for a in sys.argv[1:]:
        if a.startswith("--port="):
            port = a.split("=", 1)[1]
        elif a.startswith("--mins="):
            mins = a.split("=", 1)[1]
        elif a.startswith("--godot="):
            given = a.split("=", 1)[1]
        elif a.startswith("--out="):
            outname = a.split("=", 1)[1]
        elif a == "--read":
            read = True
        else:
            extra.append(a)          # (passed on to every copy: a --soak-break=... for instance)
    out = os.path.join(ROOT, ".test", outname)
    os.makedirs(out, exist_ok=True)
    seen = {n: [] for n in NAMES}       # [(minute since start, rss MB, open files)]
    if read:
        codes, took = {n: 0 for n in NAMES}, 0.0
    else:
        common = [godot(given), "--headless", "--path", ROOT, "--", "--map=base:region", "--soak", "--mins=" + mins, "--port=" + port] + extra
        logs = {n: open(os.path.join(out, n + ".log"), "w") for n in NAMES}
        procs = {}
        began = time.time()
        procs["host"] = subprocess.Popen(common + ["--host", "--bake-dir=soak_host"], stdout=logs["host"], stderr=subprocess.STDOUT)
        time.sleep(8.0)
        for n in NAMES[1:]:
            procs[n] = subprocess.Popen(common + ["--join=127.0.0.1", "--bake-dir=soak_" + n, "--player-secret=soak-" + n],
                                        stdout=logs[n], stderr=subprocess.STDOUT)
            time.sleep(3.0)
        codes = {}
        deadline = began + float(mins) * 60.0 * 1.6 + 400.0
        next_look = time.time()
        while len(codes) < len(NAMES) and time.time() < deadline:
            for n in NAMES:
                if n not in codes and procs[n].poll() is not None:
                    codes[n] = procs[n].returncode
                    if n == "host":
                        deadline = min(deadline, time.time() + 20.0)
            if time.time() >= next_look:
                next_look += SAMPLE
                for n in NAMES:
                    if n not in codes:
                        rss, files = outside(procs[n].pid)
                        seen[n].append(((time.time() - began) / 60.0, rss, files))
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
    growing = []
    weather, states = {}, {}
    for n in NAMES:
        text = open(os.path.join(out, n + ".log"), errors="replace").read()
        lines = text.splitlines()
        series = {}
        for line in lines:
            if line.startswith("SOAK sample"):
                w = line.split()
                minute = float(w[2])
                for i in range(3, len(w) - 1, 2):
                    try:
                        series.setdefault(w[i], []).append((minute, float(w[i + 1])))
                    except ValueError:
                        pass
            if line.startswith("SOAK weather"):       # (WS9: the keeper's cost, the day, the state; tools/soak.gd)
                w = line.split()
                minute = float(w[2])
                for i in range(3, len(w) - 1, 2):
                    if w[i] == "state":
                        states.setdefault(n, []).append(w[i + 1])
                        continue
                    try:
                        weather.setdefault(n, {}).setdefault(w[i], []).append((minute, float(w[i + 1])))
                    except ValueError:
                        pass
            m = re.match(r"SOAK list ([\d.]+) (\S+) (\d+)$", line)
            if m:
                series.setdefault("list " + m.group(2), []).append((float(m.group(1)), float(m.group(3))))
            if line.startswith(("SOAK host", "SOAK guest")) or "SCRIPT ERROR" in line or "Parse Error" in line:
                print("%s: %s" % (n, line))
        series["rss"] = [(p[0], p[1]) for p in seen[n] if p[1] >= 0]
        series["files"] = [(p[0], p[2]) for p in seen[n] if p[2] >= 0]
        if codes[n] != 0 or "SCRIPT ERROR" in text or "Parse Error" in text:
            print("%s: did not end well (exit %s); its log is .test/%s/%s.log" % (n, codes[n], outname, n))
            ok = False
        errors = []
        for i, l in enumerate(lines):
            if l.startswith("ERROR"):
                scripted = any("GDScript backtrace" in x for x in lines[i + 1:i + 3])
                if not ("Unable to send packet on channel 0" in l and not scripted):
                    errors.append(l)
        if errors:
            print("%s: %d ERROR lines, the first: %s" % (n, len(errors), errors[0][:300]))
            ok = False
        samples = len(series.get("mem", []))
        print("SOAK %s: %d samples" % (n, samples))
        for key in sorted(series):
            if key in ("sent", "recv", "worst", "build", "wake"):
                r = judge(series[key])
                if r:
                    print("SOAK %-6s %-40s after warm-up %.1f, end %.1f, largest %.1f" % (n, key, r[0], r[1], max(p[1] for p in series[key])))
                continue
            r = judge(series[key])
            if r is None:
                continue
            first, last, s_all, s_last, grows = r
            bounded = MAP_BOUNDED.get(key[5:]) if key.startswith("list ") else None
            judged = (key.startswith("list ") and not bounded) or key in ("orphans", "files")
            if grows or not key.startswith("list "):
                print("SOAK %-6s %-40s %10.1f -> %10.1f, %+8.2f a minute, last third %+8.2f%s" % (n, key, first, last, s_all, s_last,
                      ("  GROWS" + ("" if judged else " (bounded by the map, one for each %s)" % bounded if bounded else " (reported)")) if grows else ""))
            if grows and judged:
                growing.append("%s %s" % (n, key))
    if growing:
        print("SOAK growing without levelling off: " + "; ".join(growing))
        ok = False
    # The weather (WS9, Iteration 325): reported for every copy that printed SOAK weather lines; the
    # keeper's step is judged, under KEEPER_US a frame on average in every sample after the first.
    for n in NAMES:
        wx = weather.get(n)
        if not wx:
            continue
        seen_states = []
        for st in states.get(n, []):
            if st not in seen_states:
                seen_states.append(st)
        days = [p[1] for p in wx.get("day", [])]
        means = [p[1] for p in wx.get("keeper_us", [])[1:]] or [p[1] for p in wx.get("keeper_us", [])]
        worsts = [p[1] for p in wx.get("keeper_worst_us", [])]
        strikes = [p[1] for p in wx.get("strikes", [])]
        print("SOAK weather %-6s days %s to %s, states seen %s; strikes %d; the keeper's step: mean %.1f to %.1f us a frame, the worst frame %d us" % (
            n, int(min(days)) if days else "-", int(max(days)) if days else "-", ", ".join(seen_states) or "-",
            int(max(strikes)) if strikes else 0, min(means) if means else 0, max(means) if means else 0, int(max(worsts)) if worsts else 0))
        if means and max(means) >= KEEPER_US:
            print("SOAK weather %s: the keeper's step %.1f us on average in a sample, over %d" % (n, max(means), KEEPER_US))
            ok = False
    print("SOAK took %.0f s" % took)
    print("SOAK: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
