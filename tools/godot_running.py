#!/usr/bin/env python3
"""Is a copy of Godot (or the game's own build) running? Read-only: it lists, it never stops or changes
a process. For a session whose tools may not run Get-Process, Get-CimInstance or tasklist (Vera on the PC).

  python tools/godot_running.py           one line a copy, then a GODOT: line
  python tools/godot_running.py selftest  ends GODOTRUNNING: PASS|FAIL
  python tools/godot_running.py beat [PID]   one line for a heartbeat (NOW.md item 29): how many copies of the
                                          game have a window, and whose: "[windows: none]", "[windows: 1 this
                                          slot's test, 1 walaby's]", "[windows: ?]" when it cannot look. PID: the
                                          watcher's session; a copy started under it is "this slot's test"
  python tools/godot_running.py gate [--wait=S]   item 200: may this session open a game window? "WINDOW: free"
                                          (exit 0), or "WINDOW: refused ..." (exit 3) while any window it did not
                                          start is open; --wait looks again every 10 s for up to S seconds.
                                          tools/window_guard.py asks it before every windowed Godot run

Whose a window is, from who started it (its parent, their parent, ...): under PID, this slot's test; under
a Claude session, a watcher or one of our checks (tools/check_*, tools/sweep*), another slot's test;
anything else (the editor's Run button, OpenCity.exe, a launcher) is walaby's.

Each copy is said as one of:
  editor     the editor (walaby's, most likely): does not stop a headless test
  test       started --headless: a teammate's test if its --path is not your folder, run yours beside it
  game       anything else, a copy with a window: walaby may be playing, start nothing
The last line is `GODOT: none running`, or `GODOT: N running (G with a window, T headless, E editor)`."""
import json, os, re, subprocess, sys


def kind(cmd):
    c = cmd or ""
    if os.environ.get("OC_GODOTRUNNING_BREAK") == "1":   # P100: the editor is not told apart (the selftest must go red)
        c = c.replace("--editor", "").replace(" -e", "")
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


TESTER = re.compile(r"(?i)claude|watch\.ps1|watch\.sh|watch_pc\.cmd|tools[\\/](check_|sweep)")


def table():
    """{pid: {ppid, name, cmd, made}} of every process on this machine (made: when it started, comparable only
    with each other; 0 where unknown), for whose()."""
    if os.name == "nt":
        ps = ("Get-CimInstance Win32_Process | Select-Object ProcessId,ParentProcessId,Name,CommandLine,"
              "@{n='Made';e={if ($_.CreationDate) { $_.CreationDate.Ticks } else { 0 }}} | ConvertTo-Json -Compress")
        out = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", ps],
                             capture_output=True, text=True, timeout=60, encoding="utf-8", errors="replace").stdout.strip()
        d = json.loads(out) if out else []
        d = d if isinstance(d, list) else [d]
        return {int(p["ProcessId"]): {"ppid": int(p.get("ParentProcessId") or 0), "name": p.get("Name") or "",
                                      "cmd": p.get("CommandLine") or "", "made": int(p.get("Made") or 0)} for p in d}
    out = subprocess.run(["ps", "-axo", "pid=,ppid=,command="], capture_output=True, text=True, timeout=60).stdout
    t = {}
    for line in out.splitlines():
        bits = line.split(None, 2)
        if len(bits) >= 2 and bits[0].isdigit() and bits[1].isdigit():
            cmd = bits[2] if len(bits) > 2 else ""
            t[int(bits[0])] = {"ppid": int(bits[1]), "name": os.path.basename(cmd.split(" ")[0]), "cmd": cmd, "made": 0}
    return t


