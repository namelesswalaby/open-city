#!/usr/bin/env python3
"""Postcards (item 391, Ada's idea 2; walaby, 2026-12-09: "I love all of that").

Each night the same camera spots (tools/postcards.json) are photographed, and one page puts
yesterday's picture beside today's, so walaby sees the game change in a minute:

    .test/postcards/index.html          (in the main folder, whichever checkout took them)
    .test/postcards/<YYYY-MM-DD>/       a night's pictures and its manifest.json

A spot that cannot be reached (its squares never built, the run crashed or timed out before
it, its file not written by this night's run) says NOT REACHED on the page, with why; an older
picture is never shown in its place, and the run ends FAIL.

    python3 tools/postcards.py [--godot=PATH] [--port=24611] [--if-due] [--break-spot]
        takes tonight's pictures (needs a window: refuses while a copy of the game with a
        window is running), writes the page, ends POSTCARDS: PASS or FAIL.
        --if-due: only if today has no manifest yet (for the nightly call).
        --break-spot: adds a spot far off the map; the run must end FAIL, that spot NOT REACHED.
    python3 tools/postcards.py --page      writes the page again from the nights already taken
    python3 tools/postcards.py --self-test the page's rules on made-up nights, in a second;
        --break (or OC_POSTCARDS_BREAK=1) lets a missing picture fall back to an older one, and it must FAIL

The pictures show the game alone: Godot's viewport is saved, never the screen.
"""
import datetime
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
CHECKOUT = os.path.dirname(HERE)
BREAK_SELF = os.environ.get("OC_POSTCARDS_BREAK") == "1" or "--break" in sys.argv
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def main_root() -> str:
    """The main folder (all checkouts share its .git), so the page is in one place."""
    try:
        common = subprocess.run(["git", "rev-parse", "--path-format=absolute", "--git-common-dir"], cwd=HERE,
                                capture_output=True, text=True, timeout=30).stdout.strip()
        if common.endswith(".git"):
            return os.path.dirname(common)
    except Exception:
        pass
    return CHECKOUT


def godot(given: str) -> str:
    if given:
        return given
    if os.environ.get("OC_GODOT"):
        return os.environ["OC_GODOT"]
    return shutil.which("godot") or "/Applications/Godot.app/Contents/MacOS/Godot"


def window_copies() -> list:
    """Copies of the game with a window (walaby's, or anyone's): not headless, not the editor."""
    out = subprocess.run(["ps", "-axo", "pid=,command="], capture_output=True, text=True, timeout=30).stdout
    found = []
    for line in out.splitlines():
        if re.match(r"^ *\d+ [^ ]*(/godot|opencity)[^ /]*( |$)", line, re.I) and "--editor" not in line \
                and "--headless" not in line and " -e " not in line:
            found.append(int(line.split()[0]))
    return found


# ---------------------------------------------------------------- reading a night

def read_log(text: str, names: list) -> dict:
    """What the run said of each spot: ok, or not reached and why."""
    said = {}
    for line in text.splitlines():
        m = re.match(r"^SHOT UNREACHED (\S+): (.*)$", line)
        if m:
            said[m.group(1)] = {"status": "unreached", "why": m.group(2).strip()}
            continue
        m = re.match(r"^SHOT (\S+)$", line.strip())
        if m:
            said[m.group(1)] = {"status": "ok"}
    for n in names:
        said.setdefault(n, {"status": "unreached", "why": "the run ended before this spot (crashed or out of time)"})
    return said


def judge_files(said: dict, folder: str, started: float) -> dict:
    """An 'ok' spot is ok only if its picture is there and was written by this run."""
    for n, s in said.items():
        if s["status"] != "ok":
            continue
        f = os.path.join(folder, n + ".png")
        if not os.path.isfile(f):
            said[n] = {"status": "unreached", "why": "the run said it took the picture, but there is no file"}
        elif os.path.getmtime(f) < started - 1.0:
            said[n] = {"status": "unreached", "why": "the only file is older than tonight's run"}
    return said


# ---------------------------------------------------------------- the page

def nights(base: str) -> list:
    if not os.path.isdir(base):
        return []
    return sorted(d for d in os.listdir(base) if DATE.match(d) and os.path.isfile(os.path.join(base, d, "manifest.json")))


def load_manifest(base: str, night: str) -> dict:
    with open(os.path.join(base, night, "manifest.json"), encoding="utf-8") as f:
        return json.load(f)


def cell(base: str, night: str, man: dict, name: str, older: list) -> str:
    if not night:
        return '<td class="none">no night before</td>'
    s = man["spots"].get(name)
    if s is None:
        return '<td class="none">not a spot that night</td>'
    if s["status"] == "ok":
        return '<td><a href="%s/%s.png"><img src="%s/%s.png"></a></td>' % (night, name, night, name)
    if BREAK_SELF:      # the made fault: the old way, an older picture in the gap
        for o in reversed(older):
            if load_manifest(base, o)["spots"].get(name, {}).get("status") == "ok":
                return '<td><img src="%s/%s.png"></td>' % (o, name)
    return '<td class="gone">NOT REACHED<br><small>%s</small></td>' % html.escape(s.get("why", ""))


