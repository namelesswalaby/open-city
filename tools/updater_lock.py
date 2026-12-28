"""Two copies of the game started at once must not both write an update (core/updater_lock.gd).

The published updater had nothing between two starts of the same folder: both fetched to the
same `update/` files and either could put in place a file the other was still saving, or
finish the other's held files under it. core/updater_lock.gd gives one of them the turn.

This starts real separate Godot processes (tools/updater_lock.gd, no window, never the game)
on scratch folders made for it under the system's temporary folder, and looks at what they
left. Each process does a slow stand-in for an update: a journal, backups, files written in
two halves, a commit. The updater's own recovery is not in this test.

  - the lock's own small cases, in one process
  - one process alone: the folder ends updated and clean
  - a holder stopped half way (its journal, backups and a half-written file left behind):
      while it still runs, a second process is refused and changes nothing;
      once it is stopped, two more started together both finish, one after the other,
      the first of them finding the journal and restoring from it, the second finding none
  - a lock left by a process that no longer runs is taken over at once
  - a lock signed by a process that still runs is never taken
  - a lock folder nobody signed is cleared after its two seconds
  - six processes started together go through one at a time
  - the control: the same six with no lock are inside together (so the test can see it)
  - a player's own file in the folder is the same at the end of every case

Every process has a time limit and is stopped by its own process id. Two minutes or so.
Ends UPDATER_LOCK: PASS or FAIL.

    python tools/updater_lock.py [--godot PATH] [--keep] [--unlocked]
--unlocked runs every case with no lock, as the published updater has it: FAIL is wanted.
Godot's program: --godot, else OC_GODOT, else `godot` on the path.
"""
import argparse, hashlib, os, re, shutil, subprocess, sys, tempfile, time

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NEW = "v2 " + "x" * 4000 + "\n"
FILES = ["a.txt", "b.txt", "c.txt"]
LIMIT = 60          # seconds, for any one process
said = failed = 0
started = []


def say(ok, what):
    global said, failed
    said += 1
    failed += 0 if ok else 1
    print("UPDATER_LOCK %s: %s" % ("ok" if ok else "FAIL", what), flush=True)


def fresh(root, name):
    game = os.path.join(root, name, "game")
    side = os.path.join(root, name, "side")
    os.makedirs(os.path.join(game, "mods", "mine"))
    os.makedirs(side)
    for f in FILES:
        open(os.path.join(game, f), "w", newline="").write("v1\n")
    open(os.path.join(game, "version.txt"), "w", newline="").write("1\n")
    open(os.path.join(game, "mods", "mine", "keep.txt"), "w", newline="").write("a player's own file\n")
    return game, side


def tree(game):
    """Every file under the folder with its contents' hash: what a process may or may not have changed."""
    found = {}
    for base, _dirs, files in os.walk(game):
        for f in files:
            p = os.path.join(base, f)
            try:
                found[os.path.relpath(p, game).replace(os.sep, "/")] = hashlib.sha1(open(p, "rb").read()).hexdigest()
            except OSError:
                found[os.path.relpath(p, game).replace(os.sep, "/")] = "unreadable"
    return found


def whole(game):
    """"" when the folder is updated, clean, and the player's file is as it was; else what is wrong."""
    wrong = []
    for f in FILES:
        if open(os.path.join(game, f), newline="").read() != NEW:
            wrong.append(f + " is not the new file whole")
    if open(os.path.join(game, "version.txt"), newline="").read() != "2\n":
        wrong.append("version.txt is not 2")
    if open(os.path.join(game, "mods", "mine", "keep.txt"), newline="").read() != "a player's own file\n":
        wrong.append("the player's own file changed")
    extra = sorted(set(tree(game)) - set(FILES) - {"version.txt", "mods/mine/keep.txt"})
    if extra:
        wrong.append("left behind: " + ", ".join(extra))
    for d in ("update", "update.lock"):
        if os.path.exists(os.path.join(game, d)):
            wrong.append(d + " is still there")
    return "; ".join(wrong)


def start(godot, game, side, *more):
    args = [godot, "--headless", "--path", HERE, "-s", "tools/updater_lock.gd", "--",
            "--role=place", "--dir=" + game, "--side=" + side] + list(more)
    if UNLOCKED and "--unlocked" not in args:
        args.append("--unlocked")
    p = subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    started.append(p)
    return p


