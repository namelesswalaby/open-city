#!/usr/bin/env python3
"""Is a copy of Godot (or the game's own build) running? Read-only: it lists, it never stops or changes
a process. For a session whose tools may not run Get-Process, Get-CimInstance or tasklist (Vera on the PC).

  python tools/godot_running.py           one line a copy, then a GODOT: line
  python tools/godot_running.py selftest  ends GODOTRUNNING: PASS|FAIL

Each copy is said as one of:
  editor     the editor (walaby's, most likely): does not stop a headless test
  test       started --headless: a teammate's test if its --path is not your folder, run yours beside it
  game       anything else, a copy with a window: walaby may be playing, start nothing
The last line is `GODOT: none running`, or `GODOT: N running (G with a window, T headless, E editor)`."""
import json, os, re, subprocess, sys


def kind(cmd):
    c = cmd or ""
    if re.search(r"(^|\s)(--editor|-e)(\s|$)", c):
        return "editor"
    if re.search(r"(^|\s)--headless(\s|$)", c):
        return "test"
    return "game"


def path_of(cmd):
    m = re.search(r'--path[ =]("([^"]+)"|(\S+))', cmd or "")
    return (m.group(2) or m.group(3)) if m else ""


def listing():
    """[(pid, command line)] of every Godot or OpenCity process on this machine."""
    if os.name == "nt":
        ps = ("Get-CimInstance Win32_Process -Filter \"Name like 'godot%' or Name like 'OpenCity%'\" | "
              "Select-Object ProcessId,CommandLine | ConvertTo-Json -Compress")
        out = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", ps],
                             capture_output=True, text=True, timeout=60).stdout.strip()
        if not out:
            return []
        d = json.loads(out)
        d = d if isinstance(d, list) else [d]
        return [(int(p["ProcessId"]), p.get("CommandLine") or "") for p in d]
    out = subprocess.run(["ps", "-axo", "pid=,command="], capture_output=True, text=True, timeout=60).stdout
    rows = []
    for line in out.splitlines():
        pid, _, cmd = line.strip().partition(" ")
        exe = cmd.split(" --", 1)[0].lower()
        if ("godot" in exe or "opencity" in exe) and "godot_running.py" not in cmd:
            rows.append((int(pid), cmd))
    return rows


def report(rows, here):
    lines, n = [], {"game": 0, "test": 0, "editor": 0}
    for pid, cmd in rows:
        k = kind(cmd)
        n[k] += 1
        p = path_of(cmd)
        where = ""
        if k == "test":
            mine = p and os.path.normcase(os.path.abspath(p)) == os.path.normcase(os.path.abspath(here))
            where = " (your folder)" if mine else " (another folder: a teammate's test)" if p else ""
        lines.append("%-6s pid %d%s: %s" % (k, pid, where, cmd[:300]))
    if not rows:
        lines.append("GODOT: none running")
    else:
        lines.append("GODOT: %d running (%d with a window, %d headless, %d editor)" % (len(rows), n["game"], n["test"], n["editor"]))
    return lines


def selftest():
    bad = []
    def check(name, ok):
        if not ok:
            bad.append(name)
    check("the editor", kind('"G:\\x\\godot.windows.opt.tools.64.exe" --path G:/open-city --editor') == "editor")
    check("the editor by -e", kind("godot -e --path .") == "editor")
    check("a headless test", kind("godot --headless --path G:/oc2 -- --host --dump=8") == "test")
    check("a game with a window", kind("godot --path G:/open-city") == "game" and kind("OpenCity.exe") == "game")
    check("a --path in quotes", path_of('godot --headless --path "G:/open city/x" -- --host') == "G:/open city/x")
    check("a --path=", path_of("godot --path=G:/oc --headless") == "G:/oc")
    check("nothing running is said", report([], ".")[-1] == "GODOT: none running")
    r = report([(1, "godot --headless --path /elsewhere"), (2, "godot --path ."), (3, "godot --editor --path .")], ".")
    check("the counts", r[-1] == "GODOT: 3 running (1 with a window, 1 headless, 1 editor)")
    check("a teammate's test is named", "teammate" in r[0])
    check("the listing runs here", isinstance(listing(), list))
    src = open(os.path.abspath(__file__), encoding="utf-8").read().split("\ndef selftest")[0]   # the code, not this check
    check("it can stop nothing", not re.search(r"Stop-Process|taskkill|os\.kill|\.terminate\(|\.kill\(|Invoke-", src))
    print("GODOTRUNNING: " + ("PASS" if not bad else "FAIL: " + "; ".join(bad)))
    return 0 if not bad else 1


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "selftest":
        sys.exit(selftest())
    print("\n".join(report(listing(), os.getcwd())))
