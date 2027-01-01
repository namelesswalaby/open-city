#!/usr/bin/env python3
"""Did a change make the drive or the helicopter flight worse? The same runs on two builds, set side by side.

    python3 tools/drive_compare.py run OUT --godot GODOT [--project FOLDER] [--headless] [--port N] [--legs oxgate,city,flight_clear,flight_storm] [--made-fault] [-- extra switches]
    python3 tools/drive_compare.py compare BEFORE[,BEFORE2...] AFTER [--legs city]
    python3 tools/drive_compare.py film --godot GODOT [--project FOLDER] [--port N]
    python3 tools/drive_compare.py --selftest [--break=blind]

`run` makes each run of LEGS, one after another, and keeps OUT/<leg>.log:
  the drives with --longdrive (tools/longdrive.gd: the player carried along a fixed line, traffic and people as in play), in a
  1920x1080 window unless --headless, with no frame cap, so a frame's time is what it cost;
  the flights with --helipopin (tools/heli_popin.gd: what is drawn all at once in view of a helicopter), in a held clear sky and
  in a held storm. They count, they do not time, so they always run without a window.
`compare` reads such folders and prints each number beside the other. Give it two runs of the earlier build, with a comma between:
one run can hold a long frame that is the computer's and not the build's, so the worse of the earlier runs is what the later one is
held against. It ends with one line:
    DRIVECOMPARE: PASS            nothing is worse by more than LIMITS and FLIGHT_LIMITS allow
    DRIVECOMPARE: PASS WITH NEW FREEZES: N   the same, but N freezes named above were not in an earlier run near that place, or are
                                  over GROWN times as long as there. Look at them: this is not "no freezes"
    DRIVECOMPARE: FAIL: ...       what got worse, in which run. Run that build's leg once more before believing it
    DRIVECOMPARE: UNKNOWN: ...    a run is missing or did not end, the two were not made the same way (window, settings, switches),
                                  something else kept the computer busy just before the run, or a log is full: nothing is judged
With two earlier runs the worse one sets the limit, so one bad earlier run loosens it: look at both. Extra switches are kept in
the log: runs with different ones are not judged, unless one side was made with --made-fault (a fault put in on purpose).
Exit 0, 3 (new freezes), 1 or 2. Both folders must come from the same machine: times from two machines say nothing beside each other.
`film` flies both flights in a 1920x1080 window with nothing measured on top, for a person to watch or to film.
It judges only what is listed in the two limits. --longdrive's and --helipopin's own verdicts are told, not judged.
"""
import contextlib
import io
import os
import re
import subprocess
import sys
import tempfile
import time

# The line of each drive, x,z;x,z;..., its speed (m/s) and its length in seconds.
LEGS = {
    "oxgate": ("-4300,7950;-9650,7950", 30, 180),                              # Oxgate's Main Street, its bridge, West Ox
    "city": ("-1350,-450;-750,-450;-250,-450;-211,49;400,49;400,700", 20, 145),   # the west bridge, the Ditch Line's mouth, downtown
}
STILL = ["--host", "--helipopin", "--farcar-make", "--map=base:region", "--helipopin-only=middle,edge", "--helipopin-heights=40,150", "--rule=base:weather=1"]
FLIGHTS = {"flight_clear": "--rule=base:weather_hold=1", "flight_storm": "--rule=base:weather_hold=5"}
ALL = list(LEGS) + list(FLIGHTS)
FREEZE = 100.0     # ms: a frame this long is a freeze (tools/longdrive.gd tells every frame of 50 ms or more)
GROWN = 1.5        # a freeze this many times as long as the old one in its place is a new one
START = 5          # s: freezes this early are the world still filling up round the player; told, not counted
PLACED = 1000      # frames of 50 ms or more that one log places: LONG_MOST in tools/longdrive.gd
BUSY = 25.0        # percent of the processor or the disk in use before a run starts: over this, its times are not to be trusted
OTHER = ", another copy of Godot or Blender running"
# number -> (what it is, how many times as much is allowed, and how much more on top)
LIMITS = {
    "freezes": ("freezes (frames of %d ms or more)" % FREEZE, 1.0, 1),
    "longest": ("the longest frame after the start, ms", 1.5, 50.0),
    "lost": ("time in frames of 50 ms or more, ms", 1.5, 300.0),
    "over33": ("frames over 33.3 ms", 1.5, 5),
    "median": ("middle frame, ms", 1.15, 0.5),
    "p99": ("99th of 100 frames, ms", 1.25, 2.0),
    "card": ("the card's frame, ms", 1.2, 0.5),
    "memory": ("game memory, MB", 1.15, 50),
    "video": ("card memory, MB", 1.15, 100),
}
FLIGHT_LIMITS = {
    "walls": ("walls, roads or ground popping in, a minute", 1.35, 3.0),
    "pops": ("everything popping in, a minute", 1.25, 20.0),
}


