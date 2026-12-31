#!/usr/bin/env python3
"""A world saved and read back keeps everything a day of play adds (pool P32; tools/world_keeps.gd).

    python3 tools/world_keeps.py [--godot=PATH] [--port=24631] [save copy's extra switches...]

Three copies of the game, headless, in this checkout: a host that plays a day into a new world in
user://worlds/_keeps_<port>/ and quits (the file written as a real game writes it), then a fresh host
on the same folder, and a guest that joins it. The host compares each part (K1 to K11), the guest what
it was sent (G1 to G7). Ends WORLDKEEPS: PASS or FAIL. Switches after the known ones go to the save
copy: the made faults `--world-drop=hour`, `--world-drop=trains`, `--world-drop=locks`, `--world-drop=broken`, `--world-drop=meets` (that part not
written) must each turn it red.
"""
import os
import subprocess
import sys
import threading
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main() -> int:
    godot = os.environ.get("GODOT", "godot")
    port = 24631
    extra = []
    for a in sys.argv[1:]:
        if a.startswith("--godot="):
            godot = a.split("=", 1)[1]
        elif a.startswith("--port="):
            port = int(a.split("=", 1)[1])
        else:
            extra.append(a)
    folder = "_keeps_%d" % port
    base = [godot, "--headless", "--path", ROOT, "--"]
    common = ["--map=base:region", "--port=%d" % port, "--world-folder=" + folder]
    if "--keeps-boat" in extra:
        extra.remove("--keeps-boat")
        common.append("--keeps-boat")          # (every copy: item 689, the houseboat claimed, a boat kept in its mooring)

    if "--keeps-boat-away" in extra:
        extra.remove("--keeps-boat-away")
        common.append("--keeps-boat-away")     # (the made fault: the kept boat moved 100 m from its berth; K10 must go red)

    def run(args, limit):
        try:
            p = subprocess.run(base + args, cwd=ROOT, capture_output=True, text=True, timeout=limit)
            return p.returncode, p.stdout + p.stderr
        except subprocess.TimeoutExpired as e:
            out = (e.stdout or b"") + (e.stderr or b"")
            return -9, out.decode("utf-8", "replace") if isinstance(out, bytes) else out

    def show(tag, text):
        for line in text.splitlines():
            if line.startswith(("CHECK", "WORLDKEEPS", "ERROR", "SCRIPT ERROR", "Parse Error", "FILES")) or "ERROR" in line:
                print("%s %s" % (tag, line))

    code, out = run(["--host", "--worldkeeps=save", "--seed=7", "--player-secret=keeps-host"] + common + extra, 180)
    show("save:", out)
    if "WORLDKEEPS saved: PASS" not in out:
        print("WORLDKEEPS: FAIL (the save copy did not play its day: exit %d)" % code)
        return 1

    host = subprocess.Popen(base + ["--host", "--worldkeeps=load", "--seed=99", "--player-secret=keeps-host"] + common,
                            cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    hlines = []
    ready = threading.Event()
    seen = []

    def drain():
        for line in host.stdout:
            hlines.append(line)
            if "K0 the save copy's expect.json read" in line and "CHECK ok" in line:
                seen.append(1)
                ready.set()
        ready.set()

    reader = threading.Thread(target=drain, daemon=True)
    reader.start()
    # the guest starts when the host has read its world, not after a fixed sleep
    ready.wait(float(os.environ.get("WORLDKEEPS_READY_WAIT", "120")))
    if not seen:
        host.kill()
        host.wait()
        print("WORLDKEEPS: FAIL (the host never said it was ready: no guest started)")
        return 1
    guest = subprocess.Popen(base + ["--join=127.0.0.1", "--worldkeeps", "--map=base:region", "--port=%d" % port,
                                     "--player-secret=keeps-guest"] + [a for a in common if a == "--keeps-boat"],
                             cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    outs = {}
    try:
        outs["guest:"] = guest.communicate(timeout=240)[0]
    except subprocess.TimeoutExpired:
        guest.kill()
        outs["guest:"] = (guest.communicate()[0] or "") + "\n(timed out)"
    try:
        host.wait(timeout=120)
    except subprocess.TimeoutExpired:
        host.kill()
        host.wait()
    reader.join(5)
    outs["host:"] = "".join(hlines)
    show("host:", outs["host:"])
    show("guest:", outs["guest:"])
    if "WORLDKEEPS guest: PASS" not in outs["guest:"]:
        print("guest's last lines:")
        print("\n".join(outs["guest:"].splitlines()[-15:]))
    bad = []
    for tag, text in (("save", out), ("host", outs["host:"]), ("guest", outs["guest:"])):
        if "SCRIPT ERROR" in text or "Parse Error" in text:
            bad.append("%s: a script error" % tag)
        if "UNKNOWN" in text:
            bad.append("%s: an UNKNOWN" % tag)
        if "CHECK FAIL" in text and ("WORLDKEEPS: PASS" in text or "WORLDKEEPS guest: PASS" in text or "WORLDKEEPS saved: PASS" in text):
            bad.append("%s: FAIL beside PASS" % tag)
    for b in bad:
        print("WORLDKEEPS: contradictory or broken log, " + b)
    ok = not bad and "WORLDKEEPS: PASS" in outs["host:"] and "WORLDKEEPS guest: PASS" in outs["guest:"]
    ok = ok and host.returncode == 0 and guest.returncode == 0 and code == 0
    print("WORLDKEEPS: %s (exits: save %d, host %s, guest %s)" % ("PASS" if ok else "FAIL", code, host.returncode, guest.returncode))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
