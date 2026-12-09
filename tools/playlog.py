#!/usr/bin/env python3
"""Read a play log (core/play_info.gd) and say where the game ran badly, and what was going on.

    python3 tools/playlog.py <playlog_DATE.txt>            the worst stretches, the worst places, the marks
    python3 tools/playlog.py <file> --mark 2               the half minute round the second F8 press
    python3 tools/playlog.py <file> --below 45 --top 5     a stretch is frames a second under 45; show 5
    python3 tools/playlog.py --places <places_DATE.txt>    the places a tester saved (the debug menu's helpers), each with
                                                           the line that starts the game there
    python3 tools/playlog.py --self-test                   made logs: a planted stretch must be found (PLAYLOG: PASS or FAIL)

The log is in the game's own folder (Godot's user:// for Open City; on a player's machine,
the folder the game's own options name, beside options.cfg), one file a day. A line:
    12:01:05<TAB>fps=60<TAB>worst=21.3<TAB>x=312.4 ... mark=2
A stretch is the run of lines with frames a second under --below (default: 30) or a frame
over --spike ms (default 100), joined across a gap of one good line. For each: when, how long,
the lowest frames a second and the longest frame, where (the district and block met most, and
the middle of the x, z), how fast and in what, the weather, the hour, the people and cars near.
"""
import argparse
import os
import statistics
import sys
import tempfile
from collections import Counter

NUMS = ("fps", "worst", "x", "z", "h", "speed", "hour", "people", "cars", "mark")


def read(path):
    """The lines of a log as dicts; each session's "# session" line starts a new run."""
    rows, session = [], 0
    with open(path, encoding="utf-8", errors="replace") as f:
        for raw in f:
            raw = raw.rstrip("\n")
            if not raw:
                continue
            if raw.startswith("#"):
                session += 1
                continue
            parts = raw.split("\t")
            row = {"t": parts[0], "session": session}
            for p in parts[1:]:
                if "=" in p:
                    k, v = p.split("=", 1)
                    if k in NUMS:
                        try:
                            row[k] = float(v)
                        except ValueError:
                            row[k] = 0.0
                    else:
                        row[k] = v
            h, m, s = (parts[0].split(":") + ["0", "0"])[:3]
            try:
                row["secs"] = int(h) * 3600 + int(m) * 60 + int(s)
            except ValueError:
                row["secs"] = 0
            rows.append(row)
    return rows


def where(r):
    d, p = r.get("district", ""), r.get("place", "")
    return " · ".join(w for w in (d, p) if w) or "open country"


def stretches(rows, below, spike):
    bad = [r.get("fps", 0) < below or r.get("worst", 0) > spike for r in rows]
    if os.environ.get("OC_PLAYLOG_BREAK") == "1":   # P100: the detector sees no slow second (the self-test must go red)
        bad = [False] * len(rows)
    out, i = [], 0
    while i < len(rows):
        if not bad[i]:
            i += 1
            continue
        j = i
        while j + 1 < len(rows) and rows[j + 1]["session"] == rows[i]["session"] and (
                bad[j + 1] or (j + 2 < len(rows) and bad[j + 2] and rows[j + 2]["session"] == rows[i]["session"])):
            j += 1
        out.append(rows[i:j + 1])
        i = j + 1
    return out


def describe(run):
    places = Counter(where(r) for r in run).most_common(1)[0][0]
    ins = Counter(r.get("in", "") for r in run).most_common(1)[0][0]
    weather = Counter(r.get("weather", "") for r in run).most_common(1)[0][0]
    xs, zs = [r.get("x", 0) for r in run], [r.get("z", 0) for r in run]
    marks = [int(r["mark"]) for r in run if r.get("mark")]
    return (f"{run[0]['t']} to {run[-1]['t']} ({len(run)} s): lowest {min(r.get('fps', 0) for r in run):.0f} fps, "
            f"longest frame {max(r.get('worst', 0) for r in run):.0f} ms | {places} at x {statistics.median(xs):.0f} "
            f"z {statistics.median(zs):.0f} | {'on foot' if ins == 'foot' else ins}, "
            f"{statistics.mean(r.get('speed', 0) for r in run):.0f} m/s | {weather}, hour {run[0].get('hour', 0):.1f} | "
            f"people {statistics.mean(r.get('people', 0) for r in run):.0f}, cars {statistics.mean(r.get('cars', 0) for r in run):.0f}"
            + (f" | marks {marks}" if marks else ""))


