#!/usr/bin/env python3
"""Item 200's check: a session cannot open a game window while a window that is not its own is open.

It runs the real hook (tools/window_guard.py) as Claude Code would, with PreToolUse JSON on standard input,
against made process tables (OC_WINDOW_TABLE, OC_WINDOW_SELF: no game is started, nothing is stopped):
  W1  walaby's game open (no Claude session above it): a windowed run is refused
  W2  another slot's test window open: refused
  W3  an orphaned window (its parent gone): refused, the safe side
  W4  only this session's own window open: allowed
  W5  no window open: allowed
  W6  walaby's game open, the same run --headless: allowed
  W7  which commands open a window ($G, godot*.exe, & '...godot...exe', timeout; not grep, not --headless)
  W8  tools/watch.ps1 hands every session the hook (--settings with window_guard.py) and says so in the brief
  W9  the live process table here: the gate answers (free or refused), the hook gives valid output
Ends WINDOWGUARD: PASS or FAIL. --broken (sweep.json's break) runs the hook with OC_WINDOW_GUARD_BREAK=1, which
turns it off: W1-W3 fail."""
import json, os, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GUARD = os.path.join(ROOT, "tools", "window_guard.py")
GW = "godot.windows.opt.tools.64.exe"
WIN_RUN = '"$G" --path . -- --host --port=24601 --shots'
bad = []


def P(ppid, name, cmd, made=10):
    return {"ppid": ppid, "name": name, "cmd": cmd, "made": made}


BASE = {1: P(0, "explorer.exe", "explorer", 1),
        10: P(1, "cmd.exe", 'cmd /c ""C:/x/claude.cmd" -p --model opus"', 2),     # this session
        11: P(10, "claude.exe", "claude -p", 3),
        12: P(11, "bash.exe", "bash -c x", 4),
        100: P(12, "python.exe", "python tools/window_guard.py", 9),              # the hook itself
        20: P(1, "cmd.exe", 'cmd /c ""C:/x/claude.cmd" -p"', 2),                  # slot 2's session
        21: P(20, "bash.exe", "bash -c y", 3),
        2: P(1, GW, GW + " --path G:/oc --editor", 2)}                           # the editor: not a window here


def hook(command, extra, tool="Bash"):
    procs = dict(BASE)
    procs.update(extra)
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
        json.dump({str(k): v for k, v in procs.items()}, f)
    env = dict(os.environ, OC_WINDOW_TABLE=f.name, OC_WINDOW_SELF="100")
    if "--broken" in sys.argv:
        env["OC_WINDOW_GUARD_BREAK"] = "1"
    ev = {"tool_name": tool, "tool_input": {"command": command}, "hook_event_name": "PreToolUse"}
    r = subprocess.run([sys.executable, GUARD], input=json.dumps(ev), capture_output=True, text=True, env=env, timeout=120)
    os.unlink(f.name)
    out = r.stdout.strip()
    d = json.loads(out) if out else {}
    dec = (d.get("hookSpecificOutput") or {}).get("permissionDecision", "allow")
    return dec, (d.get("hookSpecificOutput") or {}).get("permissionDecisionReason", ""), r.returncode


def check(name, ok, said=""):
    print("  %s %s%s" % ("ok  " if ok else "FAIL", name, ("  (" + said[:200] + ")") if said and not ok else ""))
    if not ok:
        bad.append(name.split(" ")[0])


his = {30: P(1, GW, GW + " --path G:/oc --remote-debug tcp://127.0.0.1:6007", 5)}
dec, why, rc = hook(WIN_RUN, his)
check("W1 walaby's game open: a windowed run is refused", dec == "deny" and "walaby" in why and rc == 0, dec + " " + why)
check("W1 the refusal says what to do (--headless, or wait)", "--headless" in why and "--wait" in why, why)
dec, _, _ = hook(WIN_RUN, his, tool="PowerShell")
check("W1 through PowerShell too", dec == "deny", dec)
dec, why, _ = hook(WIN_RUN, {22: P(21, GW, GW + " --path G:/oc/.test/wt_pc2 -- --port=24611", 5)})
check("W2 another slot's test window open: refused", dec == "deny" and "another slot" in why, dec + " " + why)
dec, why, _ = hook(WIN_RUN, {40: P(999, GW, GW + " --path .", 5)})
check("W3 an orphaned window: refused", dec == "deny", dec + " " + why)
dec, why, _ = hook(WIN_RUN, {13: P(12, GW, GW + " --path . -- --port=24601", 6)})
check("W4 only this session's own window: allowed", dec == "allow", dec + " " + why)
dec, why, _ = hook(WIN_RUN, {})
check("W5 no window open: allowed", dec == "allow", dec + " " + why)
dec, why, _ = hook('"$G" --headless --path . -- --host --port=24601 --dump=8', his)
check("W6 walaby's game open, the run --headless: allowed", dec == "allow", dec + " " + why)

sys.path.insert(0, os.path.join(ROOT, "tools"))
import window_guard as wg  # noqa: E402
cases = [('cd /g/open-city && "$G" --path . -- --host', True),
         ('timeout 300 "$G" --path . -- --host --carnight --carnight-shots > x.log 2>&1', True),
         ("& 'G:\\Steam\\steamapps\\common\\Godot Engine\\godot.windows.opt.tools.64.exe' --path . -- --host", True),
         ('"$G" --path . --import', True),
         ('"$G" --headless --path . -- --host --dump=8 2>&1 | grep -c DUMP', False),
         ('grep -n godot.windows.opt.tools.64.exe CLAUDE.local.md', False),
         ('python tools/godot_running.py', False),
         ('"$G" --version', False),
         ('git status && "$G" --headless --path . -- --host ; "$G" --path . -- --host --shots', True),
         ('ls .test/godot_official', False)]
wrong = [c for c, want in cases if wg.windowed(c) != want]
check("W7 which commands open a window (%d cases)" % len(cases), not wrong, "; ".join(wrong))

src = open(os.path.join(ROOT, "tools", "watch.ps1"), encoding="utf-8").read()
check("W8 watch.ps1 hands every session the hook", "--settings" in src and "window_guard.py" in src
      and '"PreToolUse"' in src and "Bash|PowerShell" in src)
check("W8 the brief says it", "WINDOW: refused" in src and "--headless" in src)

r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "godot_running.py"), "gate"], capture_output=True, text=True, timeout=120)
line = (r.stdout.strip().splitlines() or [""])[-1]
check("W9 the gate answers here: " + line[:90], (r.returncode, line[:13]) in ((0, "WINDOW: free "), (3, "WINDOW: refus")), r.stdout + r.stderr)
r = subprocess.run([sys.executable, GUARD], input=json.dumps({"tool_name": "Bash", "tool_input": {"command": WIN_RUN}}),
                   capture_output=True, text=True, timeout=120)
out = r.stdout.strip()
check("W9 the hook runs on the live table", r.returncode == 0 and (not out or json.loads(out).get("hookSpecificOutput")), out + r.stderr)

print("WINDOWGUARD: " + ("PASS" if not bad else "FAIL (" + ", ".join(sorted(set(bad))) + ")"))
sys.exit(0 if not bad else 1)
