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
        --soak-break=weather (with --town): the guest works the weather out with Godot's random numbers
        (core/weather.gd godot_random), so "weather worked out alike" must FAIL
        --read: start nothing; judge the logs already in .test/<out>/ (a run still going, or one
        before; no resident memory or open files then, and an unfinished copy is not failed for it)
    python3 tools/soak.py --town [--port=24651] [--mins=60]      (pool P57, "a day in the town, in an hour")
        one host and one guest walking about Stanehollow's cross, the clock at a day a minute, the
        weather's chain on (--rule=base:weather=1 --rule=base:day_length=1, given to both); logs in
        .test/soak_town/. Judged as well (TOWN lines): every hour of the day seen, shops open and shut,
        the bell rung and heard on the guest, the weather turning (two states at least), nobody stuck
        (STUCK_LEAST samples in a row), no frame over WORST_MS after the warm-up on either copy, and
        the guest within tolerance of the host: hour HOUR_TOL, doors open/shut alike in OPEN_TOL of
        the samples, trains within TRAIN_TOL metres, the weather's state alike in STATE_TOL of them.
    python3 tools/soak.py --motorway [--port=24651] [--mins=60]  (pool P73, "an hour beside the motorway")
        the host alone, parked beside the east-west motorway half way along, the clock standing at the
        evening rush (--time=17) with the Traffic rule at its most (--rule=base:traffic=40); logs in
        .test/soak_motorway/. Judged as well (CARS lines): cars came and went (CARS_LEAST each way), none
        stood stuck past CAR_STUCK_MOST s, no two stacked in STACK_RUN looks running (samples), no stray
        (a car driven by the game in no list) at the end, no frame over WORST_MS after the warm-up, and
        the vehicles counted in the tree not growing (judged, as the script lists are).
        --soak-break=cars: the soak itself takes every tenth car it sees out of ambient's list and leaves
        it driving, so "no strays" must FAIL.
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
    "lightning.gd:_done": "square and tick worked, trimmed to the last two ticks once past 400 (core/lightning.gd; read in Iteration 342)",
}


WORST_MS = 100.0       # --town: no frame longer, after the warm-up
HOUR_TOL = 0.25        # hours: the guest's clock against the host's when the host's numbers land
TRAIN_TOL = 3.0        # metres between the two machines' places for the same train
OPEN_TOL = 0.97        # share of the samples with every door alike (a door may turn in the landing)
STATE_TOL = 0.95       # share of the samples with the same weather state
STUCK_LEAST = 3        # town samples in a row with somebody stuck
CARS_LEAST = 30        # --motorway: cars born and gone in the hour, at least (traffic really turned over)
CAR_STUCK_MOST = 180.0 # --motorway: seconds a car may stand stuck (not at a light), at most
STACK_RUN = 3          # --motorway: samples in a row with cars stacked


def _rows(lines, head):
    r = []
    for l in lines:
        if l.startswith(head + " ") and (" role " in l or head == "SOAK match"):
            w = l.split()
            try:
                d = {"min": float(w[2])}
            except ValueError:
                continue
            if len(w) % 2 == 0:
                continue
            for i in range(3, len(w) - 1, 2):
                d[w[i]] = w[i + 1]
            r.append(d)
    return r


