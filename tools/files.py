#!/usr/bin/env python3
"""Check: broken files on disk, and the game starts anyway (pool P11).

The game keeps files in its user folder (`user://`): player.cfg (this machine's secret and the
look chosen), options.cfg (the options), worlds/<map>/world.json (the host's world, homes and
chests in its records), the kept city (baked/<map>/index.res and a file a square). Each is
broken five ways, one run each, and every run must hold:

    F1  the game comes up: the host's player joins, within UP_SECS
    F2  it is still running STAY_SECS later (no crash, no quit)
    F3  no `SCRIPT ERROR`, `Parse Error` or crash in its output
    F4  it says what it dropped: a `FILES dropped: <file>` line naming that file (or, for the kept
        city, its own `BAKE file refused` line)
    F5  it does not loop: no line repeated more than REPEAT_MOST times

The faults: `cut` (the first half kept), `junk` (random bytes), `empty`, `dir` (a folder where
the file was) and `future` (a file a later build might write: a higher form, values of new types).
Also `records`: a world whose records hold a home, a chest, berths and a door of the wrong types
(F1 to F3 and F5 only: core/world_save.gd leaves a record's parts as they are, to be written back).

Every run is the real game, `--headless -- --solo` (so main.plays_only() holds and the files
are used), with HOME set to a scratch folder of its own: the user folder is never this
machine's real one. OC_USER_FILES=1 makes a headless run read options.cfg as a window does.
The seed run makes the files the faults start from.

    python3 tools/files.py [--godot=<path>] [--jobs=4] [--only=<file>[:<fault>]] [--fault=<file>]
        --only:  run only the cases of that file (player, options, world, index, squares), or one case
        --fault: OC_FILES_FAULT=<file> in the game, which takes that file's guard away: those cases
                 must FAIL (shows the check can fail)
Ends with FILES: PASS or FILES: FAIL. Logs in .test/files/<case>.log.
"""
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if sys.platform == "win32":      # (Windows: the user folder is under %APPDATA%, which run_game points into the scratch home)
    APPDATA_REL = os.path.join("AppData", "Roaming")
    UD = os.path.join(APPDATA_REL, "Godot", "app_userdata", "Open City")
elif sys.platform == "darwin":
    APPDATA_REL = ""
    UD = os.path.join("Library", "Application Support", "Godot", "app_userdata", "Open City")   # (macOS; under the scratch HOME)
else:
    APPDATA_REL = ""
    UD = os.path.join(".local", "share", "godot", "app_userdata", "Open City")
UP_SECS = 120
STAY_SECS = 8
SEED_FRAMES = 3000         # the seed run's length (--quit-after): long enough to come up and keep some squares
REPEAT_MOST = 200
UP = re.compile(r"player 1 joined")
BAD = re.compile(r"SCRIPT ERROR|Parse Error|handle_crash|Program crashed|signal 11|Segmentation")

FILES = {      # name: (path under the user folder, what the game must say)
    "player": ("player.cfg", r"FILES dropped: player\.cfg"),
    "options": ("options.cfg", r"FILES dropped: options\.cfg"),
    "world": ("worlds/base_region/world.json", r"FILES dropped: world\.json"),
    "index": ("BAKED/index.res", r"FILES dropped: index\.res|BAKE file refused and deleted: index\.res"),
    "squares": ("BAKED/*.res", r"FILES dropped: -?\d+_-?\d+\.res|BAKE file refused and deleted: -?\d+_-?\d+\.res"),
}
FAULTS = ["cut", "junk", "empty", "dir", "future"]

OPTIONS_SEED = """[volume]

Master=0.8
Music=0.6

[hints]

on=true

[pad]

look=1.2
dead=1.0
"""

OPTIONS_FUTURE = """[form]

form=99

[volume]

Master="loud"
Music=Vector2(1, 2)

[hints]

on="perhaps"
seen=[1, 2]

[pad]

look=Color(1, 0, 0, 1)
invert={"a": 1}
curve=PackedByteArray(1, 2)

[later]

thing="from a later build"
"""