def whose(pid, procs, session=0):
    """"mine" (started under the session PID), "test" (under a Claude session, a watcher or a check of ours),
    or "walaby" (anything else). A parent that started after its child is a reused number: the chain ends there."""
    seen, me = set(), procs.get(pid)
    while me and pid not in seen and len(seen) < 64:
        seen.add(pid)
        par = me["ppid"]
        up = procs.get(par)
        if not up or par == pid or (up["made"] and me["made"] and up["made"] > me["made"]):
            break
        if session and par == session:
            return "mine"
        if TESTER.search(up["name"] + " " + up["cmd"]):
            return "test"
        pid, me = par, up
    return "walaby"


def windows(procs, session=0):
    """{mine, test, walaby}: how many copies of the game with a window each started (the editor and headless
    copies are not counted)."""
    n = {"mine": 0, "test": 0, "walaby": 0}
    for pid, p in procs.items():
        exe = (p["name"] or "").lower()
        if (exe.startswith("godot") or exe.startswith("opencity")) and kind(p["cmd"]) == "game":
            n[whose(pid, procs, session)] += 1
    return n


def session_of(procs, pid):
    """The Claude session (or watcher) a process runs under: its nearest ancestor that is one, else 0. A window
    under it is that session's own; any other window is not (item 200)."""
    seen, me = set(), procs.get(pid)
    while me and pid not in seen and len(seen) < 64:
        seen.add(pid)
        par = me["ppid"]
        up = procs.get(par)
        if not up or par == pid or (up["made"] and me["made"] and up["made"] > me["made"]):
            return 0
        if re.search(r"(?i)claude", up["name"] + " " + up["cmd"]):
            return par
        pid, me = par, up
    return 0


def foreign_windows(procs, me):
    """[(pid, whose)] of every copy of the game with a window that the process `me` did not start through its
    own session: walaby's game, a hosted game, another slot's test, or one whose parent is gone (counted as
    not ours, the safe side)."""
    session = session_of(procs, me)
    out = []
    for pid, p in procs.items():
        exe = (p["name"] or "").lower()
        if (exe.startswith("godot") or exe.startswith("opencity")) and kind(p["cmd"]) == "game":
            w = whose(pid, procs, session) if session else "walaby"
            if w != "mine":
                out.append((pid, w))
    return out


def live_table():
    """The process table, or a fixture's (OC_WINDOW_TABLE: a JSON file {pid: {ppid, name, cmd, made}}, with
    OC_WINDOW_SELF the pid that stands for the caller): for tools/check_window_guard.py only."""
    fx = os.environ.get("OC_WINDOW_TABLE")
    if fx:
        d = json.load(open(fx, encoding="utf-8"))
        return {int(k): v for k, v in d.items()}, int(os.environ.get("OC_WINDOW_SELF") or 0)
    return table(), os.getpid()


def gate_line(found):
    if not found:
        return "WINDOW: free (no game window open that is not this session's own)"
    n = {"walaby": 0, "test": 0}
    for _, w in found:
        n[w] = n.get(w, 0) + 1
    bits = (["%d walaby's or a hosted game" % n["walaby"]] if n["walaby"] else []) + (["%d another slot's test" % n["test"]] if n["test"] else [])
    return "WINDOW: refused (%s open, pid %s): run it --headless, or wait for it to close" % (", ".join(bits), " ".join(str(p) for p, _ in found))


def gate(wait=0):
    """Item 200: may this session open a game window? 0 and 'WINDOW: free', or 3 and 'WINDOW: refused ...'.
    With wait, it looks every 10 s for up to that many seconds before it refuses."""
    import time
    t0 = time.time()
    while True:
        try:
            procs, me = live_table()
            found = foreign_windows(procs, me)
        except Exception as e:
            print("WINDOW: refused (cannot look at the windows: %s)" % e)
            return 3
        if not found or time.time() - t0 >= wait:
            print(gate_line(found))
            return 0 if not found else 3
        time.sleep(10)