def judge_town(out: str) -> bool:
    """The town's lines (tools/soak.gd --soak-town): prints the numbers and returns whether they hold."""
    ok = True
    host = open(os.path.join(out, "host.log"), errors="replace").read().splitlines()
    guest = open(os.path.join(out, "guest1.log"), errors="replace").read().splitlines()
    ht, gt, m = _rows(host, "SOAK town"), _rows(guest, "SOAK town"), _rows(guest, "SOAK match")
    print("TOWN samples: host %d, guest %d, matched %d" % (len(ht), len(gt), len(m)))
    if len(ht) < 10 or len(m) < 10:
        print("TOWN: too few samples")
        return False
    hours = sorted({int(float(r["hour"])) % 24 for r in ht})
    days = [int(r["day"]) for r in ht]
    states = []
    for r in ht:
        if r["state"] not in states:
            states.append(r["state"])
    opens = [int(r["open"]) for r in ht]
    doors = [int(r["doors"]) for r in ht]
    print("TOWN clock: hours seen %d of 24, days %d to %d" % (len(hours), min(days), max(days)))
    print("TOWN shops: doors stood %d to %d, open %d to %d" % (min(doors), max(doors), min(opens), max(opens)))
    print("TOWN weather: states seen %s" % ", ".join(states))
    rang = max(int(r["rang"]) for r in ht)
    heard = max(int(r["ringing"]) for r in gt) if gt else 0
    broke = sum(1 for l in host if l.startswith("SOAK town") and " broke " in l)
    print("TOWN bell: %d locks broken, the host's count %d; ringing on the guest at a sample: %d at most" % (broke, rang, heard))
    def span(key):
        v = [int(r.get(key, 0)) for r in ht]
        return min(v), max(v)
    print("TOWN census (where the town's own people are, People.place): " + "; ".join(
        "%s %d to %d" % ((k[3:],) + span(k)) for k in ("at_home", "at_shops", "at_works", "at_pub", "at_chapel", "at_quarry", "at_fields", "at_other")))
    shop_hours = sorted({int(float(r["hour"])) for r in ht if int(r.get("at_shops", 0)) > 0})
    print("TOWN shops kept by somebody at the hours %s" % (", ".join(str(h) for h in shop_hours) or "none"))
    near_h = [int(r["near"]) for r in ht]
    print("TOWN people: within 150 m of the cross on the host %d to %d (mean %.1f); everyone %d to %d" % (
        min(near_h), max(near_h), sum(near_h) / len(near_h), min(int(r["people"]) for r in ht), max(int(r["people"]) for r in ht)))
    run, longest, most = 0, 0, 0
    for r in ht:
        s = int(r["stuck"])
        most = max(most, s)
        run = run + 1 if s > 0 else 0
        longest = max(longest, run)
    print("TOWN stuck: at most %d at once, the longest run %d samples" % (most, longest))
    worst = {}
    for n, rs in (("host", ht), ("guest", gt)):
        late = [float(r["worst"]) for r in rs if r["min"] >= WARM]
        worst[n] = max(late) if late else 0.0
    m = [d for d in m if "state" in d and d["min"] >= 1.0]       # (the guest's train clock settles in its first seconds)
    trains = [float(d["train_off"]) for d in m]
    offs = [abs(float(d["hour_off"])) for d in m]
    worked = [l.split()[4] for l in guest if l.startswith("SOAK match ") and l.split()[3] == "worked"]
    print("TOWN matched after the first game minute: %d" % len(m))
    worked_same = sum(1 for w in worked if w == "same") / max(1, len(worked))
    print("TOWN weather worked out on the guest for the host's day and hour: alike %d of %d" % (sum(1 for w in worked if w == "same"), len(worked)))
    same_state = sum(1 for d in m if d["state"] == "same") / len(m)
    doors_alike = sum(1 for d in m if int(d["open_differ"]) == 0) / len(m)
    both = [int(d["doors"]) for d in m]
    missing = max(int(d["trains_missing"]) for d in m)
    near_gap = max(abs(int(d["near"].split("/")[0]) - int(d["near"].split("/")[1])) for d in m)
    print("TOWN guest against host: hour off %.3f h at most (mean %.3f); weather alike %.1f%%; doors alike %.1f%% (doors both stand %d to %d); trains apart %.2f m at most (mean %.2f), missing %d; people near the cross apart %d at most" % (
        max(offs), sum(offs) / len(offs), 100 * same_state, 100 * doors_alike, min(both), max(both), max(trains), sum(trains) / len(trains), missing, near_gap))
    print("TOWN frames after warm-up: host worst %.0f ms, guest worst %.0f ms" % (worst["host"], worst["guest"]))
    home_lo, home_hi = span("at_home")
    checks = [
        ("every hour seen", len(hours) == 24),
        ("shops open and shut (people at the shops at some hours, none at others)", span("at_shops")[1] > 0 and span("at_shops")[0] == 0),
        ("people out and home (at home swings by a quarter of the town)", home_hi - home_lo >= max(4, home_hi // 4)),
        ("the weather turns", len(states) >= 2),
        ("nobody stuck", longest < STUCK_LEAST),
        ("no frame over %.0f ms" % WORST_MS, max(worst.values()) <= WORST_MS),
        ("hour within %.2f h" % HOUR_TOL, max(offs) <= HOUR_TOL),
        ("doors alike", doors_alike >= OPEN_TOL),
        ("trains within %.0f m" % TRAIN_TOL, max(trains) <= TRAIN_TOL and missing == 0),
        ("weather alike (the keeper's state)", same_state >= STATE_TOL),
        ("weather worked out alike for the same hour", len(worked) > 0 and worked_same == 1.0),
    ]
    if max(doors) > 0:
        checks += [("doors open and shut", max(opens) > 0 and min(opens) < max(doors)),
                   ("the bell rung and heard on the guest", rang > 0 and heard > 0)]
    else:
        print("TOWN doors and the bell: NOT TESTED (no shop door stood within reach of the cross on any sample)")
    for name, good in checks:
        print("TOWN %s: %s" % (name, "ok" if good else "FAIL"))
        ok = ok and good
    return ok


def judge_motorway(out: str) -> bool:
    """The motorway's lines (tools/soak.gd --soak-motorway): prints the numbers and returns whether they hold."""
    host = open(os.path.join(out, "host.log"), errors="replace").read().splitlines()
    rows = _rows(host, "SOAK cars")
    print("CARS samples: %d" % len(rows))
    if len(rows) < 3:
        print("CARS: too few samples")
        return False
    for l in host:
        if l.startswith("SOAK motorway"):
            print("CARS " + l[5:])
    f = lambda r, k: float(r[k])
    warm = [r for r in rows if r["min"] >= WARM] or rows
    alive = [f(r, "alive") for r in warm]
    near = [f(r, "near") for r in warm]
    veh = [f(r, "vehicles") for r in warm]
    last = rows[-1]
    print("CARS alive after warm-up %d to %d (mean %.1f), within 150 m of the host %d to %d (mean %.1f); wanted at the end %d" % (
        min(alive), max(alive), sum(alive) / len(alive), min(near), max(near), sum(near) / len(near), f(last, "wanted")))
    print("CARS in the hour: born %d, gone %d (ambient: sent %d, faded out in view %d); vehicles in the tree %d to %d" % (
        f(last, "born"), f(last, "gone"), f(last, "sent"), f(last, "faded"), min(veh), max(veh)))
    run, longest = 0, 0
    for r in rows:
        run = run + 1 if f(r, "stacked_most") > 0 else 0
        longest = max(longest, run)
    stacked_samples = sum(1 for r in rows if f(r, "stacked_most") > 0)
    print("CARS stuck: at most %d at once, the longest stand %.0f s; stacked: in %d samples, the longest run %d" % (
        max(f(r, "stuck") for r in rows), f(last, "stuck_most"), stacked_samples, longest))
    print("CARS strays (driven by the game, in no list): at the end %d, at most %d" % (f(last, "strays"), max(f(r, "strays") for r in rows)))
    worsts = sorted(f(r, "worst") for r in warm[1:]) or [0.0]
    worst = worsts[-1]
    over = [r["min"] for r in warm[1:] if f(r, "worst") > WORST_MS]
    print("CARS frames after warm-up: the worst %.0f ms; a sample's worst frame: median %.0f ms, 90th centile %.0f ms; samples with one over %.0f ms: %d of %d%s" % (
        worst, worsts[len(worsts) // 2], worsts[int(len(worsts) * 0.9)], WORST_MS, len(over), len(worsts),
        (" (minutes %s)" % ", ".join("%.0f" % m for m in over[:12])) if over else ""))
    checks = [
        ("traffic turned over (born and gone %d each, at least)" % CARS_LEAST, f(last, "born") >= CARS_LEAST and f(last, "gone") >= CARS_LEAST),
        ("cars about the host (some within 150 m in most samples)", sum(1 for n in near if n > 0) >= 0.8 * len(near)),
        ("no car stuck past %.0f s" % CAR_STUCK_MOST, f(last, "stuck_most") <= CAR_STUCK_MOST),
        ("no cars stacked %d samples running" % STACK_RUN, longest < STACK_RUN),
        ("no strays", f(last, "strays") == 0 and max(f(r, "strays") for r in rows) <= 2),
        ("no frame over %.0f ms" % WORST_MS, worst <= WORST_MS),
    ]
    ok = True
    for name, good in checks:
        print("CARS %s: %s" % (name, "ok" if good else "FAIL"))
        ok = ok and good
    return ok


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
    global NAMES
    port, mins, given, outname, read = "24651", "30", "", "soak", False
    town = "--town" in sys.argv[1:]
    motorway = "--motorway" in sys.argv[1:]
    if town:
        NAMES = ["host", "guest1"]
        mins, outname = "60", "soak_town"
    if motorway:
        NAMES = ["host"]
        mins, outname = "60", "soak_motorway"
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
        elif a in ("--town", "--motorway"):
            pass
        else:
            extra.append(a)          # (passed on to every copy: a --soak-break=... for instance)
    if town:
        extra = ["--soak-town", "--rule=base:weather=1", "--rule=base:day_length=1"] + extra
    if motorway:
        extra = ["--soak-motorway", "--time=17", "--rule=base:traffic=40"] + extra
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
        cache = "soak" if outname in ("soak", "soak_town", "soak_motorway") else outname     # (--out=NAME: a kept city of its own, so two runs never share one)
        procs["host"] = subprocess.Popen(common + ["--host", "--bake-dir=%s_host" % cache], stdout=logs["host"], stderr=subprocess.STDOUT)
        time.sleep(8.0)
        for n in NAMES[1:]:
            procs[n] = subprocess.Popen(common + ["--join=127.0.0.1", "--bake-dir=%s_%s" % (cache, n), "--player-secret=soak-" + n],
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
        if town:
            # In the town the people out (and the cars) swing with the hour and the weather (49 to 68 at
            # the same hour, Iteration 342): a list each person or car holds is judged per head, scaled
            # to the mean head count, so a list that grows per person still GROWS and a crowd does not.
            for per, heads in (("list figure.gd:", "people"), ("list npc.gd:", "people"), ("list vehicle.gd:", "vehicles")):
                count = dict(series.get(heads, []))
                if not count:
                    continue
                mean = sum(count.values()) / len(count)
                for key in [k for k in series if k.startswith(per)]:
                    series[key] = [(t, v / count[t] * mean) for t, v in series[key] if count.get(t)]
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
            if (town or motorway) and grows and key.startswith("list "):
                # (--town: the crowd and the cars swing with the hour and the weather; --motorway: walkers
                # come by in nines, 0 to 18, and each passing car has its driver; a list that only
                # swings in its own range is not growing. It GROWS when its last third also reaches
                # above everything before it, as a leak does.)
                warm = [p for p in series[key] if p[0] >= WARM]
                cut = warm[-1][0] - (warm[-1][0] - warm[0][0]) / 3.0
                before = [p[1] for p in warm if p[0] < cut]
                after = [p[1] for p in warm if p[0] >= cut]
                if before and after and max(after) <= max(before):
                    grows = False
                    print("SOAK %-6s %-40s swings %.1f to %.1f, no new high in the last third" % (n, key, min(p[1] for p in warm), max(p[1] for p in warm)))
            bounded = MAP_BOUNDED.get(key[5:]) if key.startswith("list ") else None
            judged = (key.startswith("list ") and not bounded) or key in ("orphans", "files") or (motorway and key == "vehicles")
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
    if town and not judge_town(out):
        ok = False
    if motorway and not judge_motorway(out):
        ok = False
    print("SOAK took %.0f s" % took)
    print("SOAK: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