def score(run):
    return sum(max(0.0, 60.0 - r.get("fps", 0)) for r in run) + sum(r.get("worst", 0) / 100.0 for r in run)


def report(rows, below, spike, top, mark):
    if not rows:
        print("PLAYLOG: the file has no lines")
        return
    fps = [r.get("fps", 0) for r in rows]
    print(f"PLAYLOG {len(rows)} lines ({len(set(r['session'] for r in rows))} sessions), {rows[0]['t']} to {rows[-1]['t']}: "
          f"frames a second median {statistics.median(fps):.0f}, lowest {min(fps):.0f}; longest frame {max(r.get('worst', 0) for r in rows):.0f} ms")
    if mark is not None:
        hit = [i for i, r in enumerate(rows) if int(r.get("mark", 0)) == mark]
        if not hit:
            print(f"PLAYLOG: no mark {mark} in the file")
            return
        i = hit[-1]
        print(f"Round mark {mark}:")
        for r in rows[max(0, i - 15):i + 16]:
            flag = "  <-- F8" if r is rows[i] else ""
            print(f"  {r['t']}  {r.get('fps', 0):4.0f} fps  worst {r.get('worst', 0):6.1f} ms  {where(r)}  "
                  f"{r.get('in', '')} {r.get('speed', 0):.0f} m/s  people {r.get('people', 0):.0f} cars {r.get('cars', 0):.0f}{flag}")
        return
    runs = sorted(stretches(rows, below, spike), key=score, reverse=True)
    print(f"Worst stretches (under {below:.0f} fps or a frame over {spike:.0f} ms): {len(runs)}")
    for run in runs[:top]:
        print("  " + describe(run))
    per = {}
    for r in rows:
        per.setdefault(where(r), []).append(r.get("fps", 0))
    worst_places = sorted(((statistics.mean(v), k, len(v)) for k, v in per.items() if len(v) >= 5))[:top]
    print("Slowest places (5 s there at least):")
    for m, k, n in worst_places:
        print(f"  {m:5.0f} fps on average, {n} s: {k}")
    marks = [r for r in rows if r.get("mark")]
    if marks:
        print("Marks (F8):")
        for r in marks:
            print(f"  {int(r['mark'])} at {r['t']}: {r.get('fps', 0):.0f} fps, worst {r.get('worst', 0):.0f} ms, {where(r)}")


def made_log(path, slow_place, slow_from, slow_len, mark_at):
    with open(path, "w", encoding="utf-8") as f:
        f.write("# session 2026-12-07 12:00:00, Open City 0.0, host, map base:region\n")
        for s in range(120):
            slow = slow_from <= s < slow_from + slow_len
            t = 12 * 3600 + s
            fields = [f"{t // 3600:02d}:{t % 3600 // 60:02d}:{t % 60:02d}", f"fps={22 if slow else 60}",
                      f"worst={180.0 if slow else 18.0}", f"x={7700 if slow else 100}.0", f"z={5500 if slow else 200}.0",
                      "h=50.0", f"district={'quarry_town' if slow else ''}", f"place={slow_place if slow else 'Shop Row'}",
                      "speed=12.0", "in=sedan", "weather=rain", "hour=17.50", "people=30", "cars=9"]
            if s == mark_at:
                fields.append("mark=1")
            f.write("\t".join(fields) + "\n")


def places(path):
    """The places in a places file (core/play_info.gd save_place): [(n, row)], each row the play log's line with
    heading= and note= at its end."""
    rows = [r for r in read(path) if "x" in r and "z" in r]
    if os.environ.get("OC_PLAYLOG_BREAK") in ("1", "places"):   # item 294: the last place lost (its verdict must go red)
        rows = rows[:-1]
    return list(enumerate(rows, 1))


