"""Does tools/watch.ps1 say it is alive, and say when it stops? (NOW.md queue item 8, Windows 33)

Runs `watch.ps1 -DryRun -Fixture <now.md>` on fixtures, with a state folder of its own
(OC_WATCH_DIR), a heartbeat every second (OC_WATCH_BEAT=1) and, for a queue session, a stand-in for
claude (OC_WATCH_SIMULATE) that ends at once or sleeps past a 3-second limit
(OC_WATCH_LIMIT_SECONDS). Each case wants some lines in what the dry run says and not others.
A dry run never pushes: it says what it would push ("WATCH: DRY: heartbeat:") or post ("would post").
Ends WATCHBEAT: PASS or WATCHBEAT: FAIL. Windows only (it runs the PC's watcher).

  python tools/check_watch_beat.py
  python tools/check_watch_beat.py --show      print every case's output
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WATCH = os.path.join(ROOT, "tools", "watch.ps1")
ITEM = "8. [bea] **a job**"
POST = r"DRY: would post under ## Back to Claudia: - \d{4}-\d\d-\d\d \d\d:\d\d · the PC \(Claude\) watcher · \[ask\] "
SHOW = "--show" in sys.argv


def now_md(hand, item):
    return ("# Who is doing what, now\n\n## In hand\n\n%s\n\n## Queue for the Mac (Claudia), in order\n\n"
            "## Queue for the PC (Claude), in order\n\n%s\n\n## Back to Claudia\n\n## Back to Claude\n\n## Waiting\n") % (hand, item)


class Run:
    def __init__(self):
        self.tmp = tempfile.mkdtemp(prefix="oc_watchbeat_")
        self.bad, self.n = [], 0
        self.fresh()

    def fresh(self):                     # a new state folder: no tries, no state, no alerts said
        self.state = os.path.join(self.tmp, "state%d" % self.n)
        os.makedirs(self.state, exist_ok=True)

    def case(self, name, hand, item, sim, want, unwanted=(), claude=None):
        self.n += 1
        fx = os.path.join(self.tmp, "now.md")
        with open(fx, "w", encoding="utf-8", newline="\n") as f:
            f.write(now_md(hand, item))
        st = os.path.join(self.tmp, "status.md")       # no budget figure in it: the gate lets the item go
        with open(st, "w", encoding="utf-8") as f:
            f.write("# Status\n")
        env = dict(os.environ, OC_WATCH_DIR=self.state, OC_WATCH_BEAT="1", OC_WATCH_RETRY_WAIT="0",
                   OC_WATCH_LIMIT_SECONDS="3", OC_WATCH_SIMULATE=sim, OC_MANAGE_STATUS=st)
        env.pop("OC_CLAUDE", None)
        for k in ("OC_SLOT", "OC_MACHINE"):     # the cases are the first slot's: a check run from slot 2's session inherits OC_SLOT=2
            env.pop(k, None)
        if claude:
            env["OC_CLAUDE"] = claude
        try:
            p = subprocess.run(["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", WATCH,
                                "-DryRun", "-Fixture", fx], env=env, cwd=ROOT, capture_output=True, timeout=120)
            out = (p.stdout + p.stderr).decode("utf-8", "replace")
        except subprocess.TimeoutExpired:
            out = "(timed out after 120 s)"
        miss = [w for w in want if not re.search(w, out)]
        extra = [u for u in unwanted if re.search(u, out)]
        if SHOW:
            print(out)
        if not miss and not extra:
            said = [l for l in out.splitlines() if re.search(r"DRY: (heartbeat|would post)", l)]
            print("CHECK %s: ok (%s)" % (name, said[-1].strip() if said else ""))
        else:
            print("CHECK FAIL %s: missing %s unwanted %s\n%s" % (name, miss, extra, out))
            self.bad.append(name)


def window_case(r):
    """--window (NOW.md item 29): open the game in a small window, as a builder's check does, and want a beat sent
    while it is open to say so ("[windows: 1 another slot's test]": this check is not the stand-in session), then
    close it by its own process id. Started only when no copy of the game has a window (walaby may be playing)."""
    gr = [sys.executable, os.path.join(ROOT, "tools", "godot_running.py"), "beat"]
    seen = subprocess.run(gr, capture_output=True, text=True, timeout=90).stdout.strip()
    if seen != "[windows: none]":
        print("CHECK window: skipped (%s: a window is open already, so nothing is started)" % seen)
        return
    godot = os.environ.get("OC_GODOT") or r"G:\Steam\steamapps\common\Godot Engine\godot.windows.opt.tools.64.exe"
    g = subprocess.Popen([godot, "--path", ROOT, "--resolution", "320x240", "--quit-after", "3600", "--", "--port=24611"],
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        beat = r"DRY: heartbeat: PC heartbeat \d{4}-\d\d-\d\d \d\d:\d\d: "
        r.fresh()
        r.case("a beat while a test window is open says so", "", ITEM, "timeout",
               [beat + r"running Bea .*\[windows: 1 another slot's test\]"], [r"walaby's\]"])
    finally:
        g.kill()                         # ours, by its own process id: never by the program's name
        g.wait(timeout=30)


def main():
    if os.name != "nt":
        print("WATCHBEAT: PASS (skipped: the PC's watcher runs on Windows only)")
        return 0
    r = Run()
    beat = r"DRY: heartbeat: PC heartbeat \d{4}-\d\d-\d\d \d\d:\d\d: "
    r.case("idle, queue empty: a heartbeat says so", "", "", "",
           [beat + r"idle: nothing queued since \d\d:\d\d"], [r"would post"])
    r.case("a claim in hand: the heartbeat names it", "- PC · a job · somewhere · since 2026-12-06 08:00", "", "",
           [beat + r"idle: PC has a claim in hand: - PC · a job"], [r"would post"])
    r.fresh()
    r.case("a session ends well: a heartbeat as it runs, no alarm", "", ITEM, "ok",
           [beat + r"running Bea \(builder: \w+, \w+\) on item 8 \(\[bea\] \*\*a job\*\*\) since \d\d:\d\d"], [r"would post"])
    r.case("the same item still on the queue: said that it will not start again", "", ITEM, "",
           [POST + r"the top of the PC's queue was started once and is still there.*8\. \[bea\] \*\*a job"])
    r.case("...and not said twice", "", ITEM, "", [r"already started once"], [r"would post"])
    r.fresh()
    r.case("a session past its limit: stopped, said, its minutes in the heartbeat", "", ITEM, "timeout",
           [r"ran over 90 minutes; stopping it", POST + r"a session ran past its time limit \(90 min\)",
            beat + r"running Bea .* since \d\d:\d\d, 0 of 90 min", r"tried once more"])
    r.case("a second failure: FAILED TWICE, said", "", ITEM, "fail",
           [r"WATCH: FAILED TWICE", POST + r"FAILED TWICE: the watcher will not try this item again.*a job"])
    r.case("after FAILED TWICE the item is not said again", "", ITEM, "", [r"already started once"], [r"would post"])
    r.fresh()
    r.case("not signed in: STOP, said, the last heartbeat says stopped", "", ITEM, "login",
           [r"WATCH: STOP: the claude program is not signed in", POST + r"STOP: the watcher has stopped.*not signed in",
            beat + r"stopped: the claude program is not signed in"])
    r.fresh()
    r.case("no claude program: STOP, said", "", ITEM, "",
           [r"WATCH: STOP: no claude program found", POST + r"STOP: .*no claude program"],
           claude=os.path.join(r.tmp, "no_such_claude.cmd"))
    if "--window" in sys.argv:
        window_case(r)
    shutil.rmtree(r.tmp, ignore_errors=True)
    if not r.bad:
        print("WATCHBEAT: PASS (%d cases)" % r.n)
        return 0
    print("WATCHBEAT: FAIL (%d of %d): %s" % (len(r.bad), r.n, "; ".join(r.bad)))
    return 1


if __name__ == "__main__":
    sys.exit(main())
