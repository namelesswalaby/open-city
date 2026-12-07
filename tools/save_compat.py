#!/usr/bin/env python3
"""An old save in a new build (pool P47).

    python3 tools/save_compat.py make --iteration=250 [--godot=G] [--port=24631]
        Makes tools/save_compat/world_i<N>.json: a world saved by Iteration N's own code. The
        iteration's commit is found by its DEVLOG heading (the commit "Iteration N (...)"), checked
        out in .test/save_old_<N>/ (a git worktree, left there for the next make; `git worktree
        remove` takes it away), tools/save_make.gd copied in and one `--savemake=` line added to its
        core/main.gd (the only change to the old build), and the game run there headless, once.
        The saved world is copied out; its folder under user://worlds/ is taken away.
    python3 tools/save_compat.py check [--godot=G] [--port=24631] [--break=rename]
        Runs the check in this build (tools/save_compat.gd), the same as
        godot --headless --path . -- --host --savecompat --port=24631 [--savecompat-break=rename]
        and ends SAVECOMPAT: PASS or FAIL.

The saves are made once, by hand, and committed: the sweep runs `check` only. Make one again when
an old build's save is wanted that the folder does not have (a new iteration to hold the line at).
"""
import json, os, re, shutil, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GODOT_DEFAULT = shutil.which("godot") or "godot"
HOOK = ('\t\telif arg.begins_with("--savemake="):    # (added by tools/save_compat.py in an old checkout only)\n'
        '\t\t\tvar savemake_tool: Node = load("res://tools/save_make.gd").new()\n'
        '\t\t\tadd_child(savemake_tool)\n'
        '\t\t\tsavemake_tool.run(self, arg.get_slice("=", 1))\n')


def arg(name, default=None):
    for a in sys.argv[2:]:
        if a.startswith("--" + name + "="):
            return a.split("=", 1)[1]
    return default


def git(*a, cwd=ROOT):
    return subprocess.run(["git", *a], cwd=cwd, capture_output=True, text=True).stdout.strip()


def make():
    n = int(arg("iteration", "0"))
    godot = arg("godot", GODOT_DEFAULT)
    port = arg("port", "24631")
    commit = ""
    for line in git("log", "--format=%H %s", "origin/main").splitlines():
        h, s = line.split(" ", 1)
        if re.match(r"Iteration %d \(" % n, s):
            commit = h
    if not commit:
        print("SAVEMAKE: FAIL (no commit headed Iteration %d)" % n)
        return 1
    tree = os.path.join(ROOT, ".test", "save_old_%d" % n)
    if not os.path.isdir(tree):
        subprocess.run(["git", "worktree", "add", "--detach", tree, commit], cwd=ROOT, check=True)
    subprocess.run(["git", "checkout", "--detach", "-q", commit], cwd=tree, check=True)
    subprocess.run(["git", "checkout", "-q", "--", "core/main.gd"], cwd=tree, check=True)
    if not os.path.isdir(os.path.join(tree, ".godot")) and os.path.isdir(os.path.join(ROOT, ".godot")):
        shutil.copytree(os.path.join(ROOT, ".godot"), os.path.join(tree, ".godot"))   # (the imports, so the old build starts in seconds)
    shutil.copy(os.path.join(ROOT, "tools", "save_make.gd"), os.path.join(tree, "tools", "save_make.gd"))
    main = os.path.join(tree, "core", "main.gd")
    src = open(main).read()
    at = src.find('\t\telif arg == "--world":')
    if at < 0:
        print("SAVEMAKE: FAIL (Iteration %d's core/main.gd has no --world line to add beside)" % n)
        return 1
    open(main, "w").write(src[:at] + HOOK + src[at:])
    folder = "_compat_make_%d" % n
    cmd = [godot, "--headless", "--path", tree, "--", "--host", "--port=" + port,
           "--savemake=" + folder, "--player-secret=compat-host"]
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=240).stdout
    except subprocess.TimeoutExpired as e:
        out = (e.stdout or b"").decode() if isinstance(e.stdout, bytes) else (e.stdout or "")
        print(out[-2000:])
        print("SAVEMAKE: FAIL (timed out)")
        return 1
    finally:
        subprocess.run(["git", "checkout", "-q", "--", "core/main.gd"], cwd=tree)
        try:
            os.remove(os.path.join(tree, "tools", "save_make.gd"))
        except OSError:
            pass
    line = [l for l in out.splitlines() if l.startswith("SAVEMAKE:")]
    print("\n".join(line) or out[-2000:])
    m = re.search(r"SAVEMAKE: \w+ .* written to (.+)$", line[0]) if line else None
    if not m or not line[0].startswith("SAVEMAKE: PASS"):
        print("SAVEMAKE: FAIL")
        return 1
    src_dir = m.group(1).strip()
    world = json.load(open(os.path.join(src_dir, "world.json")))
    world["_made_by"] = "Iteration %d (%s), tools/save_compat.py make" % (n, commit[:8])
    os.makedirs(os.path.join(ROOT, "tools", "save_compat"), exist_ok=True)
    dest = os.path.join(ROOT, "tools", "save_compat", "world_i%d.json" % n)
    with open(dest, "w") as f:
        json.dump(world, f, indent=2, sort_keys=True)
        f.write("\n")
    shutil.rmtree(src_dir, ignore_errors=True)
    print("SAVEMAKE: PASS (tools/save_compat/world_i%d.json)" % n)
    return 0


def check():
    godot = arg("godot", GODOT_DEFAULT)
    port = arg("port", "24631")
    cmd = [godot, "--headless", "--path", ROOT, "--", "--host", "--savecompat", "--port=" + port]
    if arg("break"):
        cmd.append("--savecompat-break=" + arg("break"))
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=240).stdout
    except subprocess.TimeoutExpired:
        print("SAVECOMPAT: FAIL (timed out)")
        return 1
    for l in out.splitlines():
        if l.startswith(("CHECK", "SAVECOMPAT", "FILES", "ERROR", "SCRIPT ERROR")):
            print(l)
    return 0 if "SAVECOMPAT: PASS" in out else 1


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else ""
    sys.exit(make() if what == "make" else check() if what == "check" else (print(__doc__) or 2))
