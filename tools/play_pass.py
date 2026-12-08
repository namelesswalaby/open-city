#!/usr/bin/env python3
"""The watcher's Play pass (item 263): bring in what walaby makes in play, with no model.

    python tools/play_pass.py [--dry-run] [--min-rows=5] [--waiting=0|1]   one pass (tools/watch.ps1 runs it between sessions)
    python tools/play_pass.py --posted                     the watcher has queued a reading session for what is owed
    python tools/play_pass.py --self-test                  ends PLAY_PASS: PASS or FAIL

walaby (2026-12-08): "cmon Claudia we gotta automate remember". Nothing he makes in play should need
carrying. A pass:
  1. copies every new or changed file from the game's user folder into .test/play/ (ignored by git):
     photos/* (each picture and the note photo mode writes beside it, Mac item 264) to .test/play/photos/,
     logs/lag_*.csv to .test/play/logs/;
  2. writes the lag rows no session has been given yet to .test/play/new/lag_*.csv and runs
     `python tools/lag_report.py --cell=100` on them into .test/play/lag_summary.md;
  3. says what is owed (pictures no session has been given; a lag summary of --min-rows rows or more is
     "slow"), and in its last line whether the watcher should queue a reading session:
     `PLAY: owed_photos=N lag_rows=R slow=0|1 queue=0|1`. --waiting=1 (the reading item is in NOW.md,
     queued or in hand) never asks for another.
What the watcher posted (--posted keeps a list of it) counts as given only once the reading item has left
NOW.md (a pass with --waiting=0): so until the session has run, its summary and pictures stay as they were,
and rows that come in meanwhile join them.
The state (what was copied, what was given) is .test/play/state.json. The game's user folder is Godot's
user:// for "Open City" on this machine (OC_PLAY_SRC overrides it, for a try or a test); it is never
printed, and nothing here goes into the repository. A dry run copies and records nothing: it says what it
would copy and prints the summary it would write. --break (or OC_PLAY_PASS_BREAK=1) makes it copy
nothing: `--self-test --break` must FAIL.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PICTURE = (".png", ".jpg", ".jpeg", ".webp", ".exr")


def default_src():
    """Godot's user:// for "Open City" on this machine (the editor's runs and the player's copy both use it)."""
    if os.environ.get("OC_PLAY_SRC"):
        return os.environ["OC_PLAY_SRC"]
    if sys.platform == "darwin":
        root = os.path.expanduser("~/Library/Application Support/Godot/app_userdata")
    elif os.name == "nt":
        root = os.path.join(os.environ.get("APPDATA", ""), "Godot", "app_userdata")
    else:
        root = os.path.join(os.environ.get("XDG_DATA_HOME", os.path.expanduser("~/.local/share")), "godot", "app_userdata")
    return os.path.join(root, "Open City")


def load_state(dest):
    try:
        with open(os.path.join(dest, "state.json"), encoding="utf-8") as f:
            s = json.load(f)
    except (OSError, ValueError):
        s = {}
    s.setdefault("seen", {})          # "photos/x.png": [size, mtime] as last copied
    s.setdefault("owed_photos", [])   # pictures copied that no session has been given
    s.setdefault("given_rows", {})    # "lag_x.csv": data lines already given to a session
    s.setdefault("pending", None)     # what a queued reading item was posted for: {"photos": [...], "rows": {...}}
    return s


