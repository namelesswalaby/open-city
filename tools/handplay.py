#!/usr/bin/env python3
"""Check: hand-play proof, as far as a script can (pool P29; tools/handplay.gd says the steps H1 to H6).

Starts a host and one guest of `--handplay`, headless, on the game's own map (--map=base:region), each with a kept-city
cache of its own and a time limit; the guest walks, fights, drives, takes and enters a home, walks into
the pub and rides the metro, with made-up keys and mouse; the host watches its copy of it. Prints every
HANDPLAY line of both copies, then HANDPLAY: PASS or FAIL: the host's verdict must pass, both copies
must end by themselves with code 0, with no SCRIPT ERROR or Parse Error line.

    python3 tools/handplay.py [--port=24651] [--godot=<path>] [--break=keys|noview] [--only=H2] [--station=south_ditch]
        --station=NAME: H6 gets on at that metro station (yards by default)
        --only=H2 (or H6...): that step alone, on both copies (the verdict wants one step)
        --break=keys: the guest's keys and mouse are dropped (--handplay-break=keys): must end FAIL.
        --break=noview: the headless guest is left with no view, so it takes no input events: must end FAIL.
Logs go to .test/handplay/host.log and guest.log.
"""
import os
import shutil
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIMIT = 900.0


def godot(given: str) -> str:
    if given:
        return given
    if os.environ.get("OC_GODOT"):
        return os.environ["OC_GODOT"]
    return shutil.which("godot") or "/Applications/Godot.app/Contents/MacOS/Godot"


def main() -> int:
    port, given, brk, only, extra = "24651", "", "", "", []
    for a in sys.argv[1:]:
        if a.startswith("--port="):
            port = a.split("=", 1)[1]
        elif a.startswith("--godot="):
            given = a.split("=", 1)[1]
        elif a.startswith("--break="):
            brk = a.split("=", 1)[1]
        elif a.startswith("--only="):
            only = a.split("=", 1)[1]
        elif a.startswith("--station="):
            extra.append("--handplay-station=" + a.split("=", 1)[1])
    out = os.path.join(ROOT, ".test", "handplay")
    os.makedirs(out, exist_ok=True)
    common = [godot(given), "--headless", "--path", ROOT, "--", "--map=base:region"] + (["--handplay-only=" + only] if only else []) + extra
    logs = {n: open(os.path.join(out, n + ".log"), "w") for n in ("host", "guest")}
    began = time.time()
    procs = {"host": subprocess.Popen(common + ["--host", "--handplay", "--port=" + port, "--bake-dir=handplay_host"],
                                      stdout=logs["host"], stderr=subprocess.STDOUT)}
    time.sleep(8.0)
    g = common + ["--join=127.0.0.1", "--handplay", "--port=" + port, "--bake-dir=handplay_guest"]
    if brk:
        g.append("--handplay-break=" + brk)
    procs["guest"] = subprocess.Popen(g, stdout=logs["guest"], stderr=subprocess.STDOUT)
    codes = {}
    deadline = began + LIMIT
    while len(codes) < 2 and time.time() < deadline:
        for n, p in procs.items():
            if n not in codes and p.poll() is not None:
                codes[n] = p.returncode
                deadline = min(deadline, time.time() + 20.0)
        time.sleep(0.5)
    for n, p in procs.items():
        if n not in codes:
            p.kill()                       # (only the copies this script started, by their handles)
            p.wait()
            codes[n] = "timed out"
    for f in logs.values():
        f.close()
    ok = True
    for n in ("guest", "host"):
        text = open(os.path.join(out, n + ".log"), errors="replace").read()
        for line in text.splitlines():
            if line.startswith("HANDPLAY") or "SCRIPT ERROR" in line or "Parse Error" in line:
                print("%s: %s" % (n, line))
        if codes[n] != 0 or "SCRIPT ERROR" in text or "Parse Error" in text:
            print("%s: did not end well (exit %s); its log is .test/handplay/%s.log" % (n, codes[n], n))
            ok = False
        if n == "host" and "HANDPLAY: PASS" not in text:
            ok = False
    print("HANDPLAY took %.0f s" % (time.time() - began))
    print("HANDPLAY: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