def end(p):
    """Waits for a process within the limit. [its exit code (None: it had to be stopped), its last LOCKWORK line as a dict]."""
    try:
        out, _ = p.communicate(timeout=LIMIT)
    except subprocess.TimeoutExpired:
        p.kill()
        out, _ = p.communicate()
        return None, {"text": out, "line": "stopped at the time limit"}
    told = {"text": out, "line": ""}
    for line in out.splitlines():
        if line.startswith("LOCKWORK done") or line.startswith("LOCKWORK refused"):
            told["line"] = line
            for key, value in re.findall(r"(\w+)=(\S*)", line):
                told[key] = value
    return p.returncode, told


def apart(tolds):
    """Were these processes inside one at a time? (their own clocks: the same machine's)"""
    spans = sorted((float(t["in"]), float(t["out"])) for t in tolds)
    return all(spans[i][1] <= spans[i + 1][0] for i in range(len(spans) - 1))


def main():
    global UNLOCKED
    ap = argparse.ArgumentParser()
    ap.add_argument("--godot", default=os.environ.get("OC_GODOT") or shutil.which("godot") or "")
    ap.add_argument("--keep", action="store_true")
    ap.add_argument("--unlocked", action="store_true")
    a = ap.parse_args()
    UNLOCKED = a.unlocked
    if not a.godot or not (os.path.exists(a.godot) or shutil.which(a.godot)):
        print("UPDATER_LOCK FAIL: Godot's program was not found (--godot, OC_GODOT, or godot on the path)")
        print("UPDATER_LOCK: FAIL (1)")
        return 1
    root = tempfile.mkdtemp(prefix="oc_updater_lock_")
    try:
        # --- the lock's own small cases ---
        game, side = fresh(root, "unit")
        p = subprocess.Popen([a.godot, "--headless", "--path", HERE, "-s", "tools/updater_lock.gd", "--", "--role=unit", "--dir=" + game],
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        started.append(p)
        code, t = end(p)
        faults = [l for l in t["text"].splitlines() if "unit FAIL" in l or "ERROR" in l]
        say(code == 0 and not faults, "the lock's own cases in one process: taken, held, let go, an old lock under its own number taken over, an unsigned folder cleared after its time (exit %s) %s" % (code, " | ".join(faults)))

        # --- one process alone ---
        game, side = fresh(root, "alone")
        code, t = end(start(a.godot, game, side))
        say(code == 0 and whole(game) == "", "one process alone leaves the folder updated and clean (exit %s) %s" % (code, whole(game)))

        # --- a holder stopped half way, a second refused while it runs, two retries after ---
        game, side = fresh(root, "stopped")
        owner = start(a.godot, game, side, "--die-after=1")
        mark = os.path.join(side, "holding")
        waited = time.time()
        while not os.path.exists(mark) and owner.poll() is None and time.time() - waited < LIMIT:
            time.sleep(0.05)
        holding = os.path.exists(mark) and owner.poll() is None
        say(holding, "a first process takes the lock and stops half way through its files, still running")
        before = tree(game)
        code, t = end(start(a.godot, game, side, "--wait=1500"))
        after = tree(game)
        say(code == 3 and before == after and "holds it" in t["line"],
            "while it runs a second process is refused and changes nothing (exit %s, %s; files the same: %s)" % (code, t["line"], before == after))
        owner.kill()
        owner.communicate()
        stopped_at = time.time()
        left = tree(game)
        half = open(os.path.join(game, "b.txt"), newline="").read()
        say("update/journal.json" in left and "update/backup/b.txt" in left and any(k.startswith("update.lock/owner_") for k in left) and half == NEW[:len(NEW) // 2],
            "stopped by its process id, it leaves its journal, its backups, its lock and b.txt half written")
        two = [start(a.godot, game, side, "--wait=30000"), start(a.godot, game, side, "--wait=30000")]
        ends = [end(p) for p in two]
        tolds = [t for _c, t in ends]
        codes = [c for c, _t in ends]
        ok = codes == [0, 0] and all("in" in t for t in tolds)
        recovered = sorted(t.get("recovered", "?") for t in tolds)
        say(ok and apart(tolds) and min(float(t["in"]) for t in tolds) >= stopped_at - 0.001 and recovered == ["-1", "3"] and all(t.get("torn") == "false" for t in tolds)
            and all(t.get("seen", "") in ("", str(owner.pid)) for t in tolds) and whole(game) == "",
            "two started together after it both finish, one at a time; the first restores the 3 files from the journal and the second finds none (exits %s, restored %s, one at a time: %s) %s"
            % (codes, recovered, ok and apart(tolds), whole(game)))

        # --- a lock left by a process that no longer runs; one signed by a process that still runs ---
        game, side = fresh(root, "dead")
        gone = subprocess.Popen([sys.executable, "-c", "pass"])
        gone.wait()
        os.makedirs(os.path.join(game, "update.lock"))
        open(os.path.join(game, "update.lock", "owner_%d_1" % gone.pid), "w").close()
        began = time.time()
        code, t = end(start(a.godot, game, side, "--wait=0"))
        say(code == 0 and whole(game) == "", "a lock left by a process that no longer runs is taken over with no wait (exit %s, %.1f s) %s" % (code, time.time() - began, whole(game)))

        game, side = fresh(root, "alive")
        os.makedirs(os.path.join(game, "update.lock"))
        open(os.path.join(game, "update.lock", "owner_%d_1" % os.getpid()), "w").close()
        before = tree(game)
        code, t = end(start(a.godot, game, side, "--wait=1500"))
        say(code == 3 and tree(game) == before, "a lock signed by a process that still runs (this test) is not taken, and nothing changes (exit %s, %s)" % (code, t["line"]))

        game, side = fresh(root, "unsigned")
        os.makedirs(os.path.join(game, "update.lock"))
        code, t = end(start(a.godot, game, side, "--wait=10000"))
        say(code == 0 and whole(game) == "", "a lock folder nobody signed is cleared after its two seconds and taken (exit %s) %s" % (code, whole(game)))

        # --- six at once ---
        game, side = fresh(root, "six")
        six = [start(a.godot, game, side, "--wait=45000") for _ in range(6)]
        ends = [end(p) for p in six]
        tolds = [t for _c, t in ends]
        ok = all(c == 0 for c, _t in ends) and all("in" in t for t in tolds)
        alone_inside = ok and apart(tolds) and all(t.get("seen", "") == "" and t.get("torn") == "false" and t.get("recovered") == "-1" for t in tolds)
        say(alone_inside and whole(game) == "", "six started together go through one at a time, none finding another's journal or another inside (exits %s) %s" % ([c for c, _t in ends], whole(game)))

        # --- the control: with no lock the same six are inside together ---
        game, side = fresh(root, "control")
        six = [start(a.godot, game, side, "--unlocked") for _ in range(6)]
        ends = [end(p) for p in six]
        tolds = [t for _c, t in ends if "in" in t]
        together = len(tolds) < 6 or not apart(tolds) or any(t.get("seen", "") != "" or t.get("torn") != "false" or t.get("recovered") != "-1" for t in tolds)
        say(together, "the control: with no lock the same six are inside together, and this test sees it (%d of 6 finished; apart: %s; saw another inside: %d; found another's journal: %d)"
            % (len(tolds), len(tolds) == 6 and apart(tolds), sum(1 for t in tolds if t.get("seen", "") != ""), sum(1 for t in tolds if t.get("recovered") != "-1")))
    finally:
        for p in started:
            if p.poll() is None:
                p.kill()
        if a.keep:
            print("UPDATER_LOCK kept: the scratch folders (in the system's temporary folder, %s)" % os.path.basename(root))
        else:
            shutil.rmtree(root, ignore_errors=True)
    want = 11
    if said != want:
        print("UPDATER_LOCK FAIL: %d verdicts, %d expected" % (said, want))
        return 1
    if failed == 0:
        print("UPDATER_LOCK: PASS")
        return 0
    print("UPDATER_LOCK: FAIL (%d)" % failed)
    return 1


UNLOCKED = False
if __name__ == "__main__":
    sys.exit(main())
