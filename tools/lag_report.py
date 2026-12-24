#!/usr/bin/env python3
"""Read the lag recorder's files and say where and when the lag clusters, and what rose with it.

    python3 tools/lag_report.py <lag_YYYY-MM-DD.csv> [more files...] [--cell=100] [--top=8]
    python3 tools/lag_report.py --self-test      (ends LAG_REPORT: PASS or FAIL)

The files are written by core/lag_recorder.gd (item 245) under the game's user://logs/: one row for
each frame over the hitch bound and each second under the frame-rate bound, with the game's numbers
then and their usual (calm-play) values in the "usual" column. This prints:
  - how many hitches and slow seconds, the worst of each;
  - the places they cluster (squares of --cell metres, by the player's x and z), with the minutes
    they fell in and what the player was in;
  - the minutes they cluster in;
  - what rose with them: each number's median over the rows against its usual value, the most
    risen first; and how often the city was building squares when it happened;
  - what a physics step was made of, for the rows that say (the recorder's step columns): the script
    and the engine part of a step (medians), the worst single steps, and the most steps in one frame.
OC_LAG_REPORT_BREAK=1 makes the clusters ignore place (the self-test must FAIL).
"""
import csv
import os
import statistics
import sys
import tempfile
from collections import Counter, defaultdict

NUMBERS = ["process_ms", "physics_ms", "draw_calls", "objects", "nodes", "bodies_awake", "people_near",
           "cars_near", "squares_waiting", "lights", "memory_mb"]


def num(v, default=0.0):
    try:
        return float(v)
    except (TypeError, ValueError):
        return default


# The recorder's last columns, what a physics step was made of (core/lag_recorder.gd, STEP_COLUMNS).
STEPS = ["steps", "steps_most", "step_scripts_ms", "step_engine_ms", "step_worst_ms", "step_worst_scripts_ms"]


# The recorder's newest columns in the order they came (core/lag_recorder.gd, COLUMNS): a day's file begun by
# an older game keeps its header, and a newer game's rows in it are longer than it.
LATER = ["usual", "since_s", "session", "district", "kept_city"] + STEPS + ["step_top", "frame_parts"]


