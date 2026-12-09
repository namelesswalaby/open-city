#!/usr/bin/env python3
"""The cost tour's record and its red rule (item 367; walaby, 2026-12-09: "So it's the development process").

    python3 tools/cost_tour.py [--godot=PATH] [--port=N] [--break] [--quick] [--label=NAME] [--csv=PATH] [--no-record]

Runs tools/cost_tour.gd headless on base:region (four fixed moments, each held 20 s once nothing waits:
the first 60 s after entering, the Yards platform with a train in, a pickup at 6 km/h among 20 traffic
cars, a helicopter at 95 m over the country), then:
  - keeps each moment's numbers in .test/sweep/cost.csv, in the main checkout (the sweep runs in
    .test/wt_sweep; git's common folder says where the main one is). A row is the build (the commit,
    "+dirty" when tracked files differ from it: such rows are kept but never compared against), the
    moment, process ms, physics ms, block work ms (means a frame), the slowest frame, squares built live
    and read from the bake. Headless draws nothing: there is no GPU number here.
  - judges each moment's cost (the median frame's process + physics ms; not "start": NOISE) against the build before (the newest
    clean build in the record that is not this one; the median of its runs). Red when a moment is
    RED_SHARE slower and at least FLOOR_MS more. The rule waits until WAIT_BUILDS clean builds are in
    the record (until then: PASS, "recorded").
Ends COST_TOUR: PASS or FAIL (naming the moment, the two costs and the build compared against).
--break runs the game with --cost-tour-break (10 ms of waiting in every frame's block work), records
nothing, and compares against the newest build in the record whatever their number: it must FAIL.
--label=NAME records the run under NAME instead of the commit (the noise between runs of one build).
"""
import csv, datetime as dt, os, re, statistics, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
RED_SHARE = 0.15          # walaby's 15% (the item)
FLOOR_MS = 1.0            # ...and at least this much more a frame: see NOISE below
WAIT_BUILDS = 3
MOMENTS = ["start", "station", "pickup", "hover"]
JUDGED = ["station", "pickup", "hover"]     # "start" is recorded, not judged: see NOISE
FIELDS = ["process_ms", "physics_ms", "cost_p50", "block_ms", "slowest_ms", "live", "baked", "frames", "waited_s", "cars"]
COLS = ["time", "build", "moment"] + FIELDS
# NOISE (item 367, the Mac mini, five runs of one build beside the sweep's other checks, 2026-12-09): the
# median frame's cost spread station 20%, pickup 11%, hover 15%, start 43% (how many squares come from the
# bake and how many are built live differs run to run: 345 live in one, 44 in another), so start is
# recorded and not judged. The means spread 19% to 59% (a crash in the traffic, a 140 ms frame), so they
# are kept and not judged either. Station and hover are at the red line: DEVLOG, Iteration 530.
LINE = re.compile(r"^COSTTOUR: (\w+) (process_ms=.*)$")


def git(*a):
    return subprocess.run(["git"] + list(a), cwd=os.getcwd(), capture_output=True, text=True, timeout=60).stdout.strip()


def main_root():
    common = git("rev-parse", "--git-common-dir")
    common = common if os.path.isabs(common) else os.path.join(os.getcwd(), common)
    return os.path.dirname(os.path.abspath(common))


def opt(name, default=None):
    for a in sys.argv[1:]:
        if a.startswith(name + "="):
            return a.split("=", 1)[1]
    return default


def cost(r):
    """A moment's cost: the median frame's process + physics ms (the means are kept, not judged: a traffic crash's spike moved them 43% between runs of one build)."""
    return float(r["cost_p50"]) if r.get("cost_p50") not in (None, "") else float(r["process_ms"]) + float(r["physics_ms"])


