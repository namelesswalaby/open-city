"""Run the two starts of tools/come_back.gd, or one host and two visits by the same guest."""
import argparse
import subprocess
import sys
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
        return subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)

    def read(process, until=""):
        clean = True
        for line in process.stdout:
            print(line, end="", flush=True)
            if "ERROR" in line or "Parse Error" in line:
                clean = False
            if until and line.startswith(until):
                return clean
        return not until and process.wait() == 0 and clean

    def run(step):
        with start(step) as process:
            return read(process)

    if not args.guest:
        return run("save") and run("load")
    with start("host") as host:
        ready = read(host, "OPENCITY START") and read(host, "HOSTING on port")
        left = ready and run("leave") and read(host, "RETURN guest left")
        returned = left and run("rejoin")
        return read(host) and returned


if __name__ == "__main__":
    passed = main()
    print("RETURN: " + ("PASS" if passed else "FAIL"))
    sys.exit(0 if passed else 1)