def save_state(dest, s):
    os.makedirs(dest, exist_ok=True)
    tmp = os.path.join(dest, "state.json.tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(s, f, indent=1, sort_keys=True)
    os.replace(tmp, os.path.join(dest, "state.json"))


def wanted(src):
    """The files a pass looks at: (name under .test/play/, full path in the user folder)."""
    out = []
    pd = os.path.join(src, "photos")
    if os.path.isdir(pd):
        for n in sorted(os.listdir(pd)):
            p = os.path.join(pd, n)
            if os.path.isfile(p) and not n.startswith(".") and not n.endswith(".tmp"):
                out.append(("photos/" + n, p))
    ld = os.path.join(src, "logs")
    if os.path.isdir(ld):
        for n in sorted(os.listdir(ld)):
            p = os.path.join(ld, n)
            if os.path.isfile(p) and n.startswith("lag_") and n.endswith(".csv"):
                out.append(("logs/" + n, p))
    return out


def lines_of(path):
    try:
        with open(path, encoding="utf-8", newline="") as f:
            return f.read().splitlines()
    except OSError:
        return []


def run_pass(src, dest, dry=False, min_rows=5, waiting=False):
    s = load_state(dest)
    if s["pending"] and not waiting:     # the reading item has gone from NOW.md: what it was posted for is given
        p = s["pending"]
        s["owed_photos"] = [x for x in s["owed_photos"] if x not in p.get("photos", [])]
        for n, k in p.get("rows", {}).items():
            s["given_rows"][n] = max(int(s["given_rows"].get(n, 0)), int(k))
        s["pending"] = None
    broken = os.environ.get("OC_PLAY_PASS_BREAK") == "1"
    new_photos, new_notes, new_lags = [], [], []
    for rel, full in wanted(src):
        st = os.stat(full)
        sig = [st.st_size, int(st.st_mtime)]
        if broken or s["seen"].get(rel) == sig:
            continue
        if rel.startswith("photos/"):
            (new_photos if rel.lower().endswith(PICTURE) else new_notes).append(rel)
        else:
            new_lags.append(rel)
        if not dry:
            to = os.path.join(dest, *rel.split("/"))
            os.makedirs(os.path.dirname(to), exist_ok=True)
            shutil.copy2(full, to)
            s["seen"][rel] = sig
    owed_photos = list(s["owed_photos"])
    for rel in new_photos:
        if rel not in owed_photos:
            owed_photos.append(rel)
    # the lag rows no session has been given: from the copies (or, in a dry run, the user folder's files)
    lag_dir = os.path.join(dest, "logs")
    names = set()
    if os.path.isdir(lag_dir):
        names |= {n for n in os.listdir(lag_dir) if n.startswith("lag_") and n.endswith(".csv")}
    if dry:
        names |= {rel[5:] for rel in new_lags}
    news, rows = {}, 0
    for n in sorted(names):
        path = os.path.join(src, "logs", n) if dry and ("logs/" + n) in new_lags else os.path.join(lag_dir, n)
        ls = lines_of(path)
        if len(ls) < 2:
            continue
        given = int(s["given_rows"].get(n, 0))
        body = ls[1:]
        if given > len(body):      # the file was started again: all of it is new
            given = 0
        fresh = [l for l in body[given:] if l.strip()]
        if fresh:
            news[n] = [ls[0]] + fresh
            rows += len(fresh)
    summary = []
    nd = os.path.join(dest, "new")
    if news:
        work = tempfile.mkdtemp() if dry else nd
        if not dry:
            shutil.rmtree(nd, ignore_errors=True)
        os.makedirs(work, exist_ok=True)
        for n, ls in news.items():
            with open(os.path.join(work, n), "w", encoding="utf-8", newline="") as f:
                f.write("\n".join(ls) + "\n")
        r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "lag_report.py"), "--cell=100"]
                           + [os.path.join(work, n) for n in sorted(news)], capture_output=True, text=True, timeout=120)
        summary = r.stdout.splitlines()
        if dry:
            shutil.rmtree(work, ignore_errors=True)
    elif not dry:
        shutil.rmtree(nd, ignore_errors=True)
    slow = rows >= min_rows
    if not dry:
        s["owed_photos"] = owed_photos
        sp = os.path.join(dest, "lag_summary.md")
        if news:
            head = ["# Lag summary (tools/play_pass.py; item 263)", "",
                    "The rows no reading session has been given yet, from: %s." % ", ".join(sorted(news)),
                    "The rows themselves are in .test/play/new/; the whole files in .test/play/logs/.", "", "```"]
            with open(sp, "w", encoding="utf-8") as f:
                f.write("\n".join(head + summary + ["```", ""]))
        elif os.path.exists(sp):
            os.remove(sp)
        save_state(dest, s)
    out = []
    verb = "would copy" if dry else "copied"
    out.append("PLAY: %s %d photos, %d notes, %d lag files" % (verb, len(new_photos), len(new_notes), len(new_lags)))
    for rel in new_photos + new_notes + new_lags:
        out.append("PLAY:   %s" % rel)
    if dry and summary:
        out.append("PLAY: the summary it would write:")
        out += ["PLAY: | " + l for l in summary]
    queue = (bool(owed_photos) or slow) and not waiting
    out.append("PLAY: owed_photos=%d lag_rows=%d slow=%d queue=%d" % (len(owed_photos), rows, int(slow), int(queue)))
    return out


def mark_posted(dest):
    s = load_state(dest)
    rows = {}
    lag_dir = os.path.join(dest, "logs")
    if os.path.isdir(lag_dir):
        for n in os.listdir(lag_dir):
            if n.startswith("lag_") and n.endswith(".csv"):
                rows[n] = max(0, len(lines_of(os.path.join(lag_dir, n))) - 1)
    s["pending"] = {"photos": list(s["owed_photos"]), "rows": rows}
    save_state(dest, s)
    return ["PLAY: posted: %d photos and the lag rows so far are given once the reading item is done" % len(s["owed_photos"])]


HEAD = "time,kind,frame_ms,fps,version,role,map,x,y,z,in,speed_kmh,process_ms,physics_ms,draw_calls,objects,nodes,bodies_awake,people_near,cars_near,squares_waiting,block_work,squares_read,lights,memory_mb,net_in_bps,net_out_bps,doing,usual"
USUAL = "process_ms=4;physics_ms=3;draw_calls=900;nodes=40000;people_near=10;cars_near=4;squares_waiting=0"


def lag_row(i):
    return "2026-12-08 01:%02d:10,hitch,%d,8,0.452,host,base:city,1210,30,-410,car_small,80,5,3,2100,70000,40500,3,10,5,0,0,0,200,500,0,0,,%s" % (i, 120 + i, USUAL)


