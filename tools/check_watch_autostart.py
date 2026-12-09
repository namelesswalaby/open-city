#!/usr/bin/env python3
"""The PC's watcher starts by itself at sign-in (item 344): `tools/watch_autostart.ps1 -Check` describes the
Startup shortcuts it would write (slots 1 and 2) without writing them, and checks each: cmd.exe and the
starter `tools/watch_pc.cmd` exist, it runs from the project's root, passes the slot on, is minimized and
lies in the Startup folder; and that watch_pc.cmd still starts tools/watch.ps1 minimized.

    python3 tools/check_watch_autostart.py            # WATCH_AUTOSTART: PASS or FAIL
    python3 tools/check_watch_autostart.py --break    # points it at a starter that is not there: must FAIL

Only on Windows (the shortcut and the Startup folder are Windows'): elsewhere it passes, skipped.
"""
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main(argv):
    if os.name != "nt":
        print("WATCH_AUTOSTART: PASS (skipped: not Windows)")
        return 0
    ps = shutil.which("powershell") or shutil.which("pwsh")
    if not ps:
        print("WATCH_AUTOSTART: FAIL no PowerShell found")
        return 1
    env = dict(os.environ)
    if "--break" in argv:
        env["OC_AUTOSTART_BREAK"] = "1"
    try:
        r = subprocess.run([ps, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
                            os.path.join(ROOT, "tools", "watch_autostart.ps1"), "-Check"],
                           capture_output=True, text=True, timeout=60, env=env, cwd=ROOT)
    except subprocess.TimeoutExpired:
        print("WATCH_AUTOSTART: FAIL the -Check run took over 60 s")
        return 1
    out = (r.stdout + r.stderr).strip()
    print(out)
    ok = r.returncode == 0 and any(l.startswith("WATCH_AUTOSTART: PASS") for l in out.splitlines())
    if not ok and "WATCH_AUTOSTART: FAIL" not in out:
        print("WATCH_AUTOSTART: FAIL (exit %d)" % r.returncode)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
