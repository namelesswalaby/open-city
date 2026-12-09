#!/usr/bin/env python3
"""Check: does a stranger's first start work? (pool P13)

Clones the repository fresh into a scratch folder (no `.godot`, and a home folder of its own, so
`user://`, the kept city's cache and Godot's editor settings all start empty), then does what
README.md and CONTRIBUTING.md tell a new person to do, timing each step:

    C1 clone        git clone, as a tester does (from this repository's folder by default)
    C2 import       godot --headless --path . --import   (what opening the editor once does)
    C3 load check   godot --headless --path . -- --host --dump=8   (390 DUMP lines, no ERROR, exit 0)
    C4 host+guest   a host and a guest on one machine (the --comeback pair, under a minute)
    C5 first start  the game's own map with the title's bake, user:// empty: seconds to in game
    C6 second start the same again, user:// now warm

Ends with COLDSTART: PASS or FAIL, and a COLDSTART TIMES line.

    python3 tools/cold_start.py [--from=<repo path or URL>] [--out=<dir>] [--port=24651]
                                [--godot=<path>] [--break=import]
        --from:  default this repository's own folder, at its HEAD commit (uncommitted changes are
                 not in a clone); https://github.com/namelesswalaby/open-city for what testers get
        --out:   default $TMPDIR/oc_cold; it is emptied first. Nothing is written outside it.
        --break=import  skips C2, as a stranger who runs the load check first would: C3 to C6 must
                        FAIL (a never-imported copy prints `Cannot open file 'res://.godot/imported/...'`
                        for every block that is a scene, and those blocks are missing)
Godot: --godot=, else OC_GODOT, else `godot` on PATH, else the Mac's application.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def godot(given: str) -> str:
    if given:
        return given
    if os.environ.get("OC_GODOT"):
        return os.environ["OC_GODOT"]
    return shutil.which("godot") or "/Applications/Godot.app/Contents/MacOS/Godot"


def run(cmd, cwd, env, log, secs):
    """Runs one command with a time limit; returns (exit code or None on timeout, seconds, text)."""
    t0 = time.time()
    with open(log, "w") as f:
        p = subprocess.Popen(cmd, cwd=cwd, env=env, stdout=f, stderr=subprocess.STDOUT)
        try:
            code = p.wait(timeout=secs)
        except subprocess.TimeoutExpired:
            p.kill()
            p.wait()
            code = None
    with open(log, errors="replace") as f:
        return code, time.time() - t0, f.read()


def errors(text):
    return [l for l in text.splitlines() if l.startswith("ERROR") or "Parse Error" in l or "SCRIPT ERROR" in l]


def main() -> int:
    src, out, port, given, brk = ROOT, os.path.join(tempfile.gettempdir(), "oc_cold"), "24651", "", ""
    for a in sys.argv[1:]:
        k, _, v = a.partition("=")
        if k == "--from":
            src = v
        elif k == "--out":
            out = os.path.abspath(v)
        elif k == "--port":
            port = v
        elif k == "--godot":
            given = v
        elif k == "--break":
            brk = v
        else:
            print(__doc__)
            return 2
    g = godot(given)
    if os.path.exists(out):
        shutil.rmtree(out)
    clone, home, logs = os.path.join(out, "clone"), os.path.join(out, "home"), os.path.join(out, "logs")
    os.makedirs(home)
    os.makedirs(logs)
    # A home of its own: Godot puts user:// and its editor settings under HOME on macOS and Linux
    # (Library/Application Support, or the XDG folders) and under APPDATA on Windows.
    env = dict(os.environ, HOME=home, XDG_DATA_HOME=os.path.join(home, "data"),
               XDG_CONFIG_HOME=os.path.join(home, "config"), XDG_CACHE_HOME=os.path.join(home, "cache"),
               APPDATA=os.path.join(home, "AppData"), LOCALAPPDATA=os.path.join(home, "LocalAppData"))
    env.pop("OC_BAKE_DIR", None)
    failed, times = [], {}

    def say(name, ok, what):
        if not ok:
            failed.append(name)
        print("COLDSTART %s %s: %s" % (name, "PASS" if ok else "FAIL", what), flush=True)

    # C1: the clone.
    t0 = time.time()
    head = ""
    if os.path.isdir(src):
        head = subprocess.run(["git", "-C", src, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    code = subprocess.run(["git", "-c", "advice.detachedHead=false", "clone", "-q", "--no-hardlinks", src, clone], env=dict(os.environ)).returncode
    if code == 0 and head:
        code = subprocess.run(["git", "-C", clone, "-c", "advice.detachedHead=false", "checkout", "-q", "--detach", head]).returncode
    times["clone"] = time.time() - t0
    ok = code == 0 and os.path.isfile(os.path.join(clone, "project.godot")) and not os.path.exists(os.path.join(clone, ".godot"))
    mb = sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(clone) for f in fs) / 1e6 if ok else 0
    say("C1 clone", ok, "%.0f s, %.0f MB with its history, no .godot (from %s)" % (times["clone"], mb, "this repository" if os.path.isdir(src) else src))
    if not ok:
        print("COLDSTART: FAIL (the clone)")
        return 1

    # C2: the import, as opening the editor once does.
    if brk == "import":
        print("COLDSTART C2 import: skipped (--break=import)")
    else:
        code, secs, text = run([g, "--headless", "--path", clone, "--import"], clone, env, os.path.join(logs, "import.log"), 1200)
        times["import"] = secs
        imported = os.path.join(clone, ".godot", "imported")
        n = len(os.listdir(imported)) if os.path.isdir(imported) else 0
        say("C2 import", code == 0 and n > 0 and not any("Parse Error" in l for l in text.splitlines()),
            "exit %s, %.0f s, %d files in .godot/imported, %d ERROR lines" % (code, secs, n, len(errors(text))))

    # C3: the load check, exactly as CONTRIBUTING.md writes it (and a port of its own).
    code, secs, text = run([g, "--headless", "--path", clone, "--", "--host", "--dump=8", "--port=" + port], clone, env, os.path.join(logs, "load.log"), 600)
    times["load check"] = secs
    dumps, errs = sum(1 for l in text.splitlines() if l.startswith("DUMP")), errors(text)
    say("C3 load check", code == 0 and dumps == 390 and not errs,
        "exit %s, %.0f s, %d DUMP lines (390 wanted), %d ERROR lines%s" % (code, secs, dumps, len(errs), (": " + errs[0][:160]) if errs else ""))

    # C4: a host and a guest (README: "Host a game", a second copy "Join a game").
    hl, gl = os.path.join(logs, "host.log"), os.path.join(logs, "guest.log")
    t0 = time.time()
    with open(hl, "w") as hf, open(gl, "w") as gf:
        h = subprocess.Popen([g, "--headless", "--path", clone, "--", "--host", "--comeback", "--port=" + port], cwd=clone, env=env, stdout=hf, stderr=subprocess.STDOUT)
        time.sleep(3)
        c = subprocess.Popen([g, "--headless", "--path", clone, "--", "--join=127.0.0.1", "--comeback", "--port=" + port], cwd=clone, env=env, stdout=gf, stderr=subprocess.STDOUT)
        codes = []
        for p in (h, c):
            try:
                codes.append(p.wait(timeout=max(10, 240 - (time.time() - t0))))
            except subprocess.TimeoutExpired:
                p.kill()
                p.wait()
                codes.append(None)
    times["host and guest"] = time.time() - t0
    htext = open(hl, errors="replace").read()
    verdict = (re.findall(r"^COMEBACK: .*", htext, re.M) or ["no COMEBACK line"])[-1]
    errs = errors(htext) + errors(open(gl, errors="replace").read())
    say("C4 host+guest", verdict.startswith("COMEBACK: PASS") and codes == [0, 0] and not errs,
        "%s; exits %s; %.0f s; %d ERROR lines" % (verdict[:120], codes, times["host and guest"], len(errs)))

    # C5, C6: the game's own map, as the first and the second start (cold, then warm user://).
    for name, label in (("C5 first start", "first start"), ("C6 second start", "second start")):
        code, secs, text = run([g, "--headless", "--path", clone, "--", "--host", "--standing=10", "--map=base:region", "--bake-title", "--port=" + port],
                               clone, env, os.path.join(logs, label.replace(" ", "_") + ".log"), 600)
        m = re.search(r"^STANDING in game after ([\d.]+) s", text, re.M)
        ingame = float(m.group(1)) if m else -1.0
        if m:
            times[label] = ingame
        verdict = (re.findall(r"^STANDING: .*", text, re.M) or ["no STANDING line"])[-1]
        cache = os.path.join(home, "Library", "Application Support", "Godot", "app_userdata", "Open City", "baked")
        if not os.path.isdir(cache):
            cache = os.path.join(home, "data", "godot", "app_userdata", "Open City", "baked")
        files = sum(len(fs) for _, _, fs in os.walk(cache)) if os.path.isdir(cache) else 0
        errs = errors(text)
        # A version from before the cold start check prints no time: judged, but not timed.
        when = ("in game after %.1f s" % ingame) if m else "not timed (an older version: no 'STANDING in game after' line)"
        say(name, code == 0 and verdict.startswith("STANDING: PASS") and not errs,
            "%s (whole run %.0f s, exit %s), %s; %d ERROR lines; kept-city files now %d" % (when, secs, code, verdict[:80], len(errs), files))

    print("COLDSTART TIMES: " + ", ".join("%s %.0f s" % (k, v) for k, v in times.items()))
    print("COLDSTART: " + ("PASS" if not failed else "FAIL (%s)" % ", ".join(failed)))
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
