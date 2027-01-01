"""Check a driver's return, or a guest driver returning beside the passenger."""
import argparse
import subprocess
import sys
import threading
import uuid


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--godot", default="godot")
    parser.add_argument("--port", type=int, default=24631)
    parser.add_argument("--guest", action="store_true")
    args = parser.parse_args()
    folder = "_return_" + uuid.uuid4().hex

    def start(step):
        guest = step in ("leave", "rejoin")
        command = [args.godot, "--headless", "--path", ".", "--", "--comeback",
                   "--join=127.0.0.1" if guest else "--host", "--port=%d" % args.port,
                   "--player-secret=" + ("return-guest" if guest else "return-host"),
                   "--world-folder=" + folder, "--return-check=" + step]
        process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        limit = threading.Timer(400, process.kill)
        limit.start()
        return process, limit

    def read(process, until=""):
        clean = True
        for line in process.stdout:
            print(line, end="", flush=True)
            if "ERROR" in line or (line.startswith("RETURN ") and ": FAIL" in line):
                clean = False
            if until and line.startswith(until):
                return clean
        return not until and process.wait() == 0 and clean

    def run(step):
        process, limit = start(step)
        try:
            return read(process)
        finally:
            limit.cancel()
            process.wait()
            process.stdout.close()

    if not args.guest:
        return run("save") and run("load")
    host, limit = start("host")
    try:
        ready = read(host, "OPENCITY START") and read(host, "HOSTING on port")
        left = ready and run("leave") and read(host, "RETURN guest left")
        returned = left and run("rejoin")
        return left and read(host) and returned
    finally:
        limit.cancel()
        if host.poll() is None:
            host.kill()
        host.wait()
        host.stdout.close()


if __name__ == "__main__":
    passed = main()
    print("RETURN: " + ("PASS" if passed else "FAIL"))
    sys.exit(0 if passed else 1)
