#!/usr/bin/env python3
"""Run the No bull check in fresh copies of the game on one private test folder."""
import argparse
import os
from pathlib import Path
import subprocess
import sys
import threading
import uuid

ROOT = Path(__file__).resolve().parents[1]


def same_sandbox(before, after):
    return bool(before) and before == after


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--godot", default=os.environ.get("GODOT", "godot"))
    parser.add_argument("--port", type=int, default=24638)
    parser.add_argument("--nobull-break", choices=["shared", "station", "late"])
    args = parser.parse_args()
    folder = "_nobull_" + uuid.uuid4().hex
    base = [args.godot, "--headless", "--path", str(ROOT), "--", "--map=base:region",
            "--north-arrivals", "--port=" + str(args.port), "--world-folder=" + folder]
    if args.nobull_break:
        base.append("--nobull-break=" + args.nobull_break)

    def command(stage):
        secret = "guest" if stage == "guest" else "host"
        return base + ["--nobull-check=" + stage, "--player-secret=nobull-" + secret]

    def check(stage, output, code):
        for line in output.splitlines():
            if line.startswith(("CHECK", "NO_BULL", "SCRIPT ERROR", "ERROR", "Parse Error")):
                print(line)
        if code or "SCRIPT ERROR" in output or "Parse Error" in output:
            raise RuntimeError(stage + " failed")
        if "NO_BULL " + stage + " OK" not in output.splitlines():
            raise RuntimeError(stage + " did not finish")
        return output

    def run(stage):
        result = subprocess.run(command(stage), cwd=ROOT, capture_output=True,
                                text=True, errors="replace", timeout=180)
        return check(stage, result.stdout + result.stderr, result.returncode)

    def with_guest():
        ready = threading.Event()
        lines = []
        host = subprocess.Popen(command("death"), cwd=ROOT, stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, text=True, errors="replace")

        def drain():
            for line in host.stdout:
                lines.append(line)
                if line.strip() == "NO_BULL READY":
                    ready.set()
            ready.set()

        reader = threading.Thread(target=drain, daemon=True)
        reader.start()
        try:
            if not ready.wait(120) or not any(line.strip() == "NO_BULL READY" for line in lines):
                raise RuntimeError("Host did not reach the guest check")
            run("guest")
            host.wait(timeout=120)
        finally:
            if host.poll() is None:
                host.kill()
                host.wait()
            reader.join(5)
            output = check("death", "".join(lines), host.returncode)
        return output

    def snapshot(stage):
        lines = run(stage).splitlines()
        return bytes.fromhex(next(line[8:] for line in lines if line.startswith("SANDBOX ")))

    if not (ROOT / "mods/base/modes/no_bull/mode.json").is_file():
        raise RuntimeError("N1 missing base:no_bull")
    before = snapshot("sandbox")
    run("isolation")
    if not same_sandbox(before, snapshot("compare")):
        raise RuntimeError("N2 Sandbox bytes changed")
    print("CHECK ok N2 all %d Sandbox bytes match" % len(before))

    def ids(output, tag):
        return [line.split()[1] for line in output.splitlines() if line.startswith(tag + " ")]

    death = with_guest()
    click = run("click")
    first = ids(death, "WORLD_ID")
    worlds = ids(click, "WORLD_ID")
    if len(first) != 1 or len(worlds) != 2 or len(set(first + worlds)) != 3:
        raise RuntimeError("N6 expected three different cities")
    if ids(click, "ARCHIVE_ID") != first or ids(click, "CLICK_ID") != worlds[:1]:
        raise RuntimeError("N6 wrong ended files")
    print("CHECK ok N6 fresh city after quit and after click")
    if ids(run("alive"), "WORLD_ID") != worlds[1:]:
        raise RuntimeError("N7 lost the living city")
    print("CHECK ok N7 same city, day and hour")
    if "CHECK FAIL" in death or "CHECK FAIL" in click:
        raise RuntimeError("A check failed")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, RuntimeError, StopIteration, subprocess.TimeoutExpired) as error:
        print(error)
        print("NO_BULL: FAIL")
        sys.exit(1)
    print("NO_BULL: PASS")