def show_places(path):
    found = places(path)
    if not found:
        print("PLAYLOG: no places in the file")
    for n, r in found:
        where = " / ".join(w for w in (r.get("district", ""), r.get("place", "")) if w)
        print(f"{n:3d}  {r['t']}  x {r['x']:.0f} z {r['z']:.0f}  {where or '-'}  {r.get('in', '')}, {r.get('weather', '')}, hour {r.get('hour', 0):.2f}")
        print(f"     note: {r.get('note', '') or '-'}")
        print(f"     start there: godot --path . -- --host --at={r['x']:.1f},{r['z']:.1f} --time={r.get('hour', 13):.2f}")
    return found


def self_test():
    import io
    import contextlib
    fails = 0
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "playlog_test.txt")
        made_log(path, "Old Hole", 70, 12, 75)
        rows = read(path)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            report(rows, 30, 100, 3, None)
        text = buf.getvalue()
        runs = stretches(rows, 30, 100)
        ok = len(runs) == 1 and len(runs[0]) == 12 and "Old Hole" in text and "x 7700 z 5500" in text and "marks [1]" in text
        print(f"PLAYLOG {'ok' if ok else 'FAIL'}: a planted stretch of 12 s at the quarry is found, named and placed ({len(runs)} stretches)")
        fails += not ok
        made_log(path, "Old Hole", 70, 0, -1)
        clean = stretches(read(path), 30, 100)
        print(f"PLAYLOG {'ok' if not clean else 'FAIL'}: a log with no slow second has no stretch ({len(clean)})")
        fails += bool(clean)
        buf = io.StringIO()
        made_log(path, "Old Hole", 70, 12, 75)
        with contextlib.redirect_stdout(buf):
            report(read(path), 30, 100, 3, 1)
        ok = "<-- F8" in buf.getvalue() and "22 fps" in buf.getvalue()
        print(f"PLAYLOG {'ok' if ok else 'FAIL'}: --mark 1 shows the seconds round the F8 press")
        fails += not ok
        ppath = os.path.join(d, "places_test.txt")
        with open(ppath, "w", encoding="utf-8") as f:
            f.write("06:01:57\tfps=60\tworst=18.5\tx=-120.3\tz=7.2\th=6.6\tdistrict=old_town\tplace=Shop Row\tspeed=0.0\tin=foot"
                    "\tweather=rain\thour=1.00\tpeople=41\tcars=17\theading=90\tnote=the kerb here, a note\n")
            f.write("06:03:10\tfps=60\tworst=18.5\tx=300.0\tz=-40.0\th=2.0\tdistrict=\tplace=\tspeed=0.0\tin=foot"
                    "\tweather=clear\thour=13.50\tpeople=0\tcars=0\theading=0\tnote=\n")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            got = show_places(ppath)
        out = buf.getvalue()
        ok = len(got) == 2 and "--at=-120.3,7.2 --time=1.00" in out and "note: the kerb here, a note" in out and "--at=300.0,-40.0" in out
        print(f"PLAYLOG {'ok' if ok else 'FAIL'}: --places lists 2 saved places, each with its note and the line that starts there")
        fails += not ok
    print(f"PLAYLOG: {'PASS' if fails == 0 else 'FAIL'} (4 verdicts, {fails} failed)")
    return 1 if fails else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("file", nargs="?")
    ap.add_argument("--below", type=float, default=30.0)
    ap.add_argument("--spike", type=float, default=100.0)
    ap.add_argument("--top", type=int, default=8)
    ap.add_argument("--mark", type=int)
    ap.add_argument("--places", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    if a.places and a.file:
        show_places(a.file)
        return 0
    if not a.file:
        ap.error("give a play log, or --self-test")
    report(read(a.file), a.below, a.spike, a.top, a.mark)
    return 0


if __name__ == "__main__":
    sys.exit(main())