PLAYER_FUTURE = """[player]

form=99
secret=PackedByteArray(1, 2, 3)
name=Vector3(1, 2, 3)

[look_pieces]

hat=12

[look_colours]

hat=Color(1, 0, 0, 1)

[future]

thing="from a later build"
"""


def real_user_folder() -> str:
    """Where the game would keep its files for the real user (never touched by a run)."""
    for a in sys.argv[1:]:
        if a.startswith("--real-folder="):      # (a stand-in folder, to show the check on a machine where it is not on by itself)
            return a.split("=", 1)[1]
    if sys.platform == "win32":
        base = os.environ.get("APPDATA_REAL") or os.environ.get("APPDATA", "")
    elif sys.platform == "darwin":
        base = os.path.expanduser(os.path.join("~", "Library", "Application Support"))
    else:
        base = os.path.expanduser(os.path.join("~", ".local", "share"))
    return os.path.join(base, "Godot" if sys.platform != "linux" else "godot", "app_userdata", "Open City")


def folder_state(path: str) -> list:
    """Every file under the real folder with its size and time, to see that a run changed nothing."""
    out = []
    for d, _dirs, files in os.walk(path):
        for f in files:
            full = os.path.join(d, f)
            try:
                st = os.stat(full)
                out.append((full, st.st_size, int(st.st_mtime)))
            except OSError:
                pass
    return sorted(out)


def godot(given: str) -> str:
    if given:
        return given
    if os.environ.get("OC_GODOT"):
        return os.environ["OC_GODOT"]
    return shutil.which("godot") or "/Applications/Godot.app/Contents/MacOS/Godot"