def beat_line(n):
    if n is None:
        return "[windows: ?]"
    words = [("%d this slot's test" % n["mine"]) if n["mine"] else "", ("%d another slot's test" % n["test"]) if n["test"] else "",
             ("%d walaby's" % n["walaby"]) if n["walaby"] else ""]
    words = [w for w in words if w]
    return "[windows: %s]" % (", ".join(words) if words else "none")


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
    # item 29: whose a window is, from made process tables
    P = lambda ppid, name, cmd, made=10: {"ppid": ppid, "name": name, "cmd": cmd, "made": made}
    gw = "godot.windows.opt.tools.64.exe"
    procs = {1: P(0, "explorer.exe", "explorer", 1),
             2: P(1, gw, gw + " --path G:/open-city --editor", 2),
             3: P(2, gw, gw + " --path G:/open-city --remote-debug tcp://127.0.0.1:6007", 3),   # the editor's Run button
             10: P(1, "cmd.exe", 'cmd /c ""C:/x/claude.cmd" -p --model opus"', 4),            # slot 1's session
             11: P(10, "bash.exe", "bash -c x", 5),
             12: P(11, gw, gw + " --path . -- --host --port=24601", 6),                       # its windowed check
             13: P(11, gw, gw + " --headless --path . -- --host --dump=8", 6),                 # headless: not counted
             20: P(1, "cmd.exe", 'cmd /c ""C:/x/claude.cmd" -p"', 4),                          # slot 2's session
             21: P(20, gw, gw + " --path G:/open-city/.test/wt_pc2 -- --port=24611", 7),
             30: P(1, "OpenCity.exe", "OpenCity.exe", 8),                                     # his build
             40: P(99, gw, gw + " --path G:/x", 9),                                          # parent gone: his
             50: P(51, "python.exe", "python tools/check_watch_beat.py --window", 3),
             51: P(1, "powershell.exe", "powershell", 2),
             52: P(50, gw, gw + " --path . --quit-after 600", 4),                              # one of our checks
             60: P(61, gw, gw + " --path .", 5), 61: P(1, "claude.exe", "claude", 9)}          # a reused number: his
    check("the editor's Run button is walaby's", whose(3, procs, 20) == "walaby")
    check("a window under this slot's session is this slot's test", whose(21, procs, 20) == "mine")
    check("a window under another session is another slot's test", whose(12, procs, 20) == "test")
    check("his build is his", whose(30, procs, 20) == "walaby" and whose(40, procs, 20) == "walaby")
    check("a window one of our checks opened is a test", whose(52, procs, 20) == "test")
    check("a parent younger than its child is a reused number, not a session", whose(60, procs, 20) == "walaby")
    w = windows(procs, 20)
    check("the counts: the editor and a headless copy are not windows", w == {"mine": 1, "test": 2, "walaby": 4})
    check("the beat line", beat_line(w) == "[windows: 1 this slot's test, 2 another slot's test, 4 walaby's]"
          and beat_line({"mine": 0, "test": 0, "walaby": 0}) == "[windows: none]" and beat_line(None) == "[windows: ?]")
    check("the table runs here", isinstance(table(), dict))
    src = open(os.path.abspath(__file__), encoding="utf-8").read().split("\ndef selftest")[0]   # the code, not this check
    check("it can stop nothing", not re.search(r"Stop-Process|taskkill|os\.kill|\.terminate\(|\.kill\(|Invoke-", src))
    print("GODOTRUNNING: " + ("PASS" if not bad else "FAIL: " + "; ".join(bad)))
    return 0 if not bad else 1


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "selftest":
        sys.exit(selftest())
    if len(sys.argv) > 1 and sys.argv[1] == "gate":
        w = [a for a in sys.argv[2:] if a.startswith("--wait=")]
        sys.exit(gate(int(w[-1].split("=", 1)[1]) if w else 0))
    if len(sys.argv) > 1 and sys.argv[1] == "beat":
        try:
            n = windows(table(), int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2].isdigit() else 0)
        except Exception:
            n = None
        print(beat_line(n))
        sys.exit(0)
    print("\n".join(report(listing(), os.getcwd())))