# A copy whose import is not whole runs all the same, with buildings missing, and its numbers mean nothing.
MISSING = r"^(?:SCRIPT ERROR:|ERROR: .*(?:non-existent resource|Resource file not found|Failed loading resource|Can't load dependency|No loader found for resource))"


def read(path):
    """The numbers of one drive's log, or a string saying why there are none."""
    if not os.path.exists(path):
        return "no log"
    text = open(path, encoding="utf-8", errors="replace").read()
    how = re.search(r"^DRIVECOMPARE made: (.*)$", text, re.M)
    missing = len(re.findall(MISSING, text, re.M))
    if missing:
        return "%d errors: a file was missing or a script failed, so it was not the whole game (import the folder again)" % missing
    extra = re.search(r"^DRIVECOMPARE extra: (made fault, )?(.*)$", text, re.M)
    extra = {"extra": extra[2].strip() if extra else "", "fault": bool(extra and extra[1])}
    made = re.search(r"^(?:LONGDRIVE|HELIPOPIN) settings: (.*)$", text, re.M)
    if how and re.search(r"--helipopin\b", how[1]):
        pops = re.search(r"^HELIPOPIN (?:ok|FAIL): ([\d.]+) pops a minute", text, re.M)
        walls = re.search(r"^HELIPOPIN walls: ([\d.]+) a minute", text, re.M)
        ended = re.findall(r"^HELIPOPIN: (PASS|FAIL).*$", text, re.M)
        if not (pops and walls and ended and made):
            return "the flight did not end"
        table = re.search(r"^HELIPOPIN table, .*?: (.*)$", text, re.M)
        return {**extra, "pops": float(pops[1]), "walls": float(walls[1]), "own": ended[-1], "how": how[1] + " | " + made[1], "busy": "", "where": [],
                "told": "a minute, by kind: " + (table[1] if table else "nothing")}
    frames = re.search(r"^LONGDRIVE frames: median ([\d.]+) ms, 99th centile ([\d.]+) ms, worst ([\d.]+) ms, \d+ over 16\.7 ms, (\d+) over 33\.3 ms", text, re.M)
    memory = re.search(r"^LONGDRIVE memory: static (\d+) MB at most .*?, video (\d+) MB at most", text, re.M)
    card = re.search(r"^LONGDRIVE card: ([\d.]+) ms", text, re.M)
    ended = re.findall(r"^LONGDRIVE: (PASS|FAIL).*$", text, re.M)
    if not (frames and memory and card and ended and how and made):
        return "the drive did not end"
    worst = [(float(a), float(b), c) for a, b, c in re.findall(r"^LONGDRIVE where: ([\d.]+) ms at ([\d.]+) s, (.*)$", text, re.M)]
    if len(worst) >= PLACED:
        return "%d frames of 50 ms or more: the log places no more than that, so a later freeze may be missing from it" % PLACED
    if float(frames[3]) > 50.0 and max([w[0] for w in worst] or [0.0]) < float(frames[3]) - 0.1:
        return "its longest frame, %s ms, is not among the frames it places, so lines are missing from the log" % frames[3]
    frozen = [w for w in worst if w[0] >= FREEZE]
    late = [w for w in frozen if w[1] >= START]
    return {**extra, "median": float(frames[1]), "p99": float(frames[2]), "worst": float(frames[3]), "over33": int(frames[4]),
            "freezes": len(late), "longest": max([w[0] for w in worst if w[1] >= START] or [50.0]),      # (frames under 50 ms are not placed in the log)
            "card": float(card[1]), "memory": int(memory[1]), "video": int(memory[2]),
            "late": late, "early": [w for w in frozen if w[1] < START], "lost": sum(w[0] for w in worst if w[1] >= START), "where": ["%.0f ms at %d s, %s" % w for w in late] + ["%.0f ms at %d s (the start, not counted)" % w[:2] for w in frozen if w[1] < START],
            "own": ended[-1], "how": how[1] + " | " + made[1], "busy": busy(text),
            "told": "the longest frame, the start counted, %.1f ms" % float(frames[3])}