def self_test():
    tmp = tempfile.mkdtemp()
    src, dest = os.path.join(tmp, "user"), os.path.join(tmp, "play")
    os.makedirs(os.path.join(src, "photos"))
    os.makedirs(os.path.join(src, "logs"))
    with open(os.path.join(src, "photos", "photo_2026-12-08_09-00-00.png"), "wb") as f:
        f.write(b"\x89PNG fake")
    with open(os.path.join(src, "photos", "photo_2026-12-08_09-00-00.txt"), "w") as f:
        f.write("where: 1210, 30, -410\n")
    lag = os.path.join(src, "logs", "lag_2026-12-08.csv")
    with open(lag, "w") as f:
        f.write("\n".join([HEAD] + [lag_row(i) for i in range(6)]) + "\n")
    ok = True

    def check(cond, what, lines):
        nonlocal ok
        print("CHECK %s: play_pass, %s" % ("ok" if cond else "FAIL", what))
        if not cond:
            print("\n".join("    " + l for l in lines))
        ok = ok and cond

    dry = run_pass(src, dest, dry=True)
    check(dry[0] == "PLAY: would copy 1 photos, 1 notes, 1 lag files" and not os.path.exists(dest), "a dry run copies nothing and says what it would", dry)
    check(dry[-1] == "PLAY: owed_photos=1 lag_rows=6 slow=1 queue=1", "a dry run says it would queue", dry)
    a = run_pass(src, dest)
    copied = all(os.path.exists(os.path.join(dest, *p.split("/"))) for p in ("photos/photo_2026-12-08_09-00-00.png", "photos/photo_2026-12-08_09-00-00.txt", "logs/lag_2026-12-08.csv"))
    check(copied, "the first pass copies the picture, its note and the lag file", a)
    summ = open(os.path.join(dest, "lag_summary.md"), encoding="utf-8").read() if os.path.exists(os.path.join(dest, "lag_summary.md")) else ""
    check("6 rows: 6 hitches" in summ and "(1200, -500)" in summ, "the lag summary is lag_report's, on the new rows", a)
    check(a[-1] == "PLAY: owed_photos=1 lag_rows=6 slow=1 queue=1", "it asks for a session", a)
    b = run_pass(src, dest)
    check(b[0] == "PLAY: copied 0 photos, 0 notes, 0 lag files" and b[-1].endswith("queue=1"), "a second pass copies nothing again, and still owes what no session was given", b)
    mark_posted(dest)
    w = run_pass(src, dest, waiting=True)
    check(w[-1] == "PLAY: owed_photos=1 lag_rows=6 slow=1 queue=0" and os.path.exists(os.path.join(dest, "lag_summary.md")), "while the reading item waits, no second is asked for and its summary stays", w)
    c = run_pass(src, dest)
    check(c[-1] == "PLAY: owed_photos=0 lag_rows=0 slow=0 queue=0" and not os.path.exists(os.path.join(dest, "lag_summary.md")), "once the item has gone, nothing is owed", c)
    with open(lag, "a") as f:
        f.write(lag_row(10) + "\n")
    st = os.stat(lag)
    os.utime(lag, (st.st_atime, st.st_mtime + 5))
    d = run_pass(src, dest)
    check(d[-1] == "PLAY: owed_photos=0 lag_rows=1 slow=0 queue=0", "one more lag row is copied but is not slow play", d)
    with open(os.path.join(src, "photos", "photo_2026-12-08_10-00-00.png"), "wb") as f:
        f.write(b"\x89PNG two")
    e = run_pass(src, dest)
    check(e[-1] == "PLAY: owed_photos=1 lag_rows=1 slow=0 queue=1" and "PLAY:   photos/photo_2026-12-08_10-00-00.png" in e, "a new picture asks for a session", e)
    check(not any(tmp in l for l in a + b + w + c + d + e + dry), "no line names the user folder", a)
    shutil.rmtree(tmp, ignore_errors=True)
    print("PLAY_PASS: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


def main(argv):
    if "--break" in argv:
        os.environ["OC_PLAY_PASS_BREAK"] = "1"
    if "--self-test" in argv:
        return self_test()
    dest = os.path.join(ROOT, ".test", "play")
    if "--posted" in argv:
        print("\n".join(mark_posted(dest)))
        return 0
    min_rows, waiting = 5, False
    for a in argv:
        if a.startswith("--min-rows="):
            min_rows = int(a.split("=", 1)[1])
        elif a.startswith("--waiting="):
            waiting = a.split("=", 1)[1] == "1"
        elif a.startswith("--src="):     # a folder in place of the game's user folder (to try a case)
            os.environ["OC_PLAY_SRC"] = os.path.abspath(a.split("=", 1)[1])
    src = default_src()
    if not os.path.isdir(src):
        print("PLAY: the game's user folder is not there yet (no game has run on this machine)")
        print("PLAY: owed_photos=0 lag_rows=0 slow=0 queue=0")
        return 0
    print("\n".join(run_pass(src, dest, dry="--dry-run" in argv, min_rows=min_rows, waiting=waiting)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
