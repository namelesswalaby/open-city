#!/usr/bin/env python3
"""Start the local-model bench only when no copy of Godot is running (item 203 (c)), and log the
machine's memory while it runs.

  python3 tools/localmodel/gate.py [--wait=SECS] -- <bench.py arguments>

Waits (at most --wait seconds, default 900) for a moment with no Godot process at all (any slot's
test, the sweep's, or walaby's game), then runs tools/localmodel/bench.py with the arguments after
`--`. Every 20 s it writes a line to .test/localmodel/memory.log: the free and compressed memory from
vm_stat, the swap used, and how many Godot copies had started meanwhile (the gate holds only at the
start; it cannot stop a teammate's test starting later, so the log says how many ran alongside).
"""
from __future__ import annotations

import os
import re
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
LOG = os.path.join(ROOT, ".test", "localmodel", "memory.log")
GODOT = re.compile(r"^\s*\d+ \S*(/godot|opencity)[^ /]*( |$)", re.I)


def godots() -> int:
    out = subprocess.run(["ps", "-axo", "pid=,command="], capture_output=True, text=True).stdout
    return sum(1 for l in out.splitlines() if GODOT.search(l) and "--editor" not in l)


def memory() -> str:
    vm = subprocess.run(["vm_stat"], capture_output=True, text=True).stdout
    page = int(re.search(r"page size of (\d+)", vm).group(1))
    get = lambda k: int(re.search(k + r":\s+(\d+)", vm).group(1)) * page / 2**30
    sw = subprocess.run(["sysctl", "-n", "vm.swapusage"], capture_output=True, text=True).stdout.strip()
    used = re.search(r"used = ([\d.]+)M", sw)
    return "free %.1f GB, compressed %.1f GB, swap used %.1f GB" % (
        get("Pages free"), get("Pages occupied by compressor"), float(used.group(1)) / 1024 if used else -1)


def main(argv):
    wait = 900
    if "--" in argv:
        i = argv.index("--")
        opts, rest = argv[:i], argv[i + 1:]
    else:
        opts, rest = argv, []
    for o in opts:
        if o.startswith("--wait="):
            wait = int(o.split("=", 1)[1])
    t0 = time.time()
    while godots():
        if time.time() - t0 > wait:
            print("GATE: no moment without Godot in %d s; bench not started" % wait)
            return 3
        time.sleep(2)
    log = open(LOG, "a")
    log.write("%s start after %.0f s of waiting; %s\n" % (time.strftime("%H:%M:%S"), time.time() - t0, memory()))
    log.flush()
    p = subprocess.Popen(["python3", os.path.join(HERE, "bench.py")] + rest)
    most = 0
    while p.poll() is None:
        time.sleep(20)
        n = godots()
        most = max(most, n)
        log.write("%s %s; Godot copies running: %d\n" % (time.strftime("%H:%M:%S"), memory(), n))
        log.flush()
    log.write("%s end, bench exit %d; most Godot copies alongside: %d\n" % (time.strftime("%H:%M:%S"), p.returncode, most))
    print("GATE: bench exit %d; most Godot copies alongside it %d (memory in .test/localmodel/memory.log)" % (p.returncode, most))
    return p.returncode


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