def busy(text):
    m = re.search(r"^DRIVECOMPARE before: (.*)$", text, re.M)
    over = [v for v in re.findall(r"(?:processor|disk) ([\d.]+)%", m[1] if m else "") if float(v) > BUSY]
    return m[1] if over or (m and (OTHER in m[1] or not re.search(r"processor [\d.]+%", m[1]))) else ""


def together(runs):
    """Several runs of one build as one: the worst of each number, and every freeze any of them had."""
    out = dict(runs[0])
    for other in runs[1:]:
        for key in set(LIMITS) | set(FLIGHT_LIMITS):
            if key in out:
                out[key] = max(out[key], other[key])
        for key in ("where",):
            if key in out:
                out[key] = out[key] + other[key]
        out["busy"] = out["busy"] or other["busy"]
        out["told"] += "; " + other["told"]
    return out


def new_freezes(earlier, later):
    """The later run's freezes that no earlier run had: one old freeze answers for one new one, within 3 s of it (anywhere
    in the first START seconds), and only when the new one is at most GROWN times as long."""
    known = set()
    for run_ in earlier:
        for part, near in (("late", 3), ("early", START)):
            old, new, taken = run_[part], later[part], {}

            def place(n, tried):      # (an old one already taken is given up when its taker has another: as many pairs as there can be)
                for o in range(len(old)):
                    if o not in tried and abs(new[n][1] - old[o][1]) <= near and new[n][0] <= old[o][0] * GROWN:
                        tried.add(o)
                        if o not in taken or place(taken[o], tried):
                            taken[o] = n
                            return True
                return False
            for n in sorted(range(len(new)), key=lambda e: -new[e][0]):
                place(n, set())
            known |= {(part, n) for n in taken.values()}
    return [w for part in ("early", "late") for n, w in enumerate(later[part]) if (part, n) not in known]


