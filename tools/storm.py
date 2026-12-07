#!/usr/bin/env python3
"""Check: a storm kept and joined (weather WS9, Iteration 325; tools/storm.gd says what each copy checks).

    python3 tools/storm.py [--godot=PATH] [--port=24611] [--break=hour]

Five copies of the game, headless, in this checkout, two at a time at most:
  1. a host that begins a new world in user://worlds/_storm_<port>/, turns the weather on, moves the
     clock to its seed's first storm and quits (the world file written as a real game writes it);
  2. a fresh host on that folder (another --seed), and a guest that joins it: both must be in the storm
     from their first frame in the game, with the storm's light at once, and agree;
  3. a host with the storm held by the rule (--weather=storm), and a guest that joins it: the same.
Ends STORM: PASS or FAIL. --break=hour: the save copy does not write the hour (--world-drop=hour);
the load copy is then not in the storm, and it must end FAIL.
"""
import os
import shutil
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main() -> int:
    godot = os.environ.get("OC_GODOT") or shutil.which("godot") or "/Applications/Godot.app/Contents/MacOS/Godot"
    port = 24611
    brk = ""
    for a in sys.argv[1:]:
        if a.startswith("--godot="):
            godot = a.split("=", 1)[1]
        elif a.startswith("--port="):
            port = int(a.split("=", 1)[1])
        elif a.startswith("--break="):
            brk = a.split("=", 1)[1]
    folder = "_storm_%d" % port
    base = [godot, "--headless", "--path", ROOT, "--", "--port=%d" % port]

    def show(tag, text):
        for line in text.splitlines():
            if line.startswith(("CHECK", "STORM")) or "ERROR" in line or "Parse Error" in line:
                print("%s %s" % (tag, line))

    def pair(host_args, guest_args, limit):
        host = subprocess.Popen(base + host_args, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        time.sleep(8)
        guest = subprocess.Popen(base + guest_args, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        outs = []
        for p in (host, guest):
            try:
                out, _ = p.communicate(timeout=limit)
            except subprocess.TimeoutExpired:
                p.kill()                         # (only the copies this script started, by their handles)
                out, _ = p.communicate()
                out += "\nSTORM: timed out"
            outs.append((p.returncode, out))
        return outs

    ok = True
    try:
        save = subprocess.run(base + ["--host", "--storm=save", "--seed=105", "--world-folder=" + folder, "--player-secret=storm-host"]
                              + (["--world-drop=hour"] if brk == "hour" else []), cwd=ROOT, capture_output=True, text=True, timeout=180)
        code, out = save.returncode, save.stdout + save.stderr
    except subprocess.TimeoutExpired:
        code, out = -9, "STORM saved: timed out"
    show("save:", out)
    if "STORM saved: PASS" not in out:
        print("STORM: FAIL (the save copy did not reach a storm: exit %s)" % code)
        return 1

    for name, host_args in (("load", ["--host", "--storm=load", "--seed=99", "--world-folder=" + folder, "--player-secret=storm-host"]),
                            ("hold", ["--host", "--storm=hold", "--weather=storm", "--player-secret=storm-host"])):
        (hc, hout), (gc, gout) = pair(host_args, ["--join=127.0.0.1", "--storm", "--player-secret=storm-guest"], 240)
        show(name + " host:", hout)
        show(name + " guest:", gout)
        for who, c, text in (("host", hc, hout), ("guest", gc, gout)):
            bad = [l for l in text.splitlines() if l.startswith(("ERROR", "SCRIPT ERROR")) or "Parse Error" in l]
            if c != 0 or bad:
                print("STORM %s %s: did not end well (exit %s, %d ERROR lines)" % (name, who, c, len(bad)))
                ok = False
        if ("STORM %s: PASS" % name) not in hout:
            ok = False
    print("STORM: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
