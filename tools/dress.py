#!/usr/bin/env python3
"""Check: a block's dress from its district (core/districts.gd, dress(); tools/dress.gd; Iteration 252).

Runs the host and one guest of `--dress` on base:region, each with a time limit, and ends with
DRESS: PASS or FAIL. Both halves must pass: the host's checks (E1 to E3: one block in two
districts takes two looks, what a block names for itself is kept, the real map's squares) and the
guest's (E6: every square dressed as the host dresses it).

    python3 tools/dress.py [--port=24611] [--godot=<path>] [--fault]   (--fault: the dress forgets
                                                    the square on the guest; must end FAIL)
Godot: --godot=, else OC_GODOT, else `godot` on PATH, else the Mac's application. Logs go to .test/dress_*.log.
"""
import os
import shutil
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


GODOT = ""


def godot() -> str:
    if GODOT:
        return GODOT
    if os.environ.get("OC_GODOT"):
        return os.environ["OC_GODOT"]
    found = shutil.which("godot")
    if found:
        return found
    return "/Applications/Godot.app/Contents/MacOS/Godot"


def main() -> int:
    port = "24611"
    fault = False
    for a in sys.argv[1:]:
        if a.startswith("--port="):
            port = a.split("=", 1)[1]
        elif a.startswith("--godot="):
            global GODOT
            GODOT = a.split("=", 1)[1]
        elif a == "--fault":
            fault = True
    os.makedirs(os.path.join(ROOT, ".test"), exist_ok=True)
    logs = {who: os.path.join(ROOT, ".test", "dress_%s.log" % who) for who in ("host", "guest")}
    common = [godot(), "--headless", "--path", ROOT, "--"]
    host_cmd = common + ["--host", "--map=base:region", "--dress", "--port=" + port]
    guest_cmd = common + ["--join=127.0.0.1", "--map=base:region", "--dress", "--port=" + port]
    if fault:
        guest_cmd.append("--dress-fault")
    with open(logs["host"], "w") as hl, open(logs["guest"], "w") as gl:
        host = subprocess.Popen(host_cmd, stdout=hl, stderr=subprocess.STDOUT)
        time.sleep(8.0)
        guest = subprocess.Popen(guest_cmd, stdout=gl, stderr=subprocess.STDOUT)
        codes = {}
        for who, proc, limit in (("guest", guest, 150), ("host", host, 60)):
            try:
                codes[who] = proc.wait(timeout=limit)
            except subprocess.TimeoutExpired:
                proc.kill()            # (only the copies this script started, by their handles)
                proc.wait()
                codes[who] = "timed out"
    ok = True
    for who in ("host", "guest"):
        text = open(logs[who], errors="replace").read()
        for line in text.splitlines():
            if line.startswith("CHECK") or line.startswith("DRESS") or "SCRIPT ERROR" in line or "Parse Error" in line:
                print("%s: %s" % (who, line))
        passed = ("DRESS %s: PASS" % who) in text and codes[who] == 0 and "SCRIPT ERROR" not in text
        if not passed:
            print("%s: did not pass (exit %s); its log is .test/dress_%s.log" % (who, codes[who], who))
        ok = ok and passed
    print("DRESS: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