def compare(before, after, blind=False, legs=None):
    worse, unknown, new = [], [], []
    for leg in legs or ALL:
        b = read(os.path.join(after, leg + ".log"))
        earlier = [read(os.path.join(f, leg + ".log")) for f in before.split(",")]
        a = next((x for x in earlier if isinstance(x, str)), None)
        if a or isinstance(b, str):
            unknown.append("%s (before: %s, after: %s)" % (leg, a or "there", b if isinstance(b, str) else "there"))
            continue
        other = next((x for x in earlier + [b] if x["how"] != earlier[0]["how"]), None)
        if other:
            unknown.append("%s (made differently: %s, and %s)" % (leg, earlier[0]["how"], other["how"]))
            continue
        other = next((x for x in earlier + [b] if x["extra"] != earlier[0]["extra"] and not (x["fault"] or earlier[0]["fault"])), None)
        if other:
            unknown.append("%s (other switches: '%s', and '%s')" % (leg, earlier[0]["extra"], other["extra"]))
            continue
        a = together(earlier)
        if leg in LEGS and (a["busy"] or b["busy"]):
            unknown.append("%s (the computer was busy: %s)" % (leg, a["busy"] or b["busy"]))
            continue
        print("%s (the run's own verdict: %s before, %s after)" % (leg, a["own"], b["own"]))
        print("  %-44s %9s %9s %9s" % ("", "before", "after", "allowed"))
        for key, (what, times, more) in (LIMITS if leg in LEGS else FLIGHT_LIMITS).items():
            most = a[key] * times + more
            bad = b[key] > most and not blind
            print("  %-44s %9.1f %9.1f %9.1f%s" % (what, a[key], b[key], most, "   WORSE" if bad else ""))
            if bad:
                worse.append("%s, %s: %.1f, was %.1f" % (leg, what, b[key], a[key]))
        for side, run_ in (("before", a), ("after", b)):
            for w in [run_["told"]] + run_["where"]:
                print("  %s: %s" % (side, w))
        if leg in LEGS and not blind:
            new += ["%s, %.0f ms at %d s, %s" % ((leg,) + w) for w in new_freezes(earlier, b)]
    for w in new:
        print("NEW FREEZE: " + w)
    if unknown:
        print("DRIVECOMPARE: UNKNOWN: " + "; ".join(unknown + worse))
        return 2
    if "," not in before:
        print("(one earlier run only: how far that build wanders from itself is not known)")
    if worse:
        print("DRIVECOMPARE: FAIL: " + "; ".join(worse))
        return 1
    print("DRIVECOMPARE: PASS" + (" WITH NEW FREEZES: %d, named above" % len(new) if new else ""))
    return 3 if new else 0


def heavy(name):
    """Is this program a copy of the game or of Blender? (Not the small helpers that stand by for either: "blender-mcp".)"""
    return bool(re.match(r"(blender|godot(?!.*mcp).*)(\.exe)?$", name.strip(), re.I))


def windows_said(lines):
    """What Windows answered: the load, and the programs' names. Each line says which it is, so a name is never read as a load."""
    load = [line[5:] for line in lines if re.match(r"load [\d.]+$", line)]
    return ("processor %s%%, disk %s%%" % tuple(load) if len(load) == 2 else "load not measured"), [line[5:] for line in lines if line.startswith("name ")]


def around(project):
    """What the computer was doing just before the run, and which build it is."""
    def say(cmd):
        try:
            return subprocess.run(cmd, capture_output=True, text=True, timeout=40).stdout.strip()
        except (OSError, subprocess.TimeoutExpired):
            return ""
    commit = say(["git", "-C", project, "rev-parse", "--short=10", "HEAD"]) or "?"
    changed = len([1 for line in say(["git", "-C", project, "status", "--porcelain", "-uno"]).splitlines() if line])
    if os.name == "nt":
        got = say(["powershell", "-NoProfile", "-Command", "$c=Get-Counter '\\Processor(_Total)\\% Processor Time','\\PhysicalDisk(_Total)\\% Disk Time' -SampleInterval 3; "
                   "if ($c) { $c.CounterSamples | ForEach-Object { 'load ' + [math]::Round($_.CookedValue,1).ToString([cultureinfo]::InvariantCulture) } }; Get-Process godot*,blender* -ErrorAction SilentlyContinue | ForEach-Object { 'name ' + $_.ProcessName }"]).splitlines()
        load, names = windows_said([line.strip() for line in got])
    else:
        idle = []
        if os.path.exists("/proc/stat"):
            for i in range(2):
                v = [int(x) for x in open("/proc/stat").readline().split()[1:9]]
                idle.append((v[3] + v[4], sum(v)))
                time.sleep(0 if i else 2)
            used = 100.0 * (1 - (idle[1][0] - idle[0][0]) / max(1, idle[1][1] - idle[0][1]))
        else:
            used = 100.0 * os.getloadavg()[0] / (os.cpu_count() or 1)
        load = "processor %.1f%%, disk not measured" % used
        names = [os.path.basename(line.strip()) for line in say(["ps", "-eo", "comm"]).splitlines()]
    return "DRIVECOMPARE build: %s%s\nDRIVECOMPARE before: %s%s\n" % (commit, " with %d changed files" % changed if changed else "", load,
                                                                      OTHER if any(heavy(n) for n in names) else "")


