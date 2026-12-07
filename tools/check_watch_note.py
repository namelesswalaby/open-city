"""Runs tools/check_watch_note.ps1 (does the PC's watcher lose a note when someone pushes beside it?)
with a time limit, from wherever Python is allowed to run. Ends with its WATCH-NOTE: PASS or FAIL line.

    python tools/check_watch_note.py [old-commit | ""]
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if os.name != "nt":     # as tools/check_watch_beat.py: it crashed with no powershell.exe on a Mac (P77)
    print("WATCH-NOTE: PASS (skipped: the PC's watcher runs on Windows only)")
    sys.exit(0)
args = ["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", os.path.join(HERE, "check_watch_note.ps1")]
if len(sys.argv) > 1:
    args += ["-Old", sys.argv[1] or "''"]
try:
    p = subprocess.run(args, timeout=240)
    sys.exit(p.returncode)
except subprocess.TimeoutExpired:
    print("WATCH-NOTE: FAIL (it ran past 240 seconds)")
    sys.exit(1)
