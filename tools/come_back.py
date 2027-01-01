"""Check a driver's return, or a guest driver returning beside the passenger."""
import argparse
from contextlib import nullcontext
import subprocess
import sys
import threading
import time
import uuid


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--godot", default="godot")
    parser.add_argument("--port", type=int, default=24631)
    parser.add_argument("--guest", action="store_true")
    parser.add_argument("--log-prefix", help="also write each start to PREFIX-STEP.log")
    args = parser.parse_args()
    folder = "_return_" + uuid.uuid4().hex

    def start(step):
        guest = step in ("leave", "rejoin")
        command = [args.godot, "--headless", "--audio-driver", "Dummy", "--path", ".", "--",
                   "--map=base:region", "--comeback",
                   "--join=127.0.0.1" if guest else "--host", "--port=%d" % args.port,
                   "--player-secret=" + ("return-guest" if guest else "return-host"),
                   "--world-folder=" + folder, "--return-check=" + step]
        process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        limit = threading.Timer(640, process.kill)
        limit.start()
        return process, limit

    def read(process, step, until=""):
        clean = True
        log = open(args.log_prefix + "-" + step + ".log", "a") if args.log_prefix else nullcontext()
        with log as output:
            for line in process.stdout:
                if output:
                    output.write(line)
                    output.flush()
                print(line, end="", flush=True)
                if "Parse Error" in line:
                    process.kill()
                    return False
                if "ERROR" in line or (line.startswith("RETURN ") and ": FAIL" in line):
                    clean = False
                if until and line.startswith(until):
                    return clean
        return not until and process.wait() == 0 and clean

    def run(step):
        process, limit = start(step)
        try:
            return read(process, step)
        finally:
            limit.cancel()
            print(step, "exit", process.wait(), flush=True)
            process.stdout.close()

    if not args.guest:
        return run("save") and run("load")
    host, limit = start("host")
    try:
        time.sleep(8)
        ready = read(host, "host", "HOSTING on port")
        left = ready and run("leave") and read(host, "host", "RETURN guest left")
        returned = left and run("rejoin")
        return left and read(host, "host") and returned
    finally:
        limit.cancel()
        if host.poll() is None:
            host.kill()
        print("host exit", host.wait(), flush=True)
        host.stdout.close()


if __name__ == "__main__":
    passed = main()
    print("RETURN: " + ("PASS" if passed else "FAIL"))
    sys.exit(0 if passed else 1)