def read(path):
    if not os.path.exists(path):
        return []
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def baseline(rows, build, any_count):
    """The build before: {moment: median cost} of the newest clean build that is not `build`, its name, and how many clean builds there are."""
    order = []
    for r in rows:
        b = r["build"]
        if not any_count and (b.endswith("+dirty") or b == build):
            continue                  # (the fault is measured against any run in the record, this build's own too)
        if b in order:
            order.remove(b)
        order.append(b)
    if not order or (len(order) < WAIT_BUILDS and not any_count):
        return None, None, len(order)
    last = order[-1]
    by = {}
    for r in rows:
        if r["build"] == last:
            by.setdefault(r["moment"], []).append(cost(r))
    return {m: statistics.median(v) for m, v in by.items()}, last, len(order)


def main():
    breaking = "--break" in sys.argv or os.environ.get("OC_COST_TOUR_BREAK") == "1"
    godot = opt("--godot", "godot")
    port = opt("--port", "24601")
    path = opt("--csv", os.path.join(main_root(), ".test", "sweep", "cost.csv"))
    build = opt("--label") or (git("rev-parse", "--short", "HEAD") + ("+dirty" if git("status", "--porcelain", "-uno") else ""))
    cmd = [godot, "--headless", "--path", ".", "--", "--port=" + port, "--host", "--costtour", "--map=base:region"]
    if breaking:
        cmd.append("--cost-tour-break")
    if "--quick" in sys.argv:
        cmd.append("--cost-tour-quick")
    print("COST_TOUR: build %s%s, record %s" % (build, " (the fault)" if breaking else "", os.path.relpath(path, main_root())), flush=True)
    got = {}
    bad = []
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    try:
        for line in p.stdout:
            line = line.rstrip()
            if line.startswith("COSTTOUR") or "SCRIPT ERROR" in line or "Parse Error" in line:
                print(line, flush=True)
            if "SCRIPT ERROR" in line or "Parse Error" in line or line.startswith("COSTTOUR: FAIL"):
                bad.append(line)
            m = LINE.match(line)
            if m:
                got[m.group(1)] = dict(kv.split("=", 1) for kv in m.group(2).split())
        p.wait(timeout=60)
    finally:
        if p.poll() is None:
            p.kill()
    missing = [m for m in MOMENTS if m not in got]
    if missing or bad:
        print("COST_TOUR: FAIL (the tour did not run: %s)" % "; ".join((["no " + ", ".join(missing)] if missing else []) + bad[:2]))
        return 1
    rows = read(path)
    base, against, builds = baseline(rows, build, breaking)
    if not breaking and "--no-record" not in sys.argv and "--quick" not in sys.argv:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        new = not os.path.exists(path)
        with open(path, "a", newline="") as f:
            w = csv.DictWriter(f, fieldnames=COLS)
            if new:
                w.writeheader()
            now = dt.datetime.now().strftime("%Y-%m-%d %H:%M")
            for m in MOMENTS:
                w.writerow({"time": now, "build": build, "moment": m, **{k: got[m].get(k, "") for k in FIELDS}})
    for m in MOMENTS:
        print("COST_TOUR: %-8s %.2f ms the median frame (means: process %s, physics %s, block %s), slowest %s ms, %s live, %s baked%s" % (
            m, cost(got[m]), got[m]["process_ms"], got[m]["physics_ms"], got[m]["block_ms"], got[m]["slowest_ms"], got[m]["live"], got[m]["baked"],
            "; build %s: %.2f" % (against, base[m]) if base and m in base else ""))
    if base is None:
        if breaking:
            print("COST_TOUR: FAIL (the fault, and no build in the record to compare against)")
            return 1
        print("COST_TOUR: PASS (recorded; the red rule waits for %d clean builds in the record, %d so far)" % (WAIT_BUILDS, builds))
        return 0
    red = []
    for m in JUDGED:
        if m in base:
            a, b = base[m], cost(got[m])
            if b > a * (1 + RED_SHARE) and b - a >= FLOOR_MS:
                red.append("%s %.2f -> %.2f ms a frame, +%.0f%% against build %s" % (m, a, b, (b / a - 1) * 100 if a > 0 else 999, against))
    if red:
        print("COST_TOUR: FAIL (slower than the build before: %s)" % "; ".join(red))
        return 1
    print("COST_TOUR: PASS (no moment %.0f%% slower than build %s)" % (RED_SHARE * 100, against))
    return 0


if __name__ == "__main__":
    sys.exit(main())