def run_game(exe: str, home: str, log_path: str, fault: str = "", frames: int = 0) -> dict:
    """The real game, solo and headless, under `home`; stopped STAY_SECS after it is up (or at UP_SECS)."""
    env = dict(os.environ, HOME=home, OC_USER_FILES="1")
    if sys.platform == "win32":      # item 667: never walaby's real folder; the game reads %APPDATA%, not HOME
        env["USERPROFILE"] = home
        env["APPDATA"] = os.path.join(home, APPDATA_REL)
        env["LOCALAPPDATA"] = os.path.join(home, "AppData", "Local")
    env.pop("OC_FILES_FAULT", None)
    if fault:
        env["OC_FILES_FAULT"] = fault
    if "--touch-real" in sys.argv[1:]:      # made fault: this run writes a file in the real folder, as the game did on Windows
        os.makedirs(real_user_folder(), exist_ok=True)
        with open(os.path.join(real_user_folder(), "touched.cfg"), "w") as f:
            f.write(str(time.time()))
    t0 = time.time()
    quit_after = ["--quit-after", str(frames)] if frames else []     # (the seed: quits by itself, so the files kept on quitting are written)
    p = subprocess.Popen([exe, "--headless", "--path", ROOT] + quit_after + ["--", "--solo"], env=env,
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
    lines, up_at = [], [None]

    def read():
        for line in p.stdout:
            lines.append(line.rstrip("\n"))
            if up_at[0] is None and UP.search(line):
                up_at[0] = time.time() - t0

    th = threading.Thread(target=read, daemon=True)
    th.start()
    ended = None
    while time.time() - t0 < UP_SECS * (3 if frames else 1):
        if p.poll() is not None:
            ended = p.returncode
            break
        if up_at[0] is not None and not frames and time.time() - t0 >= up_at[0] + STAY_SECS:
            break
        time.sleep(0.25)
    if p.poll() is None:
        p.terminate()                 # (this copy only, by its own process: never by the program's name)
        try:
            p.wait(15)
        except subprocess.TimeoutExpired:
            p.kill()
            p.wait(5)
    else:
        ended = p.returncode
    th.join(5)
    with open(log_path, "w") as f:
        f.write("\n".join(lines) + "\n")
    return {"lines": lines, "up": up_at[0], "ended": ended}


def baked_dir(ud: str) -> str:
    b = os.path.join(ud, "baked")
    for d in sorted(os.listdir(b)) if os.path.isdir(b) else []:
        if os.path.exists(os.path.join(b, d, "index.res")):
            return os.path.join(b, d)
    return ""


def targets(ud: str, name: str) -> list:
    rel = FILES[name][0]
    if rel.startswith("BAKED/"):
        b = baked_dir(ud)
        if rel.endswith("*.res"):
            return sorted(os.path.join(b, f) for f in os.listdir(b) if re.fullmatch(r"-?\d+_-?\d+\.res", f))
        return [os.path.join(b, "index.res")]
    return [os.path.join(ud, rel)]


def break_file(path: str, name: str, fault: str, rng: random.Random) -> None:
    data = open(path, "rb").read() if os.path.isfile(path) else b""
    if fault == "dir":
        os.remove(path)
        os.makedirs(os.path.join(path, "inside"))      # (a folder with something in it: harder to remove)
        return
    if fault == "cut":
        out = data[: len(data) // 2]
    elif fault == "junk":
        out = bytes(rng.randrange(256) for _ in range(max(64, min(len(data), 4096))))
    elif fault == "empty":
        out = b""
    elif name == "player":
        out = PLAYER_FUTURE.encode()
    elif name == "options":
        out = OPTIONS_FUTURE.encode()
    elif name == "world":
        out = b'{"form": 99, "id_form": 3, "world": "0123456789abcdef", "map": "base:region", "players": {}, "later": [1, 2]}'
    else:      # a kept file headed by a later form
        nl = data.find(b"\n")
        head = data[:nl].split(b" ") if nl > 0 else [b"OCBAKE", b"1", b"x", b"0", b"0"]
        head[1] = b"99"
        out = b" ".join(head) + data[nl:]
    with open(path, "wb") as f:
        f.write(out)


def records_world(path: str) -> None:
    import json
    d = json.load(open(path))
    key = next(iter(d["players"]), "a" * 64)
    d["players"][key] = {"seen": 5, "home": 12, "more": "x", "chest": {"id": 3}, "berths": [1, 2],
                         "door": [], "look": "?"}
    d["players"]["b" * 64] = {"home": ["a"], "chest": [{"id": 7, "n": "many"}, "junk", None],
                              "berths": {"x": {"id": 4}, "": {"id": "base:dinghy"}}}
    json.dump(d, open(path, "w"))


def judge(case: str, name: str, res: dict) -> list:
    out = []
    lines = res["lines"]
    if res["up"] is None:
        out.append("F1 never came up (%s)" % ("ended with code %s" % res["ended"] if res["ended"] is not None else "not within %d s" % UP_SECS))
    elif res["ended"] is not None:
        out.append("F2 ended by itself with code %s after coming up" % res["ended"])
    bad = [ln for ln in lines if BAD.search(ln)]
    if bad:
        out.append("F3 %d bad lines, the first: %s" % (len(bad), bad[0][:160]))
    said = re.compile(FILES[name][1])
    if case != "world_records" and not any(said.search(ln) for ln in lines):     # (records of the wrong kinds are left as they are, by design: not dropped, only not used)
        out.append("F4 nothing said of the file dropped")
    counts = {}
    for ln in lines:
        if ln.strip():
            counts[ln] = counts.get(ln, 0) + 1
    worst = max(counts.items(), key=lambda kv: kv[1]) if counts else ("", 0)
    if worst[1] > REPEAT_MOST:
        out.append("F5 a line said %d times: %s" % (worst[1], worst[0][:120]))
    return out


def run_cases() -> int:
    given, jobs, only, fault = "", 4, "", ""
    for a in sys.argv[1:]:
        if a.startswith("--godot="):
            given = a.split("=", 1)[1]
        elif a.startswith("--jobs="):
            jobs = int(a.split("=", 1)[1])
        elif a.startswith("--only="):
            only = a.split("=", 1)[1]
        elif a.startswith("--fault="):
            fault = a.split("=", 1)[1]
    exe = godot(given)
    logs = os.path.join(ROOT, ".test", "files")
    os.makedirs(logs, exist_ok=True)
    scratch = tempfile.mkdtemp(prefix="oc_files_")
    try:
        seed_home = os.path.join(scratch, "seed")
        ud = os.path.join(seed_home, UD)
        os.makedirs(ud)
        with open(os.path.join(ud, "options.cfg"), "w") as f:
            f.write(OPTIONS_SEED)
        t = time.time()
        res = run_game(exe, seed_home, os.path.join(logs, "seed.log"), frames=SEED_FRAMES)
        why = [w for w in judge("seed", "player", res) if not w.startswith("F4") and not (w.startswith("F2") and res["ended"] == 0)]
        need = [p for n in FILES for p in targets(ud, n)[:1]] if baked_dir(ud) else []
        if why or len(need) < len(FILES) or not all(os.path.isfile(p) for p in need):
            print("FILES seed: the game with whole files did not make them all: %s" % (why or "missing %s" % [n for n in FILES if not baked_dir(ud) or not targets(ud, n)]))
            return 1
        print("FILES seed: up in %.1f s, %d kept squares (%.0f s)" % (res["up"], len(targets(ud, "squares")), time.time() - t))
        cases = [(n, f) for n in FILES for f in FAULTS] + [("world", "records")]
        if only:
            cases = [c for c in cases if c[0] == only.split(":")[0] and (":" not in only or c[1] == only.split(":")[1])]
        if fault:
            cases = [c for c in cases if c[0] == fault]

        def one(c):
            name, kind = c
            case = "%s_%s" % c
            home = os.path.join(scratch, case)
            shutil.copytree(seed_home, home, symlinks=True)
            cud = os.path.join(home, UD)
            rng = random.Random(case)
            if kind == "records":
                records_world(targets(cud, name)[0])
            else:
                for p in targets(cud, name):
                    break_file(p, name, kind, rng)
            r = run_game(exe, home, os.path.join(logs, case + ".log"), fault)
            shutil.rmtree(home, ignore_errors=True)
            return case, r, judge(case, name, r)

        failed = 0
        with ThreadPoolExecutor(max_workers=max(1, jobs)) as pool:
            for case, r, why in pool.map(one, cases):
                if why:
                    failed += 1
                    print("FILES %-16s FAIL: %s" % (case, "; ".join(why)))
                else:
                    said = next((ln for ln in r["lines"] if re.search(FILES[case.split("_")[0]][1], ln)), "")
                    print("FILES %-16s pass: up in %.1f s; %s" % (case, r["up"], said.strip()[:140]))
        print("FILES: %d of %d cases failed" % (failed, len(cases)))
        return 1 if failed or not cases else 0
    finally:
        shutil.rmtree(scratch, ignore_errors=True)


def main() -> int:
    """The cases, then (on Windows, or with --check-real) one look at the real user folder: whichever way the cases
    ended, early return or not, it must hold the same files, sizes and times as before them (item 667)."""
    on = sys.platform == "win32" or "--check-real" in sys.argv[1:]      # (not by itself on a Mac: other copies of the game, a teammate's, write there while this runs)
    real = real_user_folder()
    before = folder_state(real) if on else []
    code = run_cases()
    if on:
        after = folder_state(real)
        if after != before:
            print("FILES real folder: CHANGED during the run (%d files before, %d after): the run was not in its scratch home" % (len(before), len(after)))
            code = 1
        else:
            print("FILES real folder: unchanged (%d files)" % len(after))
    print("FILES: %s" % ("PASS" if code == 0 else "FAIL"))
    return code


if __name__ == "__main__":
    sys.exit(main())