def run(argv):
    extra = argv[argv.index("--") + 1:] if "--" in argv else []
    argv = argv[:argv.index("--")] if "--" in argv else argv
    opt = {"--godot": "godot", "--project": ".", "--port": "24617", "--legs": ",".join(ALL)}
    out, headless, fault, i = None, False, False, 0
    while i < len(argv):
        if argv[i] in opt:
            opt[argv[i]] = argv[i + 1]
            i += 1
        elif argv[i] == "--headless":
            headless = True
        elif argv[i] == "--made-fault":
            fault = True
        else:
            out = argv[i]
        i += 1
    if out is None:
        sys.exit(__doc__)
    os.makedirs(out, exist_ok=True)
    bad = 0
    for leg in opt["--legs"].split(","):
        if leg in LEGS:
            line, speed, secs = LEGS[leg]
            shape = ["--headless"] if headless else ["--resolution", "1920x1080"]
            game = ["--host", "--longdrive", "--uncapped", "--map=base:region", "--secs=%d" % secs, "--longdrive-route=" + line, "--longdrive-speed=%d" % speed]
        else:
            secs, shape, game = 150, ["--headless"], STILL + [FLIGHTS[leg]]
        path = os.path.join(out, leg + ".log")
        with open(path, "w", encoding="utf-8") as log:
            log.write("DRIVECOMPARE made: %s %s\n" % (" ".join(shape), " ".join(game)))
            log.write("DRIVECOMPARE extra: %s%s\n" % ("made fault, " if fault else "", " ".join(extra)))
            now = around(opt["--project"])
            log.write(now)
            log.flush()
            if OTHER in now:
                print("DRIVECOMPARE %s: not started: another copy of Godot or Blender is running" % leg, flush=True)
                return 2
            play(opt, shape, game + extra, log, secs * 3 + 240)
        got = read(path)
        print("DRIVECOMPARE %s: %s" % (leg, got if isinstance(got, str) else
              "median %.1f ms, 99th %.1f, longest %.1f, %d freezes" % (got["median"], got["p99"], got["worst"], got["freezes"]) if leg in LEGS else
              "%.1f walls or roads and %.1f things in all popping in a minute" % (got["walls"], got["pops"])), flush=True)
        bad += isinstance(got, str)
    return 2 if bad else 0


def play(opt, shape, game, log, secs):
    """One copy of the game, silent (someone may be asleep beside it), stopped by its own process id if it does not end.
    True when it ended by itself and said all was well."""
    try:
        return subprocess.run([opt["--godot"], "--audio-driver", "Dummy"] + shape + ["--path", opt["--project"], "--"] + game + ["--port=" + opt["--port"]], stdout=log, stderr=subprocess.STDOUT, timeout=secs).returncode == 0
    except subprocess.TimeoutExpired:
        return False


def film(argv):
    opt = {"--godot": "godot", "--project": ".", "--port": "24617"}
    for i in range(0, len(argv) - 1, 2):
        opt[argv[i]] = argv[i + 1]
    bad = 0
    for leg, sky in FLIGHTS.items():
        if OTHER in around(opt["--project"]):
            print("DRIVECOMPARE film: %s not started: another copy of Godot or Blender is running" % leg)
            return 2
        print("DRIVECOMPARE film: %s" % leg, flush=True)
        if not play(opt, ["--resolution", "1920x1080"], STILL + [sky, "--helipopin-watch"], None, 420):
            print("DRIVECOMPARE film: %s did not fly to its end" % leg, flush=True)
            bad = 1
    return bad