def read(paths):
    rows = []
    for p in paths:
        with open(p, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for r in reader:
                extra = r.pop(None, None)
                last = (reader.fieldnames or [""])[-1]
                if extra and last in LATER:
                    r.update(zip(LATER[LATER.index(last) + 1:], extra))
                if r.get("kind") in ("hitch", "slow"):
                    rows.append(r)
    return rows


def steps_lines(rows):
    """What the physics steps were made of, over the rows that say."""
    said = [r for r in rows if (r.get("steps") or "") != "" and num(r.get("steps")) > 0]
    if not said:
        return ["physics steps: no row says (written before the step was split)"]
    lines = ["physics steps (%d of %d rows say):" % (len(said), len(rows))]
    lines.append("  a step: scripts %.1f ms + engine %.1f ms (medians of the rows' means)" % (
        statistics.median(num(r.get("step_scripts_ms")) for r in said), statistics.median(num(r.get("step_engine_ms")) for r in said)))
    most = max(said, key=lambda r: num(r.get("steps_most")))
    lines.append("  the most steps in one frame: %d (at %s); %d rows with 2 or more in a frame (the game catching up)" % (
        num(most.get("steps_most")), most.get("time"), sum(1 for r in said if num(r.get("steps_most")) >= 2)))
    for r in sorted(said, key=lambda r: -num(r.get("step_worst_ms")))[:5]:
        w, ws = num(r.get("step_worst_ms")), num(r.get("step_worst_scripts_ms"))
        lines.append("  worst single step %.1f ms = scripts %.1f + engine %.1f, at %s (%s, %s), %d steps in the %s" % (
            w, ws, w - ws, r.get("time"), r.get("x"), r.get("z"), num(r.get("steps")), "frame" if r["kind"] == "hitch" else "second"))
    return lines + parts_lines(rows)


def parts_lines(rows):
    """Where the longest frames went, over the rows that say (from 2026-12-23 on)."""
    said = sorted((r for r in rows if r.get("frame_parts")), key=lambda r: -num(r.get("frame_ms")))[:5]
    return ["  a %s ms frame at %s (%s, %s): %s" % (r.get("frame_ms"), r.get("time"), r.get("x"), r.get("z"), r["frame_parts"]) for r in said]


def usual_of(r):
    out = {}
    for pair in (r.get("usual") or "").split(";"):
        if "=" in pair:
            k, v = pair.split("=", 1)
            out[k] = num(v)
    return out


def badness(r):
    if r["kind"] == "hitch":
        return num(r.get("frame_ms"))
    return 2000.0 / max(1.0, num(r.get("fps"), 30.0))


def report(rows, cell=100.0, top=8):
    lines = []
    hitches = [r for r in rows if r["kind"] == "hitch"]
    slows = [r for r in rows if r["kind"] == "slow"]
    lines.append("%d rows: %d hitches, %d slow seconds" % (len(rows), len(hitches), len(slows)))
    if not rows:
        return lines, []
    if hitches:
        w = max(hitches, key=lambda r: num(r.get("frame_ms")))
        lines.append("worst hitch: %s ms at %s (%s, %s)" % (w.get("frame_ms"), w.get("time"), w.get("x"), w.get("z")))
    if slows:
        w = min(slows, key=lambda r: num(r.get("fps"), 99))
        lines.append("worst second: %s fps at %s (%s, %s)" % (w.get("fps"), w.get("time"), w.get("x"), w.get("z")))
    places = defaultdict(list)
    for r in rows:
        if r.get("x", "") == "":
            key = "not in the world"
        elif os.environ.get("OC_LAG_REPORT_BREAK") == "1":
            key = "anywhere"
        else:
            key = "(%d, %d)" % (int(num(r["x"]) // cell * cell), int(num(r["z"]) // cell * cell))
        places[(r.get("map", ""), key)].append(r)
    ranked = sorted(places.items(), key=lambda kv: -sum(badness(r) for r in kv[1]))
    lines.append("")
    lines.append("where (squares of %d m, the worst first):" % cell)
    clusters = []
    for (m, key), rs in ranked[:top]:
        minutes = sorted({r.get("time", "")[:16] for r in rs})
        ins = Counter(r.get("in", "") for r in rs).most_common(2)
        span = minutes[0] if len(minutes) == 1 else "%s to %s, %d minutes" % (minutes[0], minutes[-1], len(minutes))
        lines.append("  %s %s: %d rows (%d hitches), %s; in: %s" % (m, key, len(rs), sum(1 for r in rs if r["kind"] == "hitch"), span, ", ".join("%s %d" % (i or "?", n) for i, n in ins)))
        clusters.append((m, key, len(rs)))
    by_minute = Counter(r.get("time", "")[:16] for r in rows)
    lines.append("")
    lines.append("when (the busiest minutes):")
    for minute, n in by_minute.most_common(min(top, 5)):
        lines.append("  %s: %d rows" % (minute, n))
    lines.append("")
    lines.append("what rose with it (the median over the rows against its usual value):")
    rose = []
    for key in NUMBERS:
        pairs = [(num(r.get(key)), usual_of(r).get(key)) for r in rows if usual_of(r).get(key) is not None]
        if not pairs:
            continue
        now = statistics.median(p[0] for p in pairs)
        was = statistics.median(p[1] for p in pairs)
        ratio = now / was if was > 0 else (float("inf") if now > 0 else 1.0)
        rose.append((ratio, key, now, was))
    rose.sort(key=lambda t: -t[0])
    for ratio, key, now, was in rose:
        mark = "  <- rose" if ratio >= 1.5 and now - was >= 1.0 else ""
        lines.append("  %-16s %10.1f usually %10.1f  (x%.2f)%s" % (key, now, was, ratio if ratio != float("inf") else 0, mark))
    building = sum(1 for r in rows if num(r.get("block_work")) > 0 or num(r.get("squares_read")) > 0)
    lines.append("  the city was building squares in %d of %d rows" % (building, len(rows)))
    lines.append("")
    lines.extend(steps_lines(rows))
    return lines, clusters


def self_test():
    head = "time,kind,frame_ms,fps,version,role,map,x,y,z,in,speed_kmh,process_ms,physics_ms,draw_calls,objects,nodes,bodies_awake,people_near,cars_near,squares_waiting,block_work,squares_read,lights,memory_mb,net_in_bps,net_out_bps,doing,usual"
    usual = "process_ms=4;physics_ms=3;draw_calls=900;nodes=40000;people_near=10;cars_near=4;squares_waiting=0"
    body = [head]
    for i in range(6):     # the bridge: six hitches with the draw calls doubled
        body.append("2026-12-08 01:0%d:10,hitch,%d,8,0.452,host,base:city,1210,30,-410,car_small,80,5,3,2100,70000,40500,3,10,5,0,0,0,200,500,0,0,,%s" % (i, 120 + i, usual))
    body.append("2026-12-08 01:30:00,slow,40,25,0.452,host,base:city,-20,5,30,on foot,4,6,3,950,70000,40000,2,11,4,0,0,0,200,500,0,0,\"a respawn, here\",%s" % usual)
    # two rows of a newer game in the same file, under the header of before: their six step columns are still read
    body.append("2026-12-08 02:00:00,hitch,128,7.8,0.580,host,base:region,218,30,-2341,on foot,0,5,60,950,70000,40000,75,58,10,0,0,0,200,500,0,0,,%s,400,s1,,,8,8,9,2,97.5,90" % usual)
    body.append("2026-12-08 02:00:05,slow,45,22,0.580,host,base:region,218,30,-2341,on foot,0,5,12,950,70000,40000,75,58,10,0,0,0,200,500,0,0,,%s,405,s1,,,60,3,11,3,21,6" % usual)
    tmp = tempfile.mkdtemp()
    path = os.path.join(tmp, "lag_2026-12-08.csv")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(body) + "\n")
    lines, clusters = report(read([path]))
    text = "\n".join(lines)
    print(text)
    ok = True
    def check(cond, what):
        nonlocal ok
        print("CHECK %s: lag_report, %s" % ("ok" if cond else "FAIL", what))
        ok = ok and cond
    check("9 rows: 7 hitches, 2 slow seconds" in text, "counts the rows")
    check("physics steps (2 of 9 rows say):" in text and "a step: scripts 10.0 ms + engine 2.5 ms" in text, "the step's two parts, over the rows that say")
    check("the most steps in one frame: 8 (at 2026-12-08 02:00:00); 2 rows with 2 or more" in text, "the most steps in one frame")
    check("worst single step 97.5 ms = scripts 90.0 + engine 7.5, at 2026-12-08 02:00:00 (218, -2341), 8 steps in the frame" in text, "the worst single step and what it was made of")
    check(bool(clusters) and clusters[0][1] == "(1200, -500)" and clusters[0][2] == 6, "the bridge's square clusters first: %s" % (clusters[:2],))
    check(any(l.strip().startswith("draw_calls") and "<- rose" in l for l in lines), "the draw calls rose with it")
    check(not any(l.strip().startswith("people_near") and "<- rose" in l for l in lines), "the people near did not")
    print("LAG_REPORT: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


def main(argv):
    if "--self-test" in argv:
        return self_test()
    cell, top, paths = 100.0, 8, []
    for a in argv:
        if a.startswith("--cell="):
            cell = float(a.split("=", 1)[1])
        elif a.startswith("--top="):
            top = int(a.split("=", 1)[1])
        else:
            paths.append(a)
    if not paths:
        print(__doc__)
        return 2
    lines, _ = report(read(paths), cell, top)
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
