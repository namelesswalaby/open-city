#!/usr/bin/env python3
"""A robot player goes over the whole map, in many short runs of the game, and every finding is kept as it is made.

    python3 tools/map_robot.py --out FOLDER [--godot PATH] [--workers 3] [--minutes N] [--modes scan,drive,walk]
                               [--port 24711] [--list candidates.jsonl]      (the last with --modes check)

Cuts each mode's work into parts (tools/map_robot.gd says what each mode does), runs --workers games side by side, and writes one
file a part in FOLDER. Run again with the same FOLDER it goes on where it stopped. A game that crashes or hangs is a finding too
("crash" or "hang", with the place it was at); the unit it was at is given up and the part goes on. A game holds 3 to 4 GB.
Ends with one line of counts a mode. Nothing here is a PASS: it is a list of places to look at, each to be run again.
"""
import argparse
import json
import subprocess
import threading
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PARTS = {"scan": 24, "drive": 24, "walk": 40, "check": 3}
LIMIT = 2400           # seconds a part's game may run
QUIET = 420            # seconds without a line written, once it has begun, is a hang


def records(path):
    if not path.exists():
        return []
    out = []
    for line in path.read_text(errors="replace").splitlines():
        try:
            out.append(json.loads(line))
        except ValueError:
            pass                      # (the line a crash cut short)
    return out


def give_up(path, kind, more):
    """The unit a stopped game was at: written down as a finding, and not tried again."""
    begun, closed = None, set()
    for r in records(path):
        if r["kind"] == "begin":
            begun = r["unit"]
        elif r["kind"] in ("done", "gave_up"):
            closed.add(r["unit"])
    with path.open("a") as f:
        f.write("\n")
        if begun and begun not in closed:
            f.write(json.dumps({"kind": kind, "unit": begun, **more}) + "\n")
            f.write(json.dumps({"kind": "gave_up", "unit": begun}) + "\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", required=True)
    ap.add_argument("--godot", default="godot")
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--minutes", type=float, default=1e9, help="start no new game after this long, and stop those running")
    ap.add_argument("--modes", default="scan,drive,walk")
    ap.add_argument("--port", type=int, default=24711)
    ap.add_argument("--list", default="")
    ap.add_argument("--clock", action="store_true", help="at the clock's own speed (else as fast as it goes)")
    ap.add_argument("more", nargs="*", help="switches for the game, after --")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    end = time.time() + a.minutes * 60
    jobs = []
    lists = [[(m, i, PARTS[m]) for i in range(1, PARTS[m] + 1)] for m in a.modes.split(",")]
    while any(lists):                 # a part of each mode by turns, so a run cut short has some of everything
        for one in lists:
            if one:
                jobs.append(one.pop(0))
    lock = threading.Lock()

    def finished(path):
        return any(r["kind"] == "end" for r in records(path))

    def work(n):
        while time.time() < end:
            with lock:
                if not jobs:
                    return
                mode, i, parts = jobs.pop(0)
            path = out / f"{mode}_{i:02d}.jsonl"
            for _ in range(12):
                if finished(path) or time.time() >= end:
                    break
                cmd = [a.godot, "--headless"] + ([] if a.clock else ["--fixed-fps", "60"]) + ["--path", str(ROOT), "tools/map_robot.tscn", "--",
                       "--solo", "--map=base:region", "--no-capture", "--bake=off", f"--port={a.port + n * 10}", f"--robot={mode}", f"--robot-part={i}/{parts}", f"--robot-out={path}"]
                cmd += ([f"--robot-list={a.list}"] if a.list else []) + a.more
                began = time.time()
                with (out / f"{mode}_{i:02d}.log").open("a") as log:
                    game = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT)
                    why = ""
                    while game.poll() is None:
                        time.sleep(2)
                        now = time.time()
                        last = max(began, path.stat().st_mtime if path.exists() else 0)
                        if now >= end:
                            why = "time"
                        elif now - last > QUIET:
                            why = "hang"
                        elif now - began > LIMIT:
                            why = "long"
                        if why:
                            game.kill()
                            game.wait()
                if finished(path) or why in ("time", "long"):
                    continue
                give_up(path, why or "crash", {"code": game.returncode})

    threads = [threading.Thread(target=work, args=(n,)) for n in range(a.workers)]
    for th in threads:
        th.start()
    for th in threads:
        th.join()
    status(out)


def status(out):
    for mode in PARTS:
        c, parts, ended = Counter(), 0, 0
        for p in sorted(out.glob(f"{mode}_*.jsonl")):
            parts += 1
            for r in records(p):
                c[r["kind"]] += 1
            ended += finished_in(p)
        if parts:
            units = c.pop("done", 0)
            begun = c.pop("begin", 0)
            c.pop("end", 0)
            print(f"MAP_ROBOT {mode}: {ended} of {PARTS[mode]} parts ended, {units} units done ({begun} begun); {dict(c)}")


def finished_in(path):
    return any(r["kind"] == "end" for r in records(path))


if __name__ == "__main__":
    main()