def selftest(blind):
    """Made logs: the same twice, then each thing that must be caught or refused."""
    def drive(median=8.0, over=3, freezes=0, early=0, long=60.0, window="w", extra="", before="processor 3.0%, disk 1.0%"):
        worst = "".join("LONGDRIVE where: %.1f ms at %d s, x -900 z -450, the city\n" % v for v in [(180.0, 1)] * early + [(180.0, 12)] * freezes + [(long, 30)] * 3)
        return ("DRIVECOMPARE made: --longdrive\nDRIVECOMPARE extra: %s\nDRIVECOMPARE before: %s\nLONGDRIVE settings: %s\n%sLONGDRIVE frames: median %.1f ms, 99th centile 14.0 ms, worst 49.0 ms, 50 over 16.7 ms, "
                "%d over 33.3 ms (render scale 1.00)\nLONGDRIVE card: 5.00 ms a frame on average\nLONGDRIVE memory: static 900 MB at most (800 MB at the end), "
                "video 2000 MB at most, 5 nodes, 5 objects\nLONGDRIVE: PASS (7 verdicts)\n" % (extra, before, window, worst, median, over))

    def flight(walls=8.0, pops=70.0):
        return ("DRIVECOMPARE made: --host --helipopin\nHELIPOPIN table, pops a minute in view over 0.7 minutes flown: car %.1f\nHELIPOPIN settings: w\nHELIPOPIN walls: %.1f a minute in view (building)\n"
                "HELIPOPIN ok: %.1f pops a minute in view\nHELIPOPIN: PASS\n" % (pops, walls, pops))
    want = {"same": (drive(), flight(), 0), "freezes": (drive(freezes=4), flight(), 1), "a freeze at the start": (drive(early=4), flight(), 3),
            "one long freeze": (drive(long=99.0).replace("99.0 ms at 30", "400.0 ms at 30", 1), flight(), 1), "slower": (drive(median=11.0), flight(), 1), "more long frames": (drive(over=30), flight(), 1), "walls": (drive(), flight(walls=40.0), 1),
            "cars": (drive(), flight(pops=150.0), 1), "cut short": (drive().split("LONGDRIVE: PASS")[0], flight(), 2), "flight cut short": (drive(), "", 2),
            "a building missing": ("ERROR: Resource file not found: res://mods/base/models/made.png\n" + drive(), flight(), 2), "another window": (drive(window="v"), flight(), 2), "other switches": (drive(extra="--secs=10"), flight(), 2), "a made fault's switches": (drive(extra="made fault, --x", freezes=4), flight(), 1),
            "one new freeze": (drive(freezes=1).replace("180.0 ms at 12", "125.0 ms at 12"), flight(), 3), "many frames just short of one": (drive().replace("60.0 ms at 30", "99.0 ms at 30") .replace("LONGDRIVE frames", "LONGDRIVE where: 99.0 ms at 31 s, x 0 z 0, the city\n" * 6 + "LONGDRIVE frames"), flight(), 1), "walls from none": (drive(), flight(walls=14.0), 1),
            "busy": (drive(before="processor 60.0%, disk 1.0%"), flight(), 2),
            "load not measured": (drive(before="load not measured"), flight(), 2), "a longest frame rounded up to 50": (drive().replace("LONGDRIVE where: 60.0", "LONGDRIVE was: 60.0").replace("worst 49.0 ms", "worst 50.0 ms"), flight(), 0),
            "another game": (drive(before="processor 3.0%, disk 1.0%, another copy of Godot or Blender running"), flight(), 2)}
    wrong = []
    with tempfile.TemporaryDirectory() as top:
        def folder(name, a, b):
            os.makedirs(os.path.join(top, name))
            for leg in ALL:
                with open(os.path.join(top, name, leg + ".log"), "w", encoding="utf-8") as f:
                    f.write(a if leg in LEGS else b)
            return os.path.join(top, name)
        base = folder("base", drive(), flight())
        for name, (a, b, code) in want.items():
            with contextlib.redirect_stdout(io.StringIO()) as said:      # (a made FAIL line must not be read as this check's own)
                got = compare(base, folder(name, a, b), blind)
            if got != code:
                wrong.append("%s gave %d, not %d" % (name, got, code))
            if ("NEW FREEZE" in said.getvalue()) != ("freeze" in name or name == "a made fault's switches"):
                wrong.append("%s: its new freezes were not told, or some were made up" % name)
        old = folder("old", drive(freezes=1).replace("180.0 ms at 12", "111.0 ms at 12"), flight())
        with contextlib.redirect_stdout(io.StringIO()):
            grown = [compare(old, folder("grown%d" % i, drive(freezes=n).replace("180.0 ms at 12", "%.1f ms at 12" % ms), flight()), blind) for i, (n, ms) in enumerate([(1, 160.0), (1, 190.0), (2, 111.0)])]
        if grown != [0, 3, 3]:
            wrong.append("an old freeze, the same, grown and doubled, gave %s, not [0, 3, 3]" % grown)
        row = "".join("LONGDRIVE where: 120.0 ms at %d s, x -900 z -450, the city\n" % at for at in (10, 12, 14))
        three = folder("three", drive().replace("LONGDRIVE frames", row + "LONGDRIVE frames"), flight())
        full = folder("full", drive().replace("LONGDRIVE frames", "LONGDRIVE where: 60.0 ms at 20.0 s, x 0 z 0, the city\n" * PLACED + "LONGDRIVE frames"), flight())
        dawn = folder("dawn", drive(freezes=3).replace("180.0 ms at 12 s", "180.0 ms at 4.9 s"), flight())
        with contextlib.redirect_stdout(io.StringIO()):
            odd = compare(three, three, blind), compare(full, full, blind), compare(dawn, dawn, blind), read(os.path.join(dawn, "city.log"))["freezes"]
        if odd != (0, 2, 0, 0):
            wrong.append("three freezes in a row beside themselves, a log that is full, and freezes at 4.9 s gave %s, not (0, 2, 0, 0)" % (odd,))
        gone = folder("gone", drive().replace("worst 49.0 ms", "worst 240.0 ms"), flight())
        with contextlib.redirect_stdout(io.StringIO()):
            got = compare(gone, gone, blind)
        if got != 2:
            wrong.append("a log without its longest frame gave %d, not 2" % got)
        rough = folder("rough", drive(freezes=2), flight())
        with contextlib.redirect_stdout(io.StringIO()):
            two = compare(base + "," + rough, rough, blind), compare(base + "," + rough, folder("worst", drive(freezes=6), flight()), blind)
        if two != (0, 1):
            wrong.append("two earlier runs gave %s, not (0, 1)" % (two,))
        with contextlib.redirect_stdout(io.StringIO()):
            got = compare(base, os.path.join(top, "nowhere"), blind)
        if got != 2:
            wrong.append("a missing folder was judged")
    names = {"blender": True, "Blender": True, "Godot_v4.7.2-stable_win64": True, "Godot_v4.7.2-stable_win64_console": True, "godot": True, "blender-mcp": False, "godot-mcp": False, "bash": False}
    off = [n for n, want_ in names.items() if heavy(n) != want_]
    if off:
        wrong.append("taken for the wrong kind of program: " + ", ".join(off))
    told = windows_said(["load 3.5", "load 1", "name godot"]), windows_said(["name godot"])
    if told != (("processor 3.5%, disk 1%", ["godot"]), ("load not measured", ["godot"])):
        wrong.append("Windows' answer was read as %s" % (told,))
    print("DRIVECOMPARE_SELFTEST: " + ("FAIL: " + "; ".join(wrong) if wrong else "PASS (%d cases)" % (len(want) + 12)))
    return 1 if wrong else 0


if __name__ == "__main__":
    args = sys.argv[1:]
    if "--selftest" in args:
        sys.exit(selftest("--break=blind" in args))
    if args[:1] == ["run"]:
        sys.exit(run(args[1:]))
    if args[:1] == ["film"]:
        sys.exit(film(args[1:]))
    if args[:1] == ["compare"] and "--legs" in args:
        sys.exit(compare(args[1], args[2], legs=args[args.index("--legs") + 1].split(",")))
    if args[:1] == ["compare"] and len(args) == 3:
        sys.exit(compare(args[1], args[2]))
    sys.exit(__doc__)