def write_page(base: str) -> str:
    have = nights(base)
    page = os.path.join(base, "index.html")
    rows = []
    if have:
        today = have[-1]
        yday = have[-2] if len(have) > 1 else ""
        tman = load_manifest(base, today)
        yman = load_manifest(base, yday) if yday else {"spots": {}}
        for name in tman["order"]:
            rows.append("<tr><th>%s</th>%s%s</tr>" % (html.escape(name), cell(base, yday, yman, name, have[:-2]),
                                                     cell(base, today, tman, name, have[:-1])))
        gone = [n for n in tman["order"] if tman["spots"][n]["status"] != "ok"]
        head = "<p>%s (build %s) beside %s (build %s). %s</p>" % (
            today, html.escape(tman.get("commit", "?")), yday or "no night before",
            html.escape(yman.get("commit", "?")) if yday else "-",
            ("<b class=\"bad\">%d not reached: %s</b>" % (len(gone), html.escape(", ".join(gone)))) if gone else "Every spot reached.")
    else:
        head = "<p>No night taken yet.</p>"
    text = """<!doctype html><meta charset="utf-8"><title>Open City postcards</title>
<style>body{background:#1c1c1e;color:#ddd;font:14px sans-serif}table{border-collapse:collapse}
td,th{padding:4px;vertical-align:middle}img{width:560px;display:block}th{text-align:right;max-width:9em}
.gone{width:560px;height:315px;background:#5a1414;color:#fff;text-align:center;font-weight:bold}
.none{width:560px;height:315px;background:#2c2c2e;color:#888;text-align:center}.bad{color:#f66}</style>
<h1>Open City postcards</h1>%s<table><tr><th></th><th>yesterday</th><th>today</th></tr>
%s
</table>
<p><small>The Mac draws with Metal: right for seeing what changed, not for judging a look (that is the PC's, in Direct3D 12).
The spots are in tools/postcards.json. Older nights: the dated folders beside this page.</small></p>
""" % (head, "\n".join(rows))
    with open(page, "w", encoding="utf-8") as f:
        f.write(text)
    return page


# ---------------------------------------------------------------- taking a night

def take(args: dict) -> int:
    spec = json.load(open(os.path.join(HERE, "postcards.json"), encoding="utf-8"))
    spots = list(spec["spots"])
    if args["break_spot"]:
        spots.append({"name": "99_off_the_map", "from": [90000, 2, 90000], "at": [90010, 2, 90000], "settle": 1.0})
    base = os.path.join(main_root(), ".test", "postcards")
    today = datetime.date.today().isoformat()
    if args["if_due"] and os.path.isfile(os.path.join(base, today, "manifest.json")):
        print("POSTCARDS: PASS (today's are already taken)")
        return 0
    busy = window_copies()
    if busy:
        print("POSTCARDS: SKIPPED: a copy of the game with a window is running (pid %s); pictures need a window, and walaby may be playing" % ", ".join(map(str, busy)))
        return 2
    run_rel = "postcards_run"
    run_dir = os.path.join(CHECKOUT, ".test", run_rel)
    shutil.rmtree(run_dir, ignore_errors=True)
    os.makedirs(run_dir)
    views = os.path.join(run_dir, "views.json")
    json.dump(spots, open(views, "w", encoding="utf-8"))
    log_path = os.path.join(run_dir, "godot.log")
    secs = 120 + sum(float(s.get("settle", 2.5)) + float(spec.get("reach", 25)) for s in spots)
    cmd = [godot(args["godot"]), "--path", CHECKOUT, "--resolution", spec.get("resolution", "1280x720"), "--",
           "--port=" + args["port"], "--host", "--map=" + spec["map"], "--shots", "--views=" + views,
           "--out=" + run_rel, "--reach=%s" % spec.get("reach", 25)] + spec.get("rules", [])
    started = time.time()
    with open(log_path, "w") as lf:
        proc = subprocess.Popen(cmd, stdout=lf, stderr=subprocess.STDOUT)
        try:
            code = proc.wait(timeout=secs)
        except subprocess.TimeoutExpired:
            proc.kill()      # our own copy, by its process
            proc.wait()
            code = "timed out after %d s" % secs
    text = open(log_path, encoding="utf-8", errors="replace").read()
    names = [s["name"] for s in spots]
    said = judge_files(read_log(text, names), run_dir, started)
    night = os.path.join(base, today)
    shutil.rmtree(night, ignore_errors=True)      # a night taken twice keeps the later one
    os.makedirs(night)
    for n in names:
        if said[n]["status"] == "ok":
            shutil.copy2(os.path.join(run_dir, n + ".png"), os.path.join(night, n + ".png"))
    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=CHECKOUT, capture_output=True, text=True).stdout.strip()
    errors = [l for l in text.splitlines() if "ERROR" in l or "Parse Error" in l][:5]
    json.dump({"date": today, "commit": commit, "exit": code, "order": names, "spots": said, "errors": errors},
              open(os.path.join(night, "manifest.json"), "w", encoding="utf-8"), indent=1)
    page = write_page(base)
    gone = [n for n in names if said[n]["status"] != "ok"]
    for n in names:
        print("POSTCARD %s: %s" % (n, "ok" if said[n]["status"] == "ok" else "NOT REACHED: " + said[n]["why"]))
    print("POSTCARDS page: .test/postcards/%s (exit %s)" % (os.path.basename(page), code))
    if gone:
        print("POSTCARDS: FAIL (%d of %d not reached: %s)" % (len(gone), len(names), ", ".join(gone)))
        return 1
    print("POSTCARDS: PASS (%d spots)" % len(names))
    return 0


