"""A run that quits in its first seconds quits cleanly (iteration 118).

A window-only check started with no window (`-- --host --ui` with `--headless`) used to
abort on the way out: exit code 134 and a crash report on the screen. The cause was a
script function handed to the route-finder with each block's routes; a run that quit while
one was being worked out freed that function after the script engine had gone. This starts
that run several times and wants, each time: exit code 1, the one line saying why, and no
abort.

    python3 tools/quit_clean.py [--runs=5] [--port=24611]

The Godot program is $GODOT, or `godot` on the PATH. Do not run it while somebody plays
(CLAUDE.md, "Before starting the game"). Ends with `QUITCLEAN: PASS` or `QUITCLEAN: FAIL`.
"""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WANT = "UI: FAIL (started headless"
ABORTS = ("libc++abi", "terminating due to uncaught exception", "Abort trap", "SIGABRT", "CrashHandlerException")


def main() -> int:
    runs, port = 5, 24611
    for a in sys.argv[1:]:
        if a.startswith("--runs="):
            runs = int(a.split("=", 1)[1])
        elif a.startswith("--port="):
            port = int(a.split("=", 1)[1])
    godot = os.environ.get("GODOT", "godot")
    bad = 0
    for i in range(1, runs + 1):
        try:
            p = subprocess.run([godot, "--headless", "--path", ROOT, "--", "--port=%d" % port, "--host", "--ui"],
                               capture_output=True, text=True, timeout=120)
            code, out = p.returncode, p.stdout + p.stderr
        except subprocess.TimeoutExpired as e:
            code, out = "timeout", (e.stdout or b"").decode(errors="replace") if isinstance(e.stdout, bytes) else (e.stdout or "")
        said = [l for l in out.splitlines() if l.startswith("UI")]
        aborted = [l for l in out.splitlines() if any(x in l for x in ABORTS)]
        ok = code == 1 and len(said) == 1 and said[0].startswith(WANT) and not aborted
        if not ok:
            bad += 1
        print("QUITCLEAN run %d: exit %s, %d UI line(s)%s%s" % (i, code, len(said),
              "" if not aborted else ", ABORTED: " + aborted[0].strip(), "" if ok else "  <- wrong"))
    print("QUITCLEAN: %s (%d of %d runs quit cleanly with exit 1 and one line why)" % ("PASS" if bad == 0 else "FAIL", runs - bad, runs))
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
