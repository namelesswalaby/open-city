#!/usr/bin/env python3
"""One game, one window (item 191): the game started as a player starts it opens one window
and no second copy of itself; a host and a guest joining it are one window each.

A guest's recording (Windows 133, fault 2) showed a second `Open City (DEBUG)` window come up
by itself twice. This starts the game WINDOWED, as a player does, and counts:
  - the processes of this folder's game that are running (by `ps`, and by the reports each
    copy writes through core/window_watch.gd, OC_WINDOW_WATCH);
  - each copy's windows: the windows Godot has open (DisplayServer) and the tree's windows
    shown as windows of their own (not drawn inside the game's);
  - the title the game sets (Godot itself adds " (DEBUG)" to the main window in a debug build,
    which Godot's editor program, the one players are given, always is: the game must never
    add it itself, and the report says which build it is).

Cases: "plain" (no switches) and "pair" (a host and a guest joining it), each watched 60 s from
when every copy started is drawing (up to 300 s for that: a host builds the city first).
--break=window (a window of its own) or --break=copy (a second copy started): the made faults,
run on "plain" only for 25 s; the check must FAIL on each.
--seconds=N shortens the cases. --port=N (default 24641). Ends with ONE_WINDOW: PASS or FAIL.

Whose copies count (item 201): only the processes this run started and their children, by
process id (`ps` with parent ids, followed down from each started copy, and kept once seen
even if a child outlives its parent). The slots' checkouts and the sweep's sit under the
project's folder, so a rule that went by `--path` counted a teammate's headless test as the
game's own and FAILed "3 copies ran at once" (Vera, checking Iteration 385).
--teammate starts a headless copy of a small project in `.test/wt_one_window_probe/` while
"plain" is watched (a teammate's test beside it): the check must still PASS; with
--rule=path (the old rule, kept only to show the difference) it must FAIL.
It will not start while a copy of Godot with a window is running (walaby may be playing):
then it says ONE_WINDOW: SKIP.
"""
import glob
import json
import os
import shutil
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAC_GODOT = "/Applications/Godot.app/Contents/MacOS/Godot"
GODOT = os.environ.get("OC_GODOT") or (MAC_GODOT if os.path.exists(MAC_GODOT) else shutil.which("godot") or "godot")
OUT = os.path.join(ROOT, ".test", "one_window")


def arg(name, default):
    for a in sys.argv[1:]:
        if a.startswith("--%s=" % name):
            return a.split("=", 1)[1]
    return default


def game_processes():
    """{pid: command} of every Godot-like process (the game's program, any copy)."""
    got = subprocess.run(["ps", "-axo", "pid=,command="], capture_output=True, text=True).stdout
    out = {}
    for line in got.splitlines():
        line = line.strip()
        pid, _, cmd = line.partition(" ")
        prog = cmd.split(" ")[0].lower()
        if prog.endswith("/godot") or "opencity" in os.path.basename(prog) or prog == "godot":
            out[int(pid)] = cmd
    return out


def ours(procs):
    """By the old rule (--rule=path only): any copy whose command names this folder, which
    takes in the slots' and the sweep's checkouts under it as well."""
    return {p: c for p, c in procs.items() if ("--path %s" % ROOT) in c or ("--path %s/" % ROOT) in c}


def parents():
    """{pid: parent pid} of every process."""
    got = subprocess.run(["ps", "-axo", "pid=,ppid="], capture_output=True, text=True).stdout
    out = {}
    for line in got.split("\n"):
        f = line.split()
        if len(f) == 2:
            out[int(f[0])] = int(f[1])
    return out


def family(roots, known):
    """The pids in `roots` and every process below them, added to `known` (kept once seen)."""
    up = parents()
    fam = set(known) | set(roots)
    grew = True
    while grew:
        grew = False
        for pid, ppid in up.items():
            if ppid in fam and pid not in fam:
                fam.add(pid)
                grew = True
    return fam


def counted(procs, roots, known, rule):
    """The game copies this run counts as its own: by default those it started and their
    children; with rule "path", the old rule by folder."""
    if rule == "path":
        return set(ours(procs))
    return set(procs) & family(roots, known)


def windowed_elsewhere(procs):
    """Copies with a window that are not this run's and not a teammate's test in its own slot's folder (.test/wt_*)."""
    return [p for p, c in procs.items() if "--headless" not in c and "--editor" not in c and " -e " not in c + " "
            and "/.test/wt_" not in c]


LONGEST = 300      # seconds to wait for every copy to draw its first frame (a host builds the city first)


def framing(base):
    """How many copies have drawn a frame (a report with "t" in it)."""
    n = 0
    for f in glob.glob(base + ".*.jsonl"):
        if any('"t":' in l for l in open(f)):
            n += 1
    return n


PROBE = os.path.join(ROOT, ".test", "wt_one_window_probe")


def start_teammate():
    """A headless copy of a small project of its own under .test/wt_*, as a slot's test is."""
    os.makedirs(PROBE, exist_ok=True)
    with open(os.path.join(PROBE, "project.godot"), "w") as f:
        f.write('config_version=5\n\n[application]\n\nconfig/name="one window probe"\nrun/main_scene="res://probe.tscn"\n')
    with open(os.path.join(PROBE, "probe.tscn"), "w") as f:
        f.write('[gd_scene format=3]\n\n[node name="Probe" type="Node"]\n')
    log = open(os.path.join(OUT, "teammate.log"), "w")
    return subprocess.Popen([GODOT, "--headless", "--path", PROBE + "/"], stdout=log, stderr=subprocess.STDOUT)


