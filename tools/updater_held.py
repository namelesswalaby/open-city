"""The game's updater (core/updater.gd) when Windows will not let it write a file (item 30).

walaby, 2026-12-06 14:34: "ok it keeps saying 1/97 couldnt be written and therefore it cant
host a game". Windows refuses to overwrite a file that another program holds open without
sharing it (a second copy of the game, a virus scanner looking at it); before item 30 the
updater then said how many files could not be written, never which, and left the copy at the
old commit, so the next start fetched the same files and failed the same way.

This makes a player's copy of the last commit (the game's files as `git archive` has them,
less what launcher.json leaves out, with this checkout's import cache so that Godot does not
look at every model again), tells it it is an older commit, holds one of the changed files
open with no sharing at all, and starts it as a double-click does (no switches, a window)
against tools/updater_server.py, a stand-in for GitHub that answers out of this checkout's
history. When the copy has tried to write the held file, the hold is let go. What is wanted:

  - the copy says which file it could not write (update.log names it),
  - puts the rest in place, keeps that one in update/, and restarts,
  - at that next start writes it before anything loads, and finds itself the newest,
  - and the copy is whole: the held file and a deleted script are the repository's, the
    version number is back, the player's own mod is still there, nothing is left in update/.

Windows only (the hold is Windows' own). Needs Godot's program (OC_GODOT, or Steam's place),
nothing uncommitted in core/ (the copy is of the last commit), and two minutes or so.
Ends UPDATER_HELD: PASS or FAIL.

    python tools/updater_held.py [--old 0d711b1~1] [--port 8776] [--keep-hold]
--keep-hold never lets go, to see the copy say so at its second start too.
"""
import argparse, ctypes, json, os, re, shutil, signal, subprocess, sys, tarfile, io, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GODOT = os.environ.get("OC_GODOT") or r"G:\Steam\steamapps\common\Godot Engine\godot.windows.opt.tools.64.exe"
said = []


def say(ok, what):
    said.append(ok)
    print("UPDATER_HELD %s: %s" % ("ok" if ok else "FAIL", what), flush=True)


def git(*a):
    return subprocess.run(["git", "-C", ROOT] + list(a), capture_output=True)


def hold(path):
    k = ctypes.windll.kernel32
    k.CreateFileW.restype = ctypes.c_void_p
    h = k.CreateFileW(path, 0x80000000 | 0x40000000, 0, None, 3, 0, None)   # read and write, no sharing, open existing
    return None if h in (None, ctypes.c_void_p(-1).value) else h


def let_go(h):
    if h:
        ctypes.windll.kernel32.CloseHandle(ctypes.c_void_p(h))


