#!/usr/bin/env python3
"""Reads a flight log written by tools/heli_frames.gd (.test/heliframes/<name>.csv) and says
where the frame time went: per leg the mean and worst frame, the mean of each part of a frame,
things in view and draw calls; then every frame over 25 ms with what the city did in it, and how
many of those frames had each cause.

    python3 tools/heli_frames_read.py [--x=-7750,-7650] .test/heliframes/run1.csv [.test/heliframes/run2.csv]
--x reads only the frames flown between two places east to west (a log that has x in it). Several logs of one flight
are followed by their legs side by side, each the mean of its frames.
"""
import csv
import math
import sys

PARTS = ["physics_scripts", "physics_engine", "scripts", "tidying", "drawing", "draw_cpu", "draw_gpu", "city_ms", "weather_ms", "bake_ms"]
CITY = ["loads", "unloads", "freed", "wakes", "sleeps", "pieces", "read", "kept", "jobs", "restored", "stale", "middle_puts"]


def read(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def summary(rows, label):
    legs = {}
    for r in rows:
        legs.setdefault((r["place"], r["leg"]), []).append(r)
    print(f"== {label}: {len(rows)} frames")
    print(f"{'place':7} {'leg':13} {'n':>4} {'mean':>5} {'worst':>6} {'>25':>4} {'>33':>4} " + " ".join(f"{p[:9]:>9}" for p in PARTS) + f" {'objects':>7} {'calls':>6}")
    for (place, leg), rs in legs.items():
        t = [float(r["total"]) for r in rs]
        parts = [sum(float(r[p]) for r in rs) / len(rs) if p in rs[0] else 0.0 for p in PARTS]
        print(f"{place:7} {leg:13} {len(rs):4d} {sum(t)/len(t):5.1f} {max(t):6.1f} {sum(x > 25 for x in t):4d} {sum(x > 33 for x in t):4d} "
              + " ".join(f"{p:9.2f}" for p in parts)
              + f" {sum(int(r['objects']) for r in rs)/len(rs):7.0f} {sum(int(r['calls']) for r in rs)/len(rs):6.0f}")
    t = [float(r["total"]) for r in rows]
    print(f"all: mean {sum(t)/len(t):.1f} ms, worst {max(t):.1f} ms, {sum(x > 25 for x in t)} over 25 ms, {sum(x > 33 for x in t)} over 33 ms")
    causes = {}
    for r in rows:
        if float(r["total"]) <= 25:
            continue
        did = [k for k in CITY if int(r[k]) != 0]
        if int(r["shaders"]) > 0:
            did.append("shaders")
        if int(r["nodes"]) > 50 or int(r["nodes"]) < -50:
            did.append("nodes")
        big = max(PARTS[:5], key=lambda p: float(r[p]))
        key = f"{big} / " + (",".join(did) if did else "city idle")
        causes[key] = causes.get(key, 0) + 1
        print(f"  {float(r['total']):5.1f} ms {r['place']} {r['leg']}: " + ", ".join(f"{p} {float(r[p]):.1f}" for p in PARTS if p in r)
              + f"; shaders {r['shaders']}, objects {r['objects']}, calls {r['calls']}, waiting {r['to_build']}, nodes {r['nodes']}; "
              + (", ".join(f"{k} {r[k]}" for k in CITY if int(r[k]) != 0) or "city idle") + f"; {r['events']}")
    print("frames over 25 ms by largest part / what the city did:")
    for k, n in sorted(causes.items(), key=lambda kv: -kv[1]):
        print(f"  {n:3d}  {k}")


# The flights over Oxgate that are compared (tools/heli_frames.gd, its PLACES and legs): each leg's start and end (x, z), and its speed in m/s.
FLIGHTS = {"oxgate": {"20 at 30": ((-6550.0, 7950.0), (-8050.0, 7950.0), 20.0), "40 at 100": ((-8050.0, 7950.0), (-6550.0, 7950.0), 40.0)},
           "flats": {"20 at 30": ((-7950.0, 8750.0), (-7950.0, 9950.0), 20.0), "40 at 100": ((-7950.0, 9950.0), (-7950.0, 8750.0), 40.0)}}
OFF = 25.0               # metres a frame may be off its leg's line, or its first and last frame off the ends


def flown(name, rows, whole):
    """What is wrong with a log as one flight of a comparison: a leg that is not there, or that did not go where it should."""
    places = {r["place"] for r in rows}
    if len(places) != 1:
        return [f"{name} has {len(places)} places in it"]
    place = places.pop()
    if place not in FLIGHTS:
        return [f"{name} is a flight over '{place}', which this does not know"]
    wrong = []
    for leg, (start, end, speed) in FLIGHTS[place].items():
        rs = [r for r in rows if r["leg"] == leg]
        if len(rs) < 2:
            wrong.append(f"{name} has no '{leg}'")
            continue
        long = math.dist(start, end)
        way = ((end[0] - start[0]) / long, (end[1] - start[1]) / long)
        past = [(float(r["x"]) - start[0], float(r["z"]) - start[1]) for r in rs]
        along = [p[0] * way[0] + p[1] * way[1] for p in past]
        aside = max(abs(p[0] * way[1] - p[1] * way[0]) for p in past)
        if aside > OFF:
            wrong.append(f"{name}'s '{leg}' was {aside:.0f} m off its line")
        if whole and (abs(along[0]) > OFF or abs(along[-1] - long) > OFF):
            wrong.append(f"{name}'s '{leg}' went from {along[0]:.0f} to {along[-1]:.0f} m of {long:.0f}")
        elif along[-1] - along[0] < 10.0:
            wrong.append(f"{name}'s '{leg}' went {along[-1] - along[0]:.0f} m")
        # Slower than its speed is a machine that fell behind (a long frame moves the game on by less than it took); faster is no flight.
        took = float(rs[-1]["t"]) - float(rs[0]["t"])
        went = (along[-1] - along[0]) / max(took, 0.001)
        if not 0.85 * speed <= went <= 1.05 * speed:
            wrong.append(f"{name}'s '{leg}' went {went:.1f} m a second, not {speed:.0f}")
        # A frame moves it by its speed times the time it took, never more than an eighth of a second's worth (eight steps).
        jump = max(abs(b - a) for a, b in zip(along, along[1:]))
        if jump > speed * 0.25:
            wrong.append(f"{name}'s '{leg}' jumped {jump:.0f} m in one frame")
        if len(rs) < took * 10:
            wrong.append(f"{name}'s '{leg}' has {len(rs)} frames for {took:.0f} seconds")
        still = max((n for n in runs(rs)), default=0)
        if still > 60:
            wrong.append(f"{name}'s '{leg}' stood still for {still} frames")
    return wrong


def runs(rs):
    """How many frames in a row the helicopter was at the same place, each time it was."""
    n = 0
    for a, b in zip(rs, rs[1:]):
        n = n + 1 if (a["x"], a["z"]) == (b["x"], b["z"]) else 0
        yield n


def beside(logs, whole=True):
    """The same flight flown several times: one line a leg and log. A log without every leg the others have, with a leg
    that did not fly its whole way (part of it with --x), or with no times from the graphics card, is no comparison: it says so and ends as a failure."""
    shown = ["total", "scripts", "draw_cpu", "draw_gpu", "calls"] + (["triangles"] if all("triangles" in rows[0] for _, rows in logs if rows) else [])
    legs = [leg for leg in dict.fromkeys(r["leg"] for _, rows in logs for r in rows) if not leg.startswith("climb")]
    short = [f"{name} has no '{leg}'" for name, rows in logs for leg in legs if sum(r["leg"] == leg and float(r["draw_gpu"]) > 0 for r in rows) < 30]
    short += [w for name, rows in logs for w in flown(name, rows, whole) if w not in short]
    if len({r["place"] for _, rows in logs for r in rows}) > 1:
        short.append("they are flights over different places")
    if short or not legs:
        raise SystemExit("not to be compared: " + ("; ".join(short) or "no frames at all"))
    print(f"{'leg':12} {'log':18} {'frames':>6} {'fps':>6} " + " ".join(f"{k:>10}" for k in shown) + f" {'p99 ms':>7} {'worst':>6} {'most calls':>10}")
    for leg in legs:
        for name, rows in logs:
            rs = [r for r in rows if r["leg"] == leg]
            m = [sum(float(r[k]) for r in rs) / len(rs) for k in shown]
            t = sorted(float(r["total"]) for r in rs)
            print(f"{leg:12} {name:18} {len(rs):6d} {1000 / m[0]:6.1f} " + " ".join(f"{v:10.2f}" if v < 1000 else f"{v:10.0f}" for v in m)
                  + f" {t[int(len(t) * 0.99)]:7.1f} {t[-1]:6.1f} {max(int(r['calls']) for r in rs):10d}")


span = [a for a in sys.argv[1:] if a.startswith("--x=")]
logs = []
for path in [a for a in sys.argv[1:] if not a.startswith("--")]:
    rows = read(path)
    if span:
        lo, hi = sorted(float(v) for v in span[0][4:].split(","))
        rows = [r for r in rows if lo <= float(r["x"]) <= hi]
    logs.append((path.split("/")[-1].removesuffix(".csv"), rows))
if len(logs) == 1:
    summary(logs[0][1], logs[0][0])
else:
    beside(logs, not span)