def run_case(name, starts, seconds, env_extra, rule="", teammate=False):
    """Starts each argument list windowed, waits, and returns the findings (list of faults)."""
    base = os.path.join(OUT, name)
    for f in glob.glob(base + "*"):
        os.remove(f)
    before = set(ours(game_processes())) if rule == "path" else set()
    started = []
    mate = None
    for i, extra in enumerate(starts):
        env = dict(os.environ, OC_WINDOW_WATCH=base, **env_extra)
        if i == 0:
            env["OC_WINDOW_WATCH_PICTURE"] = base + "_picture.png"
        log = open(base + "_%d.log" % i, "w")
        started.append(subprocess.Popen([GODOT, "--path", ROOT] + (["--"] + extra if extra else []),
                                        stdout=log, stderr=subprocess.STDOUT, env=env))
        time.sleep(2.0)
    roots = [p.pid for p in started]
    if teammate:
        mate = start_teammate()
        print("ONE_WINDOW %s: a teammate's headless copy started beside it (process %d)" % (name, mate.pid))
    most_procs = 0
    seen = set()
    known = set(roots)
    began = time.time()
    framed_at = None
    end = began + LONGEST
    while time.time() < end:
        procs = game_processes()
        known = family(roots, known)
        now = counted(procs, roots, known, rule) - before
        seen |= now
        most_procs = max(most_procs, len(now))
        if framed_at is None and framing(base) >= len(starts):
            framed_at = time.time()       # every copy started has drawn: from here, the time asked for
            end = framed_at + seconds
            print("ONE_WINDOW %s: every copy drawing after %.0f s" % (name, framed_at - began))
        time.sleep(1.0)
    if framed_at is None:
        print("ONE_WINDOW %s: not every copy was drawing after %d s" % (name, LONGEST))
    # What each copy said of itself.
    reports = {}
    for f in glob.glob(base + ".*.jsonl"):
        lines = [json.loads(l) for l in open(f) if l.strip()]
        if lines:
            reports[f.rsplit(".", 2)[1]] = lines
    # Stop what this run started (its own processes, by id; a made copy is this run's too).
    for p in started:
        if p.poll() is None:
            p.terminate()
    time.sleep(1.5)
    if mate is not None and mate.poll() is None:
        mate.terminate()
    for pid in set(game_processes()) & (family(roots, known) | seen):
        if pid in seen and (mate is None or pid != mate.pid):
            try:
                os.kill(pid, 15)
            except OSError:
                pass
    for p in started + ([mate] if mate else []):
        try:
            p.wait(10)
        except subprocess.TimeoutExpired:
            p.kill()
    faults = []
    want = len(starts)
    print("ONE_WINDOW %s: %d started, most running at once %d, reports from %d (%s)" % (
        name, want, most_procs, len(reports), ", ".join(sorted(reports))))
    if most_procs != want:
        faults.append("%s: %d copies of the game ran at once, %d were started" % (name, most_procs, want))
    if len(reports) != want:
        faults.append("%s: %d copies reported, %d were started" % (name, len(reports), want))
    for pid, lines in sorted(reports.items()):
        ticks = [l for l in lines if "t" in l]
        made = [l["made_copy"] for l in lines if "made_copy" in l]
        if made:
            print("ONE_WINDOW %s: process %s started a copy of the game (process %s)" % (name, pid, made[0]))
        if not ticks:
            faults.append("%s: process %s never drew a frame" % (name, pid))
            continue
        os_most = max(l["os_windows"] for l in ticks)
        own_most = max(l["own_windows"] for l in ticks)
        last = ticks[-1]
        print("ONE_WINDOW %s: process %s, %d s seen, windows open at most %d, shown as their own at most %d, title %r, %s build, editor program %s, display %s" % (
            name, pid, int(last["t"]), os_most, own_most, last["title"], "debug" if last["debug"] else "release", last["editor"], last["display"]))
        if os_most != 1:
            faults.append("%s: process %s had %d windows open" % (name, pid, os_most))
        if own_most != 0:
            faults.append("%s: process %s showed %d of its windows as windows of their own" % (name, pid, own_most))
        if "DEBUG" in last["title"]:
            faults.append("%s: process %s puts DEBUG in its own title" % (name, pid))
    return faults


def main():
    os.makedirs(OUT, exist_ok=True)
    procs = game_processes()
    others = windowed_elsewhere(procs)
    if others:
        print("ONE_WINDOW: a copy of Godot with a window is running (process %s): walaby may be playing, nothing started" % others[0])
        print("ONE_WINDOW: SKIP")
        return 0
    port = arg("port", "24641")
    made = arg("break", "")
    seconds = float(arg("seconds", "25" if made else "60"))
    faults = []
    rule = arg("rule", "")
    teammate = "--teammate" in sys.argv[1:]
    if made:
        faults += run_case("plain_break_" + made, [[]], seconds, {"OC_WINDOW_WATCH_BREAK": made}, rule, teammate)
    elif teammate:
        faults += run_case("plain_teammate", [[]], seconds, {}, rule, True)
    else:
        faults += run_case("plain", [[]], seconds, {})
        faults += run_case("pair", [["--host", "--port=%s" % port], ["--join=127.0.0.1", "--port=%s" % port]], seconds, {})
    for f in faults:
        print("ONE_WINDOW fault: " + f)
    print("ONE_WINDOW: %s%s" % ("FAIL" if faults else "PASS", " (made fault %s)" % made if made else ""))
    return 1 if faults else 0


if __name__ == "__main__":
    sys.exit(main())