def image_of(pid):
    out = subprocess.run(["tasklist", "/FI", "PID eq %d" % pid, "/FO", "CSV", "/NH"], capture_output=True, text=True).stdout
    return out.split(",")[0].strip('"').lower() if out.startswith('"') else ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--old", default="0d711b1~1")
    ap.add_argument("--port", type=int, default=8776)
    ap.add_argument("--keep-hold", action="store_true")
    ap.add_argument("--new", default="HEAD", help="the commit the copy is made of (an older one: to see an older updater fail)")
    a = ap.parse_args()
    if os.name != "nt":
        print("UPDATER_HELD: NOT RUN, Windows only"); return 2
    if a.new == "HEAD" and git("status", "--porcelain", "--untracked-files=no", "--", "core", "project.godot").stdout.strip():
        print("UPDATER_HELD: NOT RUN, core/ or project.godot has work not committed (the copy is of the last commit)"); return 2
    new = git("rev-parse", a.new).stdout.decode().strip()
    old = git("rev-parse", a.old).stdout.decode().strip()
    T = os.path.join(ROOT, ".test", "updater_held")
    game = os.path.join(T, "OpenCity")
    changed = git("diff", "--name-only", old, new).stdout.decode().split()
    leave = json.load(open(os.path.join(ROOT, "launcher.json")))["leave_out"]
    ours = lambda p: not any(p == s or (s.endswith("/") and p.startswith(s)) for s in leave)
    lost = next((p for p in changed if p.startswith("core/") and p.endswith(".gd") and p != "core/updater.gd"), "")
    held = next((p for p in changed if ours(p) and p not in (lost, "project.godot", "launcher.json", "core/updater.gd") and re.search(r"\.(gd|json)$", p)
                 and git("cat-file", "-e", "%s:%s" % (new, p)).returncode == 0), "")
    if not lost or not held:
        print("UPDATER_HELD: NOT RUN, between %s and the last commit no script in core/ (%r) or no other file (%r) changed: pass an older --old" % (a.old, lost, held)); return 2

    # The player's copy, as tools/pack.ps1 makes it, less its checks.
    if os.path.isdir(T):
        shutil.rmtree(T)
    os.makedirs(game)
    with tarfile.open(fileobj=io.BytesIO(git("archive", "--format=tar", new).stdout)) as tar:
        tar.extractall(game, members=[m for m in tar.getmembers() if ours(m.name)], filter="fully_trusted")
    shutil.copytree(os.path.join(ROOT, ".godot"), os.path.join(game, ".godot"))
    json.dump({"repo": "t/game", "branch": "main", "commit": old}, open(os.path.join(game, "install.json"), "w"))
    here = lambda p: os.path.join(game, *p.split("/"))
    version = re.search(r'(?m)^config/version="([^"]*)"', open(here("project.godot")).read()).group(1)
    os.remove(here(lost))
    pg = open(here("project.godot")).read()
    open(here("project.godot"), "w", newline="").write(re.sub(r'(?m)^config/version="[^"]*"', 'config/version="0.001"', pg))
    os.makedirs(here("mods/my_own_mod"))
    open(here("mods/my_own_mod/mod.json"), "w").write('{ "id": "my_own_mod", "name": "Mine", "version": "1" }')
    open(here(held), "w").write("spoiled")
    say(True, "a player's copy of %s, told it is %s; %s deleted, %s spoiled and about to be held open" % (new[:7], old[:7], lost, held))

    server = subprocess.Popen([sys.executable, os.path.join(ROOT, "tools", "updater_server.py"), "--port", str(a.port), "--newest", new],
                              stdout=open(os.path.join(T, "server.log"), "w"), stderr=subprocess.STDOUT)
    time.sleep(1.5)
    env = dict(os.environ, OC_REPO="t/game", OC_API="http://127.0.0.1:%d/api" % a.port, OC_RAW="http://127.0.0.1:%d/raw" % a.port,
               OC_SITE="http://127.0.0.1:%d/site" % a.port, OC_UPDATE_QUIT="1")
    h = hold(here(held))
    say(h is not None, "%s held open with no sharing (as a second copy of the game or a virus scanner may)" % held)
    log = os.path.join(game, "update.log")
    first = subprocess.Popen([GODOT, "--path", game], env=env, stdout=open(os.path.join(T, "game.log"), "w"), stderr=subprocess.STDOUT)
    began = time.time()
    lines, tried_at = [], 0.0
    while time.time() - began < 300:
        time.sleep(0.5)
        lines = open(log, encoding="utf-8", errors="replace").read().splitlines() if os.path.exists(log) else []
        if h and not a.keep_hold and any(("held for the next start" in l or "failed (have" in l) for l in lines):
            let_go(h); h = None; tried_at = time.time() - began
        if any("stopping, as the test asked" in l for l in lines):
            break
    took = time.time() - began
    time.sleep(2)
    let_go(h)
    pids = {first.pid} | {int(m.group(1)) for l in lines for m in [re.search(r"started: process (\d+)", l)] if m}
    for pid in pids:      # whatever is still running of what was started here, by its process id, and only if it is Godot
        if image_of(pid).startswith("godot"):
            os.kill(pid, signal.SIGTERM)
    server.kill()
    text = "\n".join(lines)
    shutil.copy(log, os.path.join(T, "update.log")) if os.path.exists(log) else None

    starts = text.count("started: process")
    named = ("could not write %s now" % held) in text
    print("UPDATER_HELD note: update.log:\n   " + "\n   ".join(l[21:] if len(l) > 21 else l for l in lines))
    same = lambda p: os.path.exists(here(p)) and open(here(p), "rb").read() == git("show", "%s:%s" % (new, p)).stdout
    if a.keep_hold:
        say(named and "still could not write %s" % held in text and starts == 2 and "from the last update could not be written" in text and not same(held),
            "held through the restart: the second start says it still cannot write %s and asks for nothing newer (%d starts)" % (held, starts))
    else:
        say(tried_at > 0, "the copy tried to write the held file and said so at %.1f s, and was then let go" % tried_at)
        say(named, "update.log names the file it could not write (\"could not write %s now\")" % held)
        say(("put in place at this start: %s" % held) in text and starts == 2,
            "at the next start (%d starts in all) it was written before anything loaded" % starts)
        v = re.search(r'(?m)^config/version="([^"]*)"', open(here("project.godot")).read()).group(1)
        mark = json.load(open(here("install.json"))).get("commit") == new
        whole = same(held) and same(lost) and v == version and mark and os.path.exists(here("mods/my_own_mod/mod.json")) and not os.path.exists(here("update"))
        say(whole and "newest (have" in text,
            "the copy is whole and the newest: the held file is the repository's: %s, the deleted script: %s, version %s again: %s, marked %s: %s, "
            "the player's mod kept: %s, nothing left in update/: %s; in %.0f s" % (same(held), same(lost), version, v == version, new[:7], mark,
                                                                                os.path.exists(here("mods/my_own_mod/mod.json")), not os.path.exists(here("update")), took))
    if all(said):
        print("UPDATER_HELD: PASS"); return 0
    print("UPDATER_HELD: FAIL (%d)" % said.count(False)); return 1


if __name__ == "__main__":
    sys.exit(main())
