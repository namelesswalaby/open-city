"""A06. Run after the normal load check. Use --pair for the two-copy save and return.

    python3 tools/check_north_arrivals.py
    python3 tools/check_north_arrivals.py --trip
    python3 tools/check_north_arrivals.py --pair
"""
import argparse
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / ".test"


def start(args, who, stage, world):
    subprocess.run([sys.executable, "tools/godot_running.py", "gate"], cwd=ROOT, check=True)
    cmd = [args.godot, "--headless", "--path", ".", "--quit-after",
           "84000" if args.trip else "21000"]
    if not args.pair:
        cmd += ["--fixed-fps", "60"]
    cmd += ["--", f"--port={args.port}", "--map=base:region", "--north-check"]
    cmd.append("--join=127.0.0.1" if who == "guest" else "--host")
    if args.pair:
        cmd += ["--north-pair", "--player-secret=north-test-" + who]
        if who == "host":
            cmd.append("--world-folder=" + world)
        if stage == "return":
            cmd.append("--north-return")
    if args.trip:
        cmd.append("--north-trip")
    log = OUT / f"north-{stage}-{who}.log"
    with log.open("wb") as dest:
        return subprocess.Popen(cmd, cwd=ROOT, stdout=dest, stderr=subprocess.STDOUT), log


def check(args, stage, world):
    procs = []
    try:
        host, log = start(args, "host", stage, world)
        procs.append((host, log))
        if args.pair:
            for _ in range(180):
                if "573 WAITING" in log.read_text(errors="replace"):
                    break
                if host.poll() is not None:
                    print("Host failed to start. See", log.name)
                    return False
                time.sleep(1)
            else:
                print("Host timeout. See", log.name)
                return False
            procs.append(start(args, "guest", stage, world))
        passed = True
        for proc, log in procs:
            status = proc.wait(timeout=1100 if args.trip else 325)
            output = log.read_text(errors="replace")
            print(log.name)
            for line in output.splitlines():
                if line.startswith(("573 ", "NORTH ", "ERROR", "SCRIPT ERROR")):
                    print(line)
            if status != 0 or "NORTH ARRIVALS: PASS" not in output or "ERROR" in output:
                passed = False
        return passed
    finally:
        for proc, _ in procs:
            if proc.poll() is None:
                proc.terminate()
                proc.wait(timeout=15)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--pair", action="store_true")
    mode.add_argument("--trip", action="store_true")
    parser.add_argument("--godot", default="godot")
    parser.add_argument("--port", type=int, default=27577)
    args = parser.parse_args()
    OUT.mkdir(exist_ok=True)
    world = "northtest" + str(time.time_ns())
    stages = ["fresh", "return"] if args.pair else ["trip" if args.trip else "single"]
    return 0 if all(check(args, stage, world) for stage in stages) else 1


if __name__ == "__main__":
    sys.exit(main())
