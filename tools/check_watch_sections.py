"""Is a map item done section by section started again after each section? (NOW.md queue item 358)

tools/watch.ps1 never starts an item twice with the same text ("started once and is still there").
A map item is done one section at a time, and the session that finishes a section leaves the item and
adds the section to its line with tools/sections_done.py. This runs the PC's watcher on a fixture NOW.md
(`watch.ps1 -DryRun -Fixture`, a state folder of its own, a stand-in session that ends at once) and wants:
  1. a map item is started;
  2. left unchanged, it is not started again;
  3. with one section marked done (tools/sections_done.py) it is started again, and the session's prompt
     says how to mark a section (the watcher's $SectionsTail);
  4. with a second section added to the list, started again; 5. left so, not;
  and tools/sections_done.py refuses a section already listed and an item not on a queue.
Ends WATCHSECTIONS: PASS or WATCHSECTIONS: FAIL. Windows only (it runs the PC's watcher).

  python tools/check_watch_sections.py
  python tools/check_watch_sections.py --break   sections_done.py leaves the line as it was: must FAIL
  python tools/check_watch_sections.py --show    print every run's output
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WATCH = os.path.join(ROOT, "tools", "watch.ps1")
DONE = os.path.join(ROOT, "tools", "sections_done.py")
ITEM = "352. [bea] **Metro entrances**"   # short: the watcher says only 110 characters of an item
SHOW = "--show" in sys.argv
BREAK = "--break" in sys.argv
STARTED = r"WATCH: starting Bea \(builder: \w+, \w+\) on PC: 352\. "
NOT_AGAIN = r"already started once and is still on the queue"


def now_md(item):
    return ("# Who is doing what, now\n\n## In hand\n\n\n## Queue for the Mac (Claudia), in order\n\n"
            "## Queue for the PC (Claude), in order\n\n%s\n\n## Back to Claudia\n\n## Back to Claude\n\n## Waiting\n") % item


class Run:
    def __init__(self):
        self.tmp = tempfile.mkdtemp(prefix="oc_watchsections_")
        self.state = os.path.join(self.tmp, "state")
        os.makedirs(self.state)
        self.fx = os.path.join(self.tmp, "now.md")
        self.prompt = os.path.join(self.tmp, "prompt.txt")
        with open(self.fx, "w", encoding="utf-8", newline="\n") as f:
            f.write(now_md(ITEM))
        self.bad, self.n = [], 0

    def fail(self, name, why):
        print("CHECK FAIL %s: %s" % (name, why))
        self.bad.append(name)

    def watch(self, name, want, unwanted=()):
        """One look of the watcher at the fixture, with a stand-in session that ends well."""
        self.n += 1
        if os.path.exists(self.prompt):
            os.remove(self.prompt)
        st = os.path.join(self.tmp, "status.md")       # no budget figure in it: the gate lets the item go
        with open(st, "w", encoding="utf-8") as f:
            f.write("# Status\n")
        env = dict(os.environ, OC_WATCH_DIR=self.state, OC_WATCH_BEAT="600", OC_WATCH_RETRY_WAIT="0",
                   OC_WATCH_LIMIT_SECONDS="20", OC_WATCH_SIMULATE="ok", OC_MANAGE_STATUS=st,
                   OC_WATCH_PROMPT_OUT=self.prompt)
        for k in ("OC_SLOT", "OC_MACHINE"):     # the cases are the first slot's (a slot 2 session inherits OC_SLOT=2)
            env.pop(k, None)
        try:
            p = subprocess.run(["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", WATCH,
                                "-DryRun", "-Fixture", self.fx], env=env, cwd=ROOT, capture_output=True, timeout=150)
            out = (p.stdout + p.stderr).decode("utf-8", "replace")
        except subprocess.TimeoutExpired:
            out = "(timed out after 150 s)"
        if SHOW:
            print(out)
        miss = [w for w in want if not re.search(w, out)]
        extra = [u for u in unwanted if re.search(u, out)]
        said = [l.strip() for l in out.splitlines() if re.search(r"WATCH: (starting|idle)", l)]
        if miss or extra:
            self.fail(name, "missing %s unwanted %s\n%s" % (miss, extra, out))
        else:
            print("CHECK %s: ok (%s)" % (name, said[-1][:150] if said else ""))
        return out

    def mark(self, section, build, want_rc=0):
        env = dict(os.environ)
        if BREAK:
            env["OC_SECTIONS_DONE_BREAK"] = "1"
        p = subprocess.run([sys.executable, DONE, "352", section, build, "--now", self.fx], env=env,
                           capture_output=True, text=True, timeout=60)
        return p.returncode, (p.stdout + p.stderr).strip()

    def line(self):
        with open(self.fx, encoding="utf-8") as f:
            return [l for l in f.read().split("\n") if l.startswith("352. ")][0]


def main():
    if os.name != "nt":
        print("WATCHSECTIONS: PASS (skipped: the PC's watcher runs on Windows only)")
        return 0
    r = Run()
    r.watch("a map item is started", [STARTED], [NOT_AGAIN])
    r.watch("left unchanged, it is not started again", [NOT_AGAIN], [r"WATCH: starting"])

    rc, said = r.mark("start", "Windows 196")
    line = r.line()
    print("CHECK mark one section: rc %d, %s" % (rc, said))
    if rc != 0 or not line.endswith(" **Sections done:** start (Windows 196)"):
        r.fail("one section marked on the item's line", "the line is now: %s" % line)
    r.watch("with one section done it is started again", [STARTED + r".*\*\*Sections done:\*\* start \(Windows 196\)"],
            [NOT_AGAIN])
    try:
        with open(r.prompt, encoding="utf-8") as f:
            prompt = f.read()
    except OSError:
        prompt = ""
    if "tools/sections_done.py" not in prompt or "**Sections done:**" not in prompt:
        r.fail("the session is told how to mark a section", "its prompt (%d chars) does not name tools/sections_done.py"
               % len(prompt))
    else:
        print("CHECK the session is told how to mark a section: ok")
    r.watch("...and once started, not again while unchanged", [NOT_AGAIN], [r"WATCH: starting"])

    rc, said = r.mark("centre", "Windows 198")
    line = r.line()
    if rc != 0 or not line.endswith(" **Sections done:** start (Windows 196), centre (Windows 198)"):
        r.fail("a second section added to the list", "rc %d (%s); the line is now: %s" % (rc, said, line))
    else:
        print("CHECK a second section added to the list: ok")
    r.watch("with a second section done it is started again", [STARTED + r".*centre \(Windows 198\)"], [NOT_AGAIN])
    r.watch("...and not again while unchanged", [NOT_AGAIN], [r"WATCH: starting"])

    rc, said = r.mark("start", "Windows 199")
    if rc != 1 or "already" not in said or r.line() != line:
        r.fail("a section already listed is refused", "rc %d (%s); the line: %s" % (rc, said, r.line()))
    else:
        print("CHECK a section already listed is refused: ok (%s)" % said)
    p = subprocess.run([sys.executable, DONE, "999", "start", "Windows 199", "--now", r.fx], capture_output=True,
                       text=True, timeout=60)
    if p.returncode != 1 or "not on a queue" not in p.stdout:
        r.fail("an item not on a queue is refused", "rc %d (%s)" % (p.returncode, p.stdout.strip()))
    else:
        print("CHECK an item not on a queue is refused: ok")

    shutil.rmtree(r.tmp, ignore_errors=True)
    if not r.bad:
        print("WATCHSECTIONS: PASS (%d looks of the watcher)" % r.n)
        return 0
    print("WATCHSECTIONS: FAIL (%d): %s" % (len(r.bad), "; ".join(r.bad)))
    return 1


if __name__ == "__main__":
    sys.exit(main())
