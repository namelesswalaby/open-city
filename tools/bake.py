#!/usr/bin/env python3
"""The kept city, step 5 (the DEVLOG's Iteration 175, section 5): the whole map baked on the
two machines that make the game, and by the sweep. No model, no window.

    python3 tools/bake.py [--parts 4] [--map base:region] [--port 24801] [--dir NAME]
                          [--secs 900] [--fault] [--nice]

It starts --parts headless copies of the game, each hosting on a port of its own (--port and
up, one a share; the sweep's are 24701 and up, the team's slots 24601 to 24691), each baking its share of
the kept set (every listed square and every square with a stretch of way:
`-- --host --bake --bake-part=i/N`, tools/bake.gd). A square whose file is there with this
machine's stamp is left alone (F7), so a second run, or a run after a change, bakes only what
the change made stale. Then one more copy, the warm pass (`--bake-part=1/1`), checks every
square, bakes what is left, says the cache's size and writes the index, on --port again.
The sweep runs it with --parts 1, so it takes only the port the sweep gives it.

The cache is the game's own (user://baked/<map>/), so the sweep, a build and a game started
on the same machine share it; --dir NAME bakes into a cache of its own (user://baked/<map>_NAME,
whose stamps differ: for a cold measure without emptying the usual one).

It prints the cold time (the shares, side by side), the warm time, the cache's size, and ends
    BAKEALL: PASS ...   every share ran and the warm pass baked nothing and refused nothing
    BAKEALL: FAIL ...   and why
--fault: every share leaves out its last square (--bake-fault=part), so the warm pass bakes
them and this must FAIL. It never prints a folder of this machine.
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PART = re.compile(r"^BAKE PART (?P<i>\d+)/(?P<n>\d+): (?P<mine>\d+) squares of (?P<every>\d+) in the kept set; (?P<fresh>\d+) fresh .*?, (?P<baked>\d+) baked \((?P<missing>\d+) with no file, (?P<stale>\d+) stale\), (?P<nothing>\d+) keep nothing, (?P<refused>\d+) built and refused (?P<why>.*?), (?P<busy>\d+) busy; (?P<secs>[\d.]+) s; a square built on the main thread: median (?P<med>[\d.]+) ms, 95th (?P<p95>[\d.]+), most (?P<most>[\d.]+)")
CACHE = re.compile(r"^BAKE CACHE: (\d+) square files, ([\d.]+) MB on disk \((\d+) KB a square\)")


GODOT = ""


def godot():
    for p in (GODOT, os.environ.get("GODOT"), shutil.which("godot"), "/Applications/Godot.app/Contents/MacOS/Godot"):
        if p and os.path.exists(p):
            return p
    return "godot"


def cmd(a, part, port):
    c = [godot(), "--headless", "--path", ROOT, "--", "--host", "--bake", "--bake-part=" + part,
         "--map=" + a.map, "--port=%d" % port]
    if a.dir:
        c.append("--bake-dir=" + a.dir)
    if a.fault and part != "1/1":
        c.append("--bake-fault=part")
    if a.nice:
        c = ["nice", "-n", "19"] + c
    return c


def parse(out):
    part = cache = None
    errors = 0
    for line in out.splitlines():
        m = PART.match(line)
        if m:
            part = m
        m = CACHE.match(line)
        if m:
            cache = m
        if "SCRIPT ERROR" in line or "Parse Error" in line:
            errors += 1
    return part, cache, errors


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--parts", type=int, default=4)
    ap.add_argument("--map", default="base:region")
    ap.add_argument("--port", type=int, default=24801)
    ap.add_argument("--dir", default="")
    ap.add_argument("--secs", type=int, default=900, help="time limit of each copy")
    ap.add_argument("--fault", action="store_true")
    ap.add_argument("--nice", action="store_true", help="the copies at the lowest priority")
    ap.add_argument("--godot", default="", help="the Godot to run (the sweep's)")
    a = ap.parse_args()
    global GODOT
    GODOT = a.godot
    n = max(1, a.parts)
    fails = []
    began = time.time()
    procs = []
    for i in range(1, n + 1):
        procs.append((i, subprocess.Popen(cmd(a, "%d/%d" % (i, n), a.port + i - 1), cwd=ROOT,
                                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)))
    baked = refused = squares = nothing = 0
    slowest = []
    for i, p in procs:
        try:
            out, _ = p.communicate(timeout=a.secs)
        except subprocess.TimeoutExpired:
            p.kill()
            out, _ = p.communicate()
            fails.append("share %d/%d ran past %d s" % (i, n, a.secs))
        m, _, errs = parse(out)
        if p.returncode != 0:
            fails.append("share %d/%d exit %s" % (i, n, p.returncode))
        if errs:
            fails.append("share %d/%d: %d script errors" % (i, n, errs))
        if m is None:
            fails.append("share %d/%d said no BAKE PART line" % (i, n))
            continue
        print(m.group(0))
        for line in out.splitlines():
            if line.startswith("BAKE PART stale:"):
                print(line[:400])
        squares += int(m["mine"])
        baked += int(m["baked"])
        nothing += int(m["nothing"])
        refused += int(m["refused"])
        slowest.append(float(m["most"]))
    cold = time.time() - began
    print("BAKEALL cold: %d shares side by side in %.0f s (each copy's start included): %d squares, %d baked, %d keep nothing, %d built and refused"
          % (n, cold, squares, baked, nothing, refused))
    began = time.time()
    p = subprocess.run(cmd(a, "1/1", a.port), cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                       text=True, timeout=a.secs)
    warm = time.time() - began
    m, c, errs = parse(p.stdout)
    if p.returncode != 0:
        fails.append("the warm pass exit %s" % p.returncode)
    if errs:
        fails.append("the warm pass: %d script errors" % errs)
    if m is None:
        fails.append("the warm pass said no BAKE PART line")
    else:
        print(m.group(0))
        for line in p.stdout.splitlines():
            if line.startswith("BAKE PART stale:"):
                print(line[:400])
            if line.startswith("BAKE MIDDLE:"):     # (the middle level's tiles: core/middle.gd, the kept city step 6)
                print(line)
        print("BAKEALL warm: %.0f s in all (the copy's start included), %s s checking %s squares"
              % (warm, m["secs"], m["mine"]))
        if int(m["missing"]) > int(m["nothing"]) or int(m["refused"]):
            fails.append("the warm pass found %d squares with no file and refused %s (the shares left them)" % (int(m["missing"]) - int(m["nothing"]), m["refused"]))
        stale = int(m["stale"])
        if stale:
            print("BAKEALL stale after the shares: %d squares a share stamped otherwise than a fresh copy works out, baked again by the warm pass"
                  " (the DEVLOG, the kept city step 5: squares on a 16-square grid, cause not found)" % stale)
        if sum(int(m[g]) for g in ("fresh", "baked", "nothing", "refused", "busy")) != int(m["every"]):
            fails.append("the warm pass did not account for every square")
    if c is None:
        fails.append("the warm pass said no BAKE CACHE line")
    else:
        print(c.group(0))
    if fails:
        print("BAKEALL: FAIL (%s)" % "; ".join(fails))
        return 1
    print("BAKEALL: PASS (%d squares in %d shares, cold %.0f s, warm %.0f s, the cache %s MB; %d stale after the shares)"
          % (int(m["every"]), n, cold, warm, c.group(2), stale))
    return 0


if __name__ == "__main__":
    sys.exit(main())