# ---------------------------------------------------------------- the self-test

def self_test() -> int:
    bad = []
    def check(name, ok):
        print("  %s: %s" % ("ok" if ok else "FAIL", name))
        if not ok:
            bad.append(name)
    base = tempfile.mkdtemp()
    names = ["a_street", "b_bridge", "c_mill"]
    png = b"\x89PNG\r\n\x1a\n" + b"0" * 32
    # yesterday: all three taken
    os.makedirs(os.path.join(base, "2026-12-09"))
    for n in names:
        open(os.path.join(base, "2026-12-09", n + ".png"), "wb").write(png)
    json.dump({"commit": "aaa", "order": names, "spots": {n: {"status": "ok"} for n in names}},
              open(os.path.join(base, "2026-12-09", "manifest.json"), "w"))
    # tonight: b never built (the game said so), c's run crashed before it; a stale c file left lying there
    tonight = os.path.join(base, "2026-12-10")
    os.makedirs(tonight)
    started = time.time()
    open(os.path.join(tonight, "a_street.png"), "wb").write(png)
    open(os.path.join(tonight, "c_mill.png"), "wb").write(png)
    os.utime(os.path.join(tonight, "c_mill.png"), (started - 3600, started - 3600))
    log = "SHOT a_street\nSHOT UNREACHED b_bridge: the squares round the camera were not built\nSHOT c_mill\n"
    said = judge_files(read_log(log, names), tonight, started)
    check("a spot taken tonight is ok", said["a_street"]["status"] == "ok")
    check("a spot the game could not reach is not reached, with the game's why", said["b_bridge"]["status"] == "unreached" and "not built" in said["b_bridge"]["why"])
    check("a picture older than tonight's run is not tonight's", said["c_mill"]["status"] == "unreached")
    said2 = read_log("SHOT a_street\n", names)
    check("a spot the run never got to is not reached", said2["c_mill"]["status"] == "unreached" and "ended" in said2["c_mill"]["why"])
    json.dump({"commit": "bbb", "order": names, "spots": said}, open(os.path.join(tonight, "manifest.json"), "w"))
    text = open(write_page(base), encoding="utf-8").read()
    rows = {n: next((l for l in text.splitlines() if l.startswith("<tr><th>%s<" % n)), "") for n in names}
    today_cell = {n: rows[n].split("</td>")[1] if rows[n].count("</td>") >= 2 else "" for n in names}
    check("today's ok spot shows tonight's picture", "2026-12-10/a_street.png" in today_cell["a_street"])
    check("yesterday's column shows yesterday's", "2026-12-09/b_bridge.png" in rows["b_bridge"].split("</td>")[0])
    for n in ("b_bridge", "c_mill"):
        check("today's %s says NOT REACHED, not an old picture" % n, "NOT REACHED" in today_cell[n] and ".png" not in today_cell[n])
    check("the page names the spots not reached", "2 not reached" in text)
    shutil.rmtree(base, ignore_errors=True)
    spec = json.load(open(os.path.join(HERE, "postcards.json"), encoding="utf-8"))
    sn = [s["name"] for s in spec["spots"]]
    check("the spots file has about a dozen spots, each named once", 8 <= len(sn) <= 16 and len(sn) == len(set(sn)))
    check("every spot has a from and an at", all(len(s.get("from", [])) == 3 and len(s.get("at", [])) == 3 for s in spec["spots"]))
    print("POSTCARDS: %s" % ("PASS (self-test)" if not bad else "FAIL (%s)" % "; ".join(bad)))
    return 0 if not bad else 1


def main() -> int:
    args = {"godot": "", "port": "24611", "if_due": False, "break_spot": False}
    for a in sys.argv[1:]:
        if a == "--self-test":
            return self_test()
        if a == "--page":
            print("POSTCARDS page: %s" % write_page(os.path.join(main_root(), ".test", "postcards")))
            return 0
        if a.startswith("--godot="):
            args["godot"] = a.split("=", 1)[1]
        elif a.startswith("--port="):
            args["port"] = a.split("=", 1)[1]
        elif a == "--if-due":
            args["if_due"] = True
        elif a == "--break-spot":
            args["break_spot"] = True
    return take(args)


if __name__ == "__main__":
    sys.exit(main())
