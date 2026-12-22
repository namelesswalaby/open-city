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


def beside(logs):
    """The same flight flown several times: one line a leg and log. A log without every leg the others have, or with no
    times from the graphics card, is no comparison: it says so and ends as a failure."""
    shown = ["total", "scripts", "draw_cpu", "draw_gpu", "calls"] + (["triangles"] if all("triangles" in rows[0] for _, rows in logs if rows) else [])
    legs = [leg for leg in dict.fromkeys(r["leg"] for _, rows in logs for r in rows) if not leg.startswith("climb")]
    short = [f"{name} has no '{leg}'" for name, rows in logs for leg in legs if sum(r["leg"] == leg and float(r["draw_gpu"]) > 0 for r in rows) < 30]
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
    beside(logs)
