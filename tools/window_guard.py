#!/usr/bin/env python3
"""Item 200: no session opens a game window while a window that is not its own is open.

walaby, 2026-12-07 15:15: "the PC is doing that midair car test again". A session's windowed test opened on
his screen while he played (and twice at Godot's splash during a guest's recorded first play, 13:12 and
13:18). Asking sessions to look first was hope; this is the rule. tools/watch.ps1 gives every session it
starts this as a PreToolUse hook (claude --settings): before a Bash or PowerShell call runs, the hook reads
the command, and if it starts Godot (or the game's build) with a window, it asks
`tools/godot_running.py gate`. While any game window the session did not start is open (walaby's game, a
hosted game, another slot's test, or one whose parent is gone), the call is refused, and the session is told
to run it --headless, or to wait (`python tools/godot_running.py gate --wait=300`) and try again.

  python tools/window_guard.py          the hook: reads Claude Code's PreToolUse JSON on standard input
  python tools/window_guard.py windowed "<command>"   says whether a command opens a game window (for the check)

A headless run, the editor's own --version or --help, and any command that does not start Godot pass at
once without looking at the processes. OC_WINDOW_GUARD_BREAK=1 lets everything through (the check's --break).
It stops nothing: it only says no to a call before it runs."""
import json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))

# a token that starts Godot or the game: an explicit godot*.exe / OpenCity*.exe, a bare godot, or the
# variables the brief and CLAUDE.local.md name it by ($G, $GODOT, $OC_GODOT, $env:OC_GODOT, $gd)
LAUNCH = re.compile(r"""(?ix)
    (godot[\w.\-]*\.exe | opencity[\w.\-]*\.exe | \$\{?(?:G|GODOT|OC_GODOT|env:OC_GODOT|gd)\b\}?)
  | (?:^|[\s;&|(`'"]) (?:godot|godot4)(?=\s|$)
""")
QUIET = re.compile(r"(?i)(^|\s)(--headless|--version|--help|-h)(\s|$|[\"'])")
# a shell command that only reads or names a file: grep godot.windows...exe is not a launch
READER = re.compile(r"(?i)^\s*(grep|rg|ls|cat|head|tail|echo|sed|awk|wc|find|which|where|git|Get-Content|Select-String|Test-Path|Get-ChildItem|python3?\s+tools/godot_running\.py)\b")


def windowed(command):
    """True when the command starts a copy of Godot or the game that is not --headless."""
    for seg in re.split(r"&&|\|\||[;\n|]|(?<![>&])&(?![>&])", command or ""):
        if not LAUNCH.search(seg) or READER.search(seg):
            continue
        if not QUIET.search(seg):
            return True
    return False


def deny(why):
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                             "permissionDecisionReason": why}}))


def main():
    try:
        ev = json.loads(sys.stdin.read() or "{}")
    except Exception:
        return 0
    if ev.get("tool_name") not in ("Bash", "PowerShell"):
        return 0
    cmd = (ev.get("tool_input") or {}).get("command") or ""
    if os.environ.get("OC_WINDOW_GUARD_BREAK") or not windowed(cmd):
        return 0
    r = subprocess.run([sys.executable, os.path.join(HERE, "godot_running.py"), "gate"], capture_output=True,
                       text=True, timeout=90)
    line = (r.stdout.strip().splitlines() or ["WINDOW: refused (the gate said nothing)"])[-1]
    if r.returncode != 0:
        deny("Refused by tools/window_guard.py (item 200): this starts Godot with a window, and " + line +
             ". A game window that is not this session's own is open (walaby may be playing or hosting). "
             "Run the same thing --headless, or wait with `python tools/godot_running.py gate --wait=300` "
             "and try again; if it stays refused, log the windowed run as owed and say so in your report.")
    return 0


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "windowed":
        print("WINDOWED" if windowed(sys.argv[2]) else "NOT WINDOWED")
        sys.exit(0)
    sys.exit(main())
